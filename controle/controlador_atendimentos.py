from __future__ import annotations

from datetime import date

from exceptions.erro_atendimento_independente import ErroAtendimentoIndependente
from exceptions.erro_cadastro_invalido import ErroCadastroInvalido

from entidades.atendimento import Atendimento
from entidades.paciente import Paciente
from entidades.profissional import Profissional
from entidades.repositorio_sistema import RepositorioSistema
from entidades.responsavel import ResponsavelLegal
from entidades.servico_agendamento import ServicoAgendamento
from limite.visao_atendimentos import VisaoAtendimentos
from controle.singleton import Singleton
from controle.tratamento_erros import abrir_menu


class ControladorAtendimentos(Singleton):
    def __init__(
        self,
        repositorio_sistema: RepositorioSistema,
        visao: VisaoAtendimentos | None = None,
    ) -> None:
        if hasattr(self, "_singleton_initialized"):
            return
        self.__repositorio_sistema = repositorio_sistema
        self.__servico_agendamento = ServicoAgendamento(repositorio_sistema)
        self.__visao = visao if visao is not None else VisaoAtendimentos()
        self._singleton_initialized = True

    # ------------------------------------------------------------ telas
    def abrir_tela(self) -> None:
        abrir_menu(
            self.__visao.menu_atendimentos,
            {
                "incluir": self.__tela_incluir,
                "alterar": self.__tela_alterar,
                "listar": lambda: self.__visao.exibir_atendimentos(self.listar()),
                "excluir": self.__tela_excluir,
            },
            self.__visao.exibir_mensagem,
        )

    def __opcoes_busca(self) -> dict:
        pessoas = self.__repositorio_sistema.listar("pessoas")
        return {
            "pacientes": [(p.cpf, p.nome) for p in pessoas if isinstance(p, Paciente)],
            "profissionais": [(p.cpf, p.nome) for p in pessoas if isinstance(p, Profissional)],
            "clinicas": [(c.id, c.nome) for c in self.__repositorio_sistema.listar("clinicas")],
            "tipos_atendimento": [
                (t.id, t.nome) for t in self.__repositorio_sistema.listar("tipos_atendimento")
            ],
        }

    def __tela_incluir(self) -> None:
        dados = self.__visao.solicitar_agendamento(self.__opcoes_busca())
        responsavel_cpf = self.__resolver_acompanhante(dados["paciente_cpf"], dados["data"])
        self.incluir({
            "id": dados["codigo"],
            "paciente_cpf": dados["paciente_cpf"],
            "profissional_cpf": dados["profissional_cpf"],
            "clinica_id": dados["clinica_codigo"],
            "tipo_atendimento_id": dados["tipo_atendimento_codigo"],
            "data": dados["data"],
            "hora_inicio": dados["hora_inicio"],
            "hora_fim": dados["hora_fim"],
            "valor": dados["valor"],
            "responsavel_legal_cpf": responsavel_cpf,
        })
        self.__visao.exibir_mensagem("Atendimento incluído com sucesso.")

    def __tela_alterar(self) -> None:
        atendimento = self.__visao.selecionar_atendimento(self.listar())
        iniciais = {
            "paciente_cpf": atendimento.paciente.cpf,
            "profissional_cpf": atendimento.profissional_cpf,
            "clinica_codigo": atendimento.clinica.id if atendimento.clinica else None,
            "tipo_atendimento_codigo": atendimento.tipo_atendimento.id,
            "data": atendimento.data,
            "hora_inicio": atendimento.hora_inicio,
            "hora_fim": atendimento.hora_fim,
            "valor": float(atendimento.valor_inicial),
        }
        dados = self.__visao.solicitar_dados_alteracao(
            atendimento.id, self.__opcoes_busca(), iniciais
        )
        mesmo_paciente = dados["paciente_cpf"] == atendimento.paciente.cpf
        responsavel_cpf = self.__resolver_acompanhante(
            dados["paciente_cpf"],
            dados["data"],
            atendimento.responsavel_legal if mesmo_paciente else None,
        )
        self.alterar(atendimento.id, {**dados, "responsavel_legal_cpf": responsavel_cpf})
        self.__visao.exibir_mensagem("Atendimento alterado com sucesso.")

    def __tela_excluir(self) -> None:
        atendimento = self.__visao.selecionar_atendimento(self.listar())
        if self.__visao.confirmar_exclusao(atendimento.id):
            self.excluir(atendimento.id)
            self.__visao.exibir_mensagem("Atendimento cancelado com sucesso.")

    def __resolver_acompanhante(
        self,
        paciente_cpf: str,
        data: date,
        atual: ResponsavelLegal | None = None,
    ) -> str | None:
        """Paciente maior de idade: sem acompanhante. Menor: usa o acompanhante atual
        ou pergunta e cadastra um novo (como responsável legal)."""
        paciente = self.__servico_agendamento.buscar_paciente(paciente_cpf)
        if paciente.pode_atender_sozinho(data):
            return None
        if atual is not None and atual.maior_de_idade(data):
            return atual.cpf

        sem_acompanhante = ErroAtendimentoIndependente(
            "O atendimento não foi registrado: o paciente é menor de idade e precisa "
            "de um acompanhante maior de idade."
        )
        if not self.__visao.confirmar_acompanhante(paciente.nome):
            raise sem_acompanhante
        dados = self.__visao.solicitar_dados_acompanhante()
        if dados is None:
            raise sem_acompanhante

        pessoa = self.__repositorio_sistema.buscar_por_id("pessoas", dados["cpf"])
        if pessoa is None:
            pessoa = ResponsavelLegal(dados["nome"], dados["cpf"], dados["celular"],
                                      dados["data_nascimento"])
            if not pessoa.maior_de_idade(data):
                raise ErroAtendimentoIndependente("O acompanhante deve ser maior de idade.")
            self.__repositorio_sistema.salvar(pessoa)
        elif not isinstance(pessoa, ResponsavelLegal):
            raise ErroCadastroInvalido(
                f"O CPF {dados['cpf']} já está cadastrado e não é de um responsável legal."
            )
        return pessoa.cpf

    # ------------------------------------------------------------ operações
    def incluir(self, dados: dict) -> Atendimento:
        if not isinstance(dados, dict):
            raise ErroCadastroInvalido("Os dados do agendamento são inválidos.")
        return self.__servico_agendamento.agendar(**dados)

    def alterar(self, id: str, dados: dict) -> None:
        existente = self.__repositorio_sistema.buscar_por_id("atendimentos", id)
        if not isinstance(existente, Atendimento):
            raise ErroCadastroInvalido(f"Atendimento com código {id} não encontrado.")
        if not isinstance(dados, dict):
            raise ErroCadastroInvalido("Os dados do agendamento são inválidos.")

        servico = self.__servico_agendamento
        atualizado = Atendimento(
            id,
            dados.get("data", existente.data),
            dados.get("hora_inicio", existente.hora_inicio),
            dados.get("hora_fim", existente.hora_fim),
            dados.get("valor", existente.valor_inicial),
            servico.buscar_paciente(dados.get("paciente_cpf", existente.paciente.cpf)),
            servico.buscar_tipo_atendimento(
                dados.get("tipo_atendimento_codigo", existente.tipo_atendimento.id)
            ),
            servico.buscar_responsavel(
                dados.get("responsavel_legal_cpf", existente.responsavel_legal_cpf)
            ),
        )
        atualizado.profissional = servico.buscar_profissional(
            dados.get("profissional_cpf", existente.profissional_cpf)
        )
        atualizado.clinica = (
            servico.buscar_clinica(dados["clinica_codigo"])
            if "clinica_codigo" in dados
            else existente.clinica
        )
        servico.alterar(atualizado)

    def excluir(self, id: str) -> None:
        self.__servico_agendamento.cancelar(id)

    def listar(self) -> list:
        return self.__repositorio_sistema.listar("atendimentos")
