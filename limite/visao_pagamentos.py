from decimal import Decimal

import FreeSimpleGUI as sg

from ._entrada import (
    OperacaoCanceladaException,
    converter_data,
    converter_decimal,
    converter_inteiro,
    converter_texto,
    exibir_tabela,
    formulario,
    menu_botoes,
)

_MODALIDADES = {"1": "dinheiro", "2": "pix", "3": "cartao"}
_ROTULOS = ["Dinheiro", "Pix", "Cartão"]


def _converter_parcelas(valor: str) -> int:
    parcelas = converter_inteiro(valor)
    if not 1 <= parcelas <= 3:
        raise ValueError("O pagamento pode ser parcelado em até 3 vezes sem juros.")
    return parcelas


def _campo(chave, rotulo, conversor=converter_texto, formato="um texto"):
    return (chave, rotulo, conversor, formato, True)


class VisaoPagamentos:
    def solicitar_pagamento(self) -> dict:
        escolha = menu_botoes("Modalidade do pagamento", _ROTULOS)
        if escolha == 0:
            raise OperacaoCanceladaException()
        modalidade = _MODALIDADES[str(escolha)]

        campos = [
            _campo("paciente_cpf", "CPF do paciente do atendimento"),
            _campo("data_pagamento", "Data do pagamento (DD/MM/AAAA)",
                converter_data, "uma data no formato DD/MM/AAAA"),
            _campo("valor_pago", "Valor pago", converter_decimal, "um valor numérico"),
            _campo("parcelas", "Número de parcelas (1 a 3, sem juros)",
                _converter_parcelas, "um número inteiro de 1 a 3 (até 3 vezes sem juros)"),
        ]
        if modalidade == "pix":
            campos.append(_campo("cpf_pagador", "CPF do pagador"))
        elif modalidade == "cartao":
            campos.append(_campo("numero_cartao", "Número do cartão"))
            campos.append(_campo("bandeira", "Bandeira"))

        resposta = formulario(f"Pagamento - {_ROTULOS[escolha - 1]}", campos)
        resposta["valor_pago"] = float(resposta["valor_pago"])
        return {"modalidade": modalidade, **resposta}

    def exibir_saldo(self, valor: Decimal) -> None:
        texto = f"Saldo restante: R$ {valor:.2f}".replace(".", ",")
        sg.popup(texto, title="Saldo")

    def exibir_pagamentos(self, itens: list) -> None:
        exibir_tabela(itens, "Pagamentos")