from __future__ import annotations

from exceptions.erro_cadastro_duplicado import ErroCadastroDuplicado
from exceptions.erro_cadastro_invalido import ErroCadastroInvalido

from entidades.paciente import Paciente
from entidades.profissional import Profissional
from entidades.repositorio_sistema import RepositorioSistema
from entidades.responsavel import ResponsavelLegal
from limite.visao_cadastros import VisaoCadastros
from controle.singleton import Singleton
from controle.tratamento_erros import abrir_menu

_CLASSES = {
    "paciente": Paciente,
    "profissional": Profissional,
    "responsavel_legal": ResponsavelLegal,
}
_NOMES = {
    "paciente": "Paciente",
    "profissional": "Profissional",
    "responsavel_legal": "Responsável legal",
}


class ControladorPessoas(Singleton):
    """Cadastros de pacientes, profissionais e responsáveis legais."""

    def __init__(
        self,
        repositorio_sistema: RepositorioSistema,
        visao: VisaoCadastros | None = None,
    ) -> None:
        if hasattr(self, "_singleton_initialized"):
            return
        self.__repositorio_sistema = repositorio_sistema
        self.__visao = visao if visao is not None else VisaoCadastros()
        self._singleton_initialized = True

    # ------------------------------------------------------------ telas
    def abrir_tela(self, tipo: str) -> None:
        if tipo not in _CLASSES:
            raise ValueError(f"Tipo de pessoa inválido: {tipo}.")
        abrir_menu(
            lambda: self.__visao.menu(tipo),
            {
                "incluir": lambda: self.__tela_incluir(tipo),
                "alterar": lambda: self.__tela_alterar(tipo),
                "listar": lambda: self.__visao.exibir_lista(tipo, self.listar(tipo)),
                "excluir": lambda: self.__tela_excluir(tipo),
            },
            self.__visao.exibir_mensagem,
        )

    def __tela_incluir(self, tipo: str) -> None:
        dados = self.__visao.solicitar_dados(tipo)
        self.incluir({**dados, "tipo": tipo})
        self.__visao.exibir_mensagem(f"{_NOMES[tipo]} incluído com sucesso.")

    def __tela_alterar(self, tipo: str) -> None:
        pessoa = self.__visao.selecionar(tipo, self.listar(tipo))
        dados = self.__visao.solicitar_dados(tipo, pessoa)
        self.alterar(pessoa.cpf, dados)
        self.__visao.exibir_mensagem(f"{_NOMES[tipo]} alterado com sucesso.")

    def __tela_excluir(self, tipo: str) -> None:
        pessoa = self.__visao.selecionar(tipo, self.listar(tipo))
        if self.__visao.confirmar_exclusao(tipo, pessoa):
            self.excluir(pessoa.cpf)
            self.__visao.exibir_mensagem(f"{_NOMES[tipo]} excluído com sucesso.")

    # ------------------------------------------------------------ operações
    def incluir(self, dados: dict) -> Paciente | Profissional | ResponsavelLegal:
        if not isinstance(dados, dict):
            raise ErroCadastroInvalido("Os dados da pessoa são inválidos.")
        tipo = dados.get("tipo")
        self.__validar_cpf_disponivel(dados.get("cpf"))
        if tipo == "paciente":
            pessoa = Paciente(dados["data_nascimento"], dados["nome"], dados["cpf"],
                              dados["celular"])
        elif tipo == "profissional":
            pessoa = Profissional(dados["nome"], dados["cpf"], dados["celular"],
                                  dados["especialidade"], dados["registro_profissional"],
                                  dados["data_nascimento"])
        elif tipo == "responsavel_legal":
            pessoa = ResponsavelLegal(dados["nome"], dados["cpf"], dados["celular"],
                                      dados["data_nascimento"])
        else:
            raise ValueError(
                "Este controlador só pode incluir pacientes, profissionais "
                "ou responsáveis legais."
            )
        self.__repositorio_sistema.salvar(pessoa)
        return pessoa

    def alterar(self, cpf: str, dados: dict) -> None:
        pessoa = self.__repositorio_sistema.buscar_por_id("pessoas", cpf)
        if not isinstance(pessoa, (Paciente, Profissional, ResponsavelLegal)):
            raise ValueError(f"Pessoa com CPF {cpf} não encontrada.")
        if not isinstance(dados, dict):
            raise ErroCadastroInvalido("Os dados da pessoa são inválidos.")

        pessoa.nome = dados.get("nome", pessoa.nome)
        pessoa.celular = dados.get("celular", pessoa.celular)
        pessoa.data_nascimento = dados.get("data_nascimento", pessoa.data_nascimento)
        if isinstance(pessoa, Profissional):
            pessoa.especialidade = dados.get("especialidade", pessoa.especialidade)
            pessoa.registro_profissional = dados.get(
                "registro_profissional",
                pessoa.registro_profissional,
            )
        self.__repositorio_sistema.atualizar(pessoa)

    def excluir(self, cpf: str) -> None:
        pessoa = self.__repositorio_sistema.buscar_por_id("pessoas", cpf)
        if not isinstance(pessoa, (Paciente, Profissional, ResponsavelLegal)):
            raise ValueError(f"Pessoa com CPF {cpf} não encontrada.")

        atendimentos = self.__repositorio_sistema.listar("atendimentos")
        if isinstance(pessoa, Paciente) and any(
            atendimento.paciente is pessoa for atendimento in atendimentos
        ):
            raise ValueError("Não é possível excluir um paciente associado a atendimentos.")
        if isinstance(pessoa, ResponsavelLegal) and any(
            atendimento.responsavel_legal is pessoa for atendimento in atendimentos
        ):
            raise ValueError(
                "Não é possível excluir um responsável que acompanha atendimentos."
            )
        if isinstance(pessoa, Profissional):
            if any(atendimento.profissional is pessoa for atendimento in atendimentos):
                raise ValueError(
                    "Não é possível excluir um profissional associado a atendimentos."
                )
            if any(
                procedimento.profissional_responsavel is pessoa
                for procedimento in self.__repositorio_sistema.listar("procedimentos")
            ):
                raise ValueError(
                    "Não é possível excluir um profissional responsável por procedimentos."
                )
            for clinica in self.__repositorio_sistema.listar("clinicas"):
                clinica.desvincular_profissional(pessoa)
        self.__repositorio_sistema.excluir(pessoa)

    def listar(self, tipo: str) -> list:
        if tipo not in _CLASSES:
            raise ValueError(f"Tipo de pessoa inválido: {tipo}.")
        return [
            pessoa
            for pessoa in self.__repositorio_sistema.listar("pessoas")
            if isinstance(pessoa, _CLASSES[tipo])
        ]

    def __validar_cpf_disponivel(self, cpf: object) -> None:
        if not isinstance(cpf, str) or not cpf:
            raise ErroCadastroInvalido("O CPF da pessoa deve ser informado.")
        if self.__repositorio_sistema.buscar_por_id("pessoas", cpf) is not None:
            raise ErroCadastroDuplicado(f"Já existe uma pessoa com o CPF {cpf}.")
