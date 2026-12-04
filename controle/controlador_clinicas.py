from __future__ import annotations

from exceptions.erro_cadastro_duplicado import ErroCadastroDuplicado
from exceptions.erro_cadastro_invalido import ErroCadastroInvalido

from entidades.clinica import Clinica
from entidades.profissional import Profissional
from entidades.repositorio_sistema import RepositorioSistema
from limite.visao_cadastros import VisaoCadastros
from controle.singleton import Singleton
from controle.tratamento_erros import abrir_menu


class ControladorClinicas(Singleton):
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
    def abrir_tela(self) -> None:
        abrir_menu(
            lambda: self.__visao.menu("clinica"),
            {
                "incluir": self.__tela_incluir,
                "alterar": self.__tela_alterar,
                "listar": lambda: self.__visao.exibir_lista("clinica", self.listar()),
                "excluir": self.__tela_excluir,
                "vincular": self.__tela_vincular,
                "desvincular": self.__tela_desvincular,
            },
            self.__visao.exibir_mensagem,
        )

    def __tela_incluir(self) -> None:
        self.incluir(self.__visao.solicitar_dados("clinica"))
        self.__visao.exibir_mensagem("Clínica incluída com sucesso.")

    def __tela_alterar(self) -> None:
        clinica = self.__visao.selecionar("clinica", self.listar())
        self.alterar(clinica.id, self.__visao.solicitar_dados("clinica", clinica))
        self.__visao.exibir_mensagem("Clínica alterada com sucesso.")

    def __tela_excluir(self) -> None:
        clinica = self.__visao.selecionar("clinica", self.listar())
        if self.__visao.confirmar_exclusao("clinica", clinica):
            self.excluir(clinica.id)
            self.__visao.exibir_mensagem("Clínica excluída com sucesso.")

    def __tela_vincular(self) -> None:
        clinica = self.__visao.selecionar("clinica", self.listar())
        disponiveis = [
            pessoa
            for pessoa in self.__repositorio_sistema.listar("pessoas")
            if isinstance(pessoa, Profissional) and pessoa not in clinica.profissionais
        ]
        profissional = self.__visao.selecionar_profissional(
            disponiveis, "Não há profissionais para vincular a esta clínica."
        )
        self.vincular_profissional(clinica.id, profissional.cpf)
        self.__visao.exibir_mensagem(
            f"{profissional.nome} vinculado à clínica {clinica.nome}."
        )

    def __tela_desvincular(self) -> None:
        clinica = self.__visao.selecionar("clinica", self.listar())
        profissional = self.__visao.selecionar_profissional(
            clinica.profissionais, "Esta clínica não tem profissionais vinculados."
        )
        self.desvincular_profissional(clinica.id, profissional.cpf)
        self.__visao.exibir_mensagem(
            f"{profissional.nome} desvinculado da clínica {clinica.nome}."
        )

    # ------------------------------------------------------------ operações
    def incluir(self, dados: dict) -> Clinica:
        if not isinstance(dados, dict):
            raise ErroCadastroInvalido("Os dados da clínica são inválidos.")
        codigo = (dados.get("id") or "").strip()
        if not codigo:
            raise ErroCadastroInvalido("O código da clínica deve ser informado.")
        if self.__repositorio_sistema.buscar_por_id("clinicas", codigo) is not None:
            raise ErroCadastroDuplicado(f"Já existe uma clínica com o código {codigo}.")

        clinica = Clinica(
            id=codigo,
            nome=dados["nome"],
            localizacao=dados["localizacao"],
            descricao=dados["descricao"],
        )
        clinica.definir_expediente(dados["hora_abertura"], dados["hora_fechamento"])
        self.__repositorio_sistema.salvar(clinica)
        return clinica

    def alterar(self, id: str, dados: dict) -> None:
        clinica = self.__buscar(id)
        if not isinstance(dados, dict):
            raise ErroCadastroInvalido("Os dados da clínica são inválidos.")
        if "hora_abertura" in dados or "hora_fechamento" in dados:
            abertura = dados.get("hora_abertura", clinica.hora_abertura)
            fechamento = dados.get("hora_fechamento", clinica.hora_fechamento)
            fora = [
                atendimento.id
                for atendimento in clinica.atendimentos
                if not (abertura <= atendimento.hora_inicio and atendimento.hora_fim <= fechamento)
            ]
            if fora:
                raise ErroCadastroInvalido(
                    "O novo horário deixaria fora do expediente os atendimentos: "
                    + ", ".join(fora) + "."
                )
            clinica.definir_expediente(abertura, fechamento)
        clinica.nome = dados.get("nome", clinica.nome)
        clinica.localizacao = dados.get("localizacao", clinica.localizacao)
        clinica.descricao = dados.get("descricao", clinica.descricao)
        self.__repositorio_sistema.atualizar(clinica)

    def excluir(self, id: str) -> None:
        clinica = self.__buscar(id)
        if clinica.atendimentos:
            raise ErroCadastroInvalido(
                "Não é possível excluir uma clínica com atendimentos registrados."
            )
        for profissional in clinica.profissionais:
            clinica.desvincular_profissional(profissional)
        self.__repositorio_sistema.excluir(clinica)

    def vincular_profissional(self, id: str, cpf: str) -> None:
        clinica = self.__buscar(id)
        profissional = self.__buscar_profissional(cpf)
        if profissional in clinica.profissionais:
            raise ErroCadastroDuplicado(
                f"{profissional.nome} já está vinculado a esta clínica."
            )
        clinica.vincular_profissional(profissional)
        self.__repositorio_sistema.atualizar(clinica)

    def desvincular_profissional(self, id: str, cpf: str) -> None:
        clinica = self.__buscar(id)
        profissional = self.__buscar_profissional(cpf)
        if any(atendimento.profissional is profissional for atendimento in clinica.atendimentos):
            raise ErroCadastroInvalido(
                f"{profissional.nome} tem atendimentos nesta clínica e não pode ser desvinculado."
            )
        clinica.desvincular_profissional(profissional)
        self.__repositorio_sistema.atualizar(clinica)

    def listar(self) -> list:
        return self.__repositorio_sistema.listar("clinicas")

    def __buscar(self, id: str) -> Clinica:
        clinica = self.__repositorio_sistema.buscar_por_id("clinicas", id)
        if not isinstance(clinica, Clinica):
            raise ValueError(f"Clínica com código {id} não encontrada.")
        return clinica

    def __buscar_profissional(self, cpf: str) -> Profissional:
        profissional = self.__repositorio_sistema.buscar_por_id("pessoas", cpf)
        if not isinstance(profissional, Profissional):
            raise ValueError(f"Profissional com CPF {cpf} não encontrado.")
        return profissional
