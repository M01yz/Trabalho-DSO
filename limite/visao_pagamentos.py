"""Telas de pagamentos. Em toda opção o controlador escolhe antes o atendimento
(VisaoAtendimentos.selecionar_atendimento)."""
from ._entrada import (
    OperacaoCanceladaException,
    aviso,
    campo,
    confirmar,
    converter_data,
    converter_valor_positivo,
    exibir_blocos,
    formatar_valor,
    formulario,
    menu_botoes,
    reais,
    selecionar,
)

_OPCOES_MENU = ["incluir", "alterar", "listar", "excluir"]
_MODALIDADES = {"dinheiro": "Dinheiro", "pix": "PIX", "cartao": "Cartão de crédito"}

_CODIGO = campo("id", "Código do pagamento")
_DATA = campo("data_pagamento", "Data do pagamento (dd/mm/aaaa)", converter_data,
              "uma data no formato DD/MM/AAAA")
_VALOR = campo("valor_pago", "Valor pago (R$)", converter_valor_positivo,
               "um valor numérico maior que zero")
_EXTRAS = {
    "dinheiro": [],
    "pix": [campo("cpf_pagador", "CPF do pagador")],
    "cartao": [campo("numero_cartao", "Número do cartão"), campo("bandeira", "Bandeira")],
}


def _linha(p) -> str:
    return (f"{p.id} | {_MODALIDADES.get(p.modalidade, p.modalidade)} | "
            f"{formatar_valor(p.data_pagamento)} | {reais(p.valor_pago)}")


class VisaoPagamentos:
    def menu_pagamentos(self) -> str | None:
        """Devolve "incluir", "alterar", "listar", "excluir", ou None para Retornar."""
        escolha = menu_botoes("Pagamentos", ["Incluir", "Alterar", "Listar", "Excluir"])
        return None if escolha == 0 else _OPCOES_MENU[escolha - 1]

    # ------------------------------------------------- incluir / alterar
    def solicitar_modalidade(self) -> str:
        """Tela "Modalidade do pagamento". Devolve "dinheiro", "pix" ou "cartao"."""
        escolha = menu_botoes("Modalidade do pagamento", list(_MODALIDADES.values()),
                              voltar="Cancelar")
        if escolha == 0:
            raise OperacaoCanceladaException()
        return list(_MODALIDADES)[escolha - 1]

    def solicitar_pagamento(self, modalidade: str) -> dict:
        """Tela "Incluir pagamento". Dinheiro: código, data e valor. PIX: + cpf_pagador.
        Cartão: + numero_cartao e bandeira. Devolve esses campos e a modalidade."""
        campos = [_CODIGO, _DATA, _VALOR] + _EXTRAS[modalidade]
        return {"modalidade": modalidade, **formulario("Incluir pagamento", campos)}

    def solicitar_dados_alteracao(self, pagamento) -> dict:
        """Tela "Alterar pagamento <codigo>", com os dados atuais preenchidos.
        A modalidade e o código não mudam."""
        campos = [_DATA, _VALOR] + _EXTRAS[pagamento.modalidade]
        iniciais = {chave: getattr(pagamento, chave, None) for chave, *_ in campos}
        return formulario(f"Alterar pagamento {pagamento.id}", campos, iniciais)

    # ---------------------------------------------- selecionar / excluir
    def selecionar_pagamento(self, pagamentos: list):
        return selecionar("Selecione o pagamento", pagamentos, _linha,
                          "Este atendimento não tem pagamentos.")

    def confirmar_exclusao(self, codigo: str) -> bool:
        return confirmar("Confirmação", f"Excluir o pagamento {codigo}?")

    # ------------------------------------------------------------ listar
    def exibir_pagamentos(self, itens: list, codigo_atendimento: str, valor_restante) -> None:
        linhas = [_linha(p) for p in itens] or ["Nenhum pagamento registrado."]
        exibir_blocos(f"Pagamentos do atendimento {codigo_atendimento}",
                      ["\n".join(linhas) + f"\n\nValor restante: {reais(valor_restante)}"])

    # ------------------------------------------------------------- avisos
    def exibir_aviso_restante(self, mensagem: str, valor_restante) -> None:
        aviso(f"{mensagem}\nValor restante: {reais(valor_restante)}")

    def exibir_mensagem(self, texto: str) -> None:
        aviso(texto)
