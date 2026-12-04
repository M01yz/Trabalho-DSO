from decimal import Decimal

import FreeSimpleGUI as sg

from ._entrada import (
    COR_PRIMARIA,
    OperacaoCanceladaException,
    converter_data,
    converter_decimal,
    converter_texto,
    escolher_na_lista,
    formatar_valor,
    formulario,
    menu_botoes,
)

_MODALIDADES = {"dinheiro": "Dinheiro", "pix": "PIX", "cartao": "Cartão de crédito"}


def _converter_valor_pago(valor: str) -> Decimal:
    numero = converter_decimal(valor)
    if numero <= 0:
        raise ValueError("O valor pago deve ser maior que zero.")
    return numero


def _campo(chave, rotulo, conversor=converter_texto, formato="um texto"):
    return (chave, rotulo, conversor, formato, True)


_CODIGO = _campo("codigo", "Código do pagamento")
_DATA = _campo("data_pagamento", "Data do pagamento (dd/mm/aaaa)",
            converter_data, "uma data no formato DD/MM/AAAA")
_VALOR = _campo("valor_pago", "Valor pago (R$)", _converter_valor_pago,
                "um valor numérico maior que zero")
_EXTRAS = {
    "dinheiro": [],
    "pix": [_campo("cpf_pagador", "CPF do pagador")],
    "cartao": [_campo("numero_cartao", "Número do cartão"), _campo("bandeira", "Bandeira")],
}


def _v(item, chave, padrao=None):
    """Lê um campo de um dict ou de um objeto."""
    valor = item.get(chave, padrao) if isinstance(item, dict) else getattr(item, chave, padrao)
    return padrao if valor is None else valor


def _linha(p) -> str:
    modalidade = _v(p, "modalidade", "")
    return (
        f"{_v(p, 'codigo', '')} | {_MODALIDADES.get(modalidade, modalidade)} | "
        f"{formatar_valor(_v(p, 'data_pagamento'))} | R$ {float(_v(p, 'valor_pago', 0)):.2f}"
    )


class VisaoPagamentos:
    def menu_pagamentos(self) -> int:
        """1 Incluir, 2 Alterar, 3 Listar, 4 Excluir; 0 = Retornar (ou fechar a janela).
        Em qualquer opção, o controlador deve primeiro chamar
        VisaoAtendimentos.selecionar_atendimento()."""
        return menu_botoes(
            "Pagamentos", ["Incluir", "Alterar", "Listar", "Excluir"], voltar="Retornar"
        )

    # ------------------------------------------------- incluir / alterar
    def solicitar_modalidade(self) -> str:
        """Tela "Modalidade do pagamento". Devolve "dinheiro", "pix" ou "cartao"."""
        escolha = menu_botoes("Modalidade do pagamento", list(_MODALIDADES.values()), voltar="Cancelar")
        if escolha == 0:
            raise OperacaoCanceladaException()
        return list(_MODALIDADES)[escolha - 1]

    def solicitar_pagamento(self, modalidade: str | None = None) -> dict:
        """Tela "Incluir pagamento". Sem `modalidade`, pergunta primeiro (botões).
        Dinheiro: código, data e valor. PIX: + cpf_pagador. Cartão: + numero_cartao e bandeira.
        Devolve: modalidade, codigo, data_pagamento, valor_pago (float) e os campos extras."""
        if modalidade is None:
            modalidade = self.solicitar_modalidade()
        if modalidade not in _MODALIDADES:
            raise ValueError(f"Modalidade inválida: {modalidade}.")
        campos = [_CODIGO, _DATA, _VALOR] + _EXTRAS[modalidade]
        dados = formulario("Incluir pagamento", campos, botao_ok="Confirmar")
        dados["valor_pago"] = float(dados["valor_pago"])
        return {"modalidade": modalidade, **dados}

    def solicitar_dados_alteracao(self, codigo: str, modalidade: str,
                                valores_iniciais: dict | None = None) -> dict:
        """Tela "Alterar pagamento <codigo>", com os dados atuais preenchidos.
        A modalidade e o código não mudam. Devolve data_pagamento, valor_pago (float)
        e os campos extras da modalidade."""
        if modalidade not in _MODALIDADES:
            raise ValueError(f"Modalidade inválida: {modalidade}.")
        iniciais = dict(valores_iniciais or {})
        if iniciais.get("valor_pago") is not None:
            iniciais["valor_pago"] = f"{float(iniciais['valor_pago']):.2f}"
        campos = [_DATA, _VALOR] + _EXTRAS[modalidade]
        dados = formulario(f"Alterar pagamento {codigo}", campos, iniciais, botao_ok="Confirmar")
        dados["valor_pago"] = float(dados["valor_pago"])
        return dados

    # ------------------------------------------------------- selecionar
    def selecionar_pagamento(self, pagamentos: list):
        """Tela "Selecione o pagamento" (Alterar e Excluir), com os pagamentos do atendimento
        escolhido. Cada item (dict ou objeto) precisa de: codigo, modalidade, data_pagamento,
        valor_pago. Devolve o item escolhido."""
        if not pagamentos:
            sg.popup("Nenhum pagamento encontrado.", title="Aviso")
            raise OperacaoCanceladaException()
        indice = escolher_na_lista("Selecione o pagamento", [_linha(p) for p in pagamentos])
        if indice is None:
            raise OperacaoCanceladaException()
        return pagamentos[indice]

    # ------------------------------------------------------------ listar
    def exibir_pagamentos(self, itens: list, codigo_atendimento: str | None = None,
                        valor_restante=None) -> None:
        """Lista os pagamentos do atendimento e, se informado, o valor que ainda falta pagar."""
        if not itens and valor_restante is None:
            sg.popup("Nenhum pagamento encontrado.", title="Aviso")
            return
        titulo = (f"Pagamentos do atendimento {codigo_atendimento}"
                if codigo_atendimento else "Pagamentos")
        linhas = [_linha(p) for p in itens] or ["Nenhum pagamento registrado."]
        if valor_restante is not None:
            linhas += ["", f"Valor restante: R$ {float(valor_restante):.2f}"]
        layout = [
            [sg.Text(titulo, font=("Helvetica", 12, "bold"), pad=(5, (0, 8)))],
            [sg.Multiline("\n".join(linhas), size=(64, min(max(len(linhas), 3), 14)), disabled=True)],
            [sg.Button("Fechar")],
        ]
        janela = sg.Window(titulo, layout, modal=True)
        janela.read()
        janela.close()

    # ------------------------------------------------------------- avisos
    def exibir_aviso_restante(self, mensagem: str, valor_restante) -> None:
        """Aviso depois de incluir, alterar ou excluir: a mensagem e o valor restante."""
        texto = f"{mensagem}\nValor restante: R$ {float(valor_restante):.2f}"
        sg.popup(texto, title="Aviso", button_color=COR_PRIMARIA)

    def exibir_saldo(self, valor: Decimal) -> None:
        """(Versão antiga; prefira exibir_aviso_restante.)"""
        sg.popup(f"Saldo restante: R$ {valor:.2f}".replace(".", ","), title="Saldo")