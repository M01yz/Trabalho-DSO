from __future__ import annotations

from entidades.pagamento import Pagamento
from entidades.repositorio_sistema import RepositorioSistema
from entidades.servico_pagamentos import ServicoPagamentos
from limite.visao_atendimentos import VisaoAtendimentos
from limite.visao_pagamentos import VisaoPagamentos
from controle.singleton import Singleton
from controle.tratamento_erros import abrir_menu


class ControladorPagamentos(Singleton):
    """Pagamentos sempre pertencem a um atendimento: toda opção começa
    escolhendo o atendimento."""

    def __init__(
        self,
        repositorio_sistema: RepositorioSistema,
        visao: VisaoPagamentos | None = None,
        visao_atendimentos: VisaoAtendimentos | None = None,
        servico_pagamentos: ServicoPagamentos | None = None,
    ) -> None:
        if hasattr(self, "_singleton_initialized"):
            return
        self.__repositorio_sistema = repositorio_sistema
        self.__visao = visao if visao is not None else VisaoPagamentos()
        self.__visao_atendimentos = (
            visao_atendimentos if visao_atendimentos is not None else VisaoAtendimentos()
        )
        self.__servico_pagamentos = (
            servico_pagamentos
            if servico_pagamentos is not None
            else ServicoPagamentos(repositorio_sistema)
        )
        self._singleton_initialized = True

    # ------------------------------------------------------------ telas
    def abrir_tela(self) -> None:
        abrir_menu(
            self.__visao.menu_pagamentos,
            {
                "incluir": self.__tela_incluir,
                "alterar": self.__tela_alterar,
                "listar": self.__tela_listar,
                "excluir": self.__tela_excluir,
            },
            self.__visao.exibir_mensagem,
        )

    def __selecionar_atendimento(self):
        return self.__visao_atendimentos.selecionar_atendimento(
            self.__repositorio_sistema.listar("atendimentos")
        )

    def __tela_incluir(self) -> None:
        atendimento = self.__selecionar_atendimento()
        modalidade = self.__visao.solicitar_modalidade()
        dados = self.__visao.solicitar_pagamento(modalidade)
        self.incluir({**dados, "atendimento_id": atendimento.id})
        self.__visao.exibir_aviso_restante(
            "Pagamento incluído com sucesso.", atendimento.saldo_restante()
        )

    def __tela_alterar(self) -> None:
        atendimento = self.__selecionar_atendimento()
        pagamento = self.__visao.selecionar_pagamento(atendimento.pagamentos)
        self.alterar(pagamento.id, self.__visao.solicitar_dados_alteracao(pagamento))
        self.__visao.exibir_aviso_restante(
            "Pagamento alterado com sucesso.", atendimento.saldo_restante()
        )

    def __tela_listar(self) -> None:
        atendimento = self.__selecionar_atendimento()
        self.__visao.exibir_pagamentos(
            atendimento.pagamentos, atendimento.id, atendimento.saldo_restante()
        )

    def __tela_excluir(self) -> None:
        atendimento = self.__selecionar_atendimento()
        pagamento = self.__visao.selecionar_pagamento(atendimento.pagamentos)
        if self.__visao.confirmar_exclusao(pagamento.id):
            self.excluir(pagamento.id)
            self.__visao.exibir_aviso_restante(
                "Pagamento excluído com sucesso.", atendimento.saldo_restante()
            )

    # ------------------------------------------------------------ operações
    def incluir(self, dados: dict) -> Pagamento:
        return self.__servico_pagamentos.registrar(dados)

    def alterar(self, id: str, dados: dict) -> None:
        self.__servico_pagamentos.alterar(id, {**dados, "id": id})

    def excluir(self, id: str) -> None:
        self.__servico_pagamentos.excluir(id)

    def listar(self) -> list:
        return self.__servico_pagamentos.listar()
