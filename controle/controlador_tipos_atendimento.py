from __future__ import annotations

from exceptions.erro_cadastro_duplicado import ErroCadastroDuplicado
from exceptions.erro_cadastro_invalido import ErroCadastroInvalido

from entidades.repositorio_sistema import RepositorioSistema
from entidades.tipo_atendimento import TipoAtendimento
from limite.visao_cadastros import VisaoCadastros
from controle.singleton import Singleton
from controle.tratamento_erros import abrir_menu


class ControladorTiposAtendimento(Singleton):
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
        tipo = "tipo_atendimento"
        abrir_menu(
            lambda: self.__visao.menu(tipo),
            {
                "incluir": self.__tela_incluir,
                "alterar": self.__tela_alterar,
                "listar": lambda: self.__visao.exibir_lista(tipo, self.listar()),
                "excluir": self.__tela_excluir,
            },
            self.__visao.exibir_mensagem,
        )

    def __tela_incluir(self) -> None:
        self.incluir(self.__visao.solicitar_dados("tipo_atendimento"))
        self.__visao.exibir_mensagem("Tipo de atendimento incluído com sucesso.")

    def __tela_alterar(self) -> None:
        tipo = self.__visao.selecionar("tipo_atendimento", self.listar())
        self.alterar(tipo.id, self.__visao.solicitar_dados("tipo_atendimento", tipo))
        self.__visao.exibir_mensagem("Tipo de atendimento alterado com sucesso.")

    def __tela_excluir(self) -> None:
        tipo = self.__visao.selecionar("tipo_atendimento", self.listar())
        if self.__visao.confirmar_exclusao("tipo_atendimento", tipo):
            self.excluir(tipo.id)
            self.__visao.exibir_mensagem("Tipo de atendimento excluído com sucesso.")

    # ------------------------------------------------------------ operações
    def incluir(self, dados: dict) -> TipoAtendimento:
        if not isinstance(dados, dict):
            raise ErroCadastroInvalido("Os dados do tipo de atendimento são inválidos.")
        codigo = (dados.get("id") or "").strip()
        if not codigo:
            raise ErroCadastroInvalido("O código do tipo de atendimento deve ser informado.")
        if self.__repositorio_sistema.buscar_por_id("tipos_atendimento", codigo) is not None:
            raise ErroCadastroDuplicado(
                f"Já existe um tipo de atendimento com o código {codigo}."
            )
        tipo_atendimento = TipoAtendimento(id=codigo, nome=dados["nome"])
        self.__repositorio_sistema.salvar(tipo_atendimento)
        return tipo_atendimento

    def alterar(self, id: str, dados: dict) -> None:
        tipo_atendimento = self.__buscar(id)
        tipo_atendimento.nome = dados.get("nome", tipo_atendimento.nome)
        self.__repositorio_sistema.atualizar(tipo_atendimento)

    def excluir(self, id: str) -> None:
        tipo_atendimento = self.__buscar(id)
        if any(
            atendimento.tipo_atendimento is tipo_atendimento
            for atendimento in self.__repositorio_sistema.listar("atendimentos")
        ):
            raise ErroCadastroInvalido(
                "Não é possível excluir um tipo de atendimento usado em atendimentos."
            )
        self.__repositorio_sistema.excluir(tipo_atendimento)

    def listar(self) -> list:
        return self.__repositorio_sistema.listar("tipos_atendimento")

    def __buscar(self, id: str) -> TipoAtendimento:
        tipo_atendimento = self.__repositorio_sistema.buscar_por_id("tipos_atendimento", id)
        if not isinstance(tipo_atendimento, TipoAtendimento):
            raise ValueError(f"Tipo de atendimento com código {id} não encontrado.")
        return tipo_atendimento
