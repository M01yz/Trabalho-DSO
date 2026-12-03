from datetime import date, datetime, time
from decimal import Decimal, InvalidOperation
from typing import Callable, TypeVar

import FreeSimpleGUI as sg

from exceptions.erro_operacao_cancelada import OperacaoCanceladaException

T = TypeVar("T")


# ---------------------------------------------------------------- conversores
def converter_texto(valor: str) -> str:
    return valor


def converter_inteiro(valor: str) -> int:
    return int(valor)


def converter_data(valor: str) -> date:
    return datetime.strptime(valor, "%d/%m/%Y").date()


def converter_hora(valor: str) -> time:
    return time.fromisoformat(valor)


def converter_decimal(valor: str) -> Decimal:
    return Decimal(valor.replace(",", "."))


# ------------------------------------------------- entrada de um valor por vez
def solicitar_valor(mensagem: str, conversor: Callable[[str], T], formato: str) -> T:
    texto = mensagem
    while True:
        valor = sg.popup_get_text(texto, title="Entrada de dados")
        if valor is None:
            raise OperacaoCanceladaException()
        try:
            return conversor(valor.strip())
        except (ValueError, InvalidOperation):
            texto = f"Entrada inválida. Informe {formato}.\n\n{mensagem}"


def _nao_vazio(valor: str) -> str:
    if not valor:
        raise ValueError
    return valor


def solicitar_texto(mensagem: str) -> str:
    return solicitar_valor(mensagem, _nao_vazio, "um valor (não pode ficar vazio)")


def solicitar_texto_opcional(mensagem: str) -> str | None:
    valor = sg.popup_get_text(mensagem, title="Entrada de dados")
    if valor is None:
        raise OperacaoCanceladaException()
    return valor.strip() or None


def solicitar_inteiro(mensagem: str) -> int:
    return solicitar_valor(mensagem, converter_inteiro, "um número inteiro")


def solicitar_data(mensagem: str) -> date:
    return solicitar_valor(mensagem, converter_data, "uma data no formato DD/MM/AAAA")


def solicitar_hora(mensagem: str) -> time:
    return solicitar_valor(mensagem, converter_hora, "um horário no formato HH:MM")


def solicitar_decimal(mensagem: str) -> Decimal:
    return solicitar_valor(mensagem, converter_decimal, "um valor numérico")


# ------------------------------------------------ formulário (vários campos)
def _para_texto(valor) -> str:
    if valor is None:
        return ""
    if isinstance(valor, datetime):
        return valor.strftime("%d/%m/%Y %H:%M")
    if isinstance(valor, date):
        return valor.strftime("%d/%m/%Y")
    if isinstance(valor, time):
        return valor.strftime("%H:%M")
    if isinstance(valor, (Decimal, float)):
        return f"{valor:.2f}".replace(".", ",")
    return str(valor)


formatar_valor = _para_texto  # versão pública, usada pelas telas


def formulario(titulo: str, campos: list[tuple], valores_iniciais: dict | None = None) -> dict:
    """Mostra todos os campos numa única janela e valida ao clicar em Salvar.

    campos: lista de (chave, rotulo, conversor, formato, obrigatorio)
    Ex.: ("data_nascimento", "Data de nascimento", converter_data, "uma data DD/MM/AAAA", True)
    Retorna {chave: valor convertido}. Levanta OperacaoCanceladaException ao cancelar.
    """
    iniciais = valores_iniciais or {}
    layout = [
        [sg.Text(rotulo, size=(24, 1)), sg.Input(_para_texto(iniciais.get(chave)), key=chave, size=(32, 1))]
        for chave, rotulo, *_ in campos
    ]
    layout.append([sg.Button("Salvar"), sg.Button("Cancelar")])
    janela = sg.Window(titulo, layout, modal=True, finalize=True)
    try:
        while True:
            botao, valores = janela.read()
            if botao in (None, "Cancelar"):
                raise OperacaoCanceladaException()
            resultado, erros = {}, []
            for chave, rotulo, conversor, formato, obrigatorio in campos:
                texto = (valores[chave] or "").strip()
                if not texto:
                    if obrigatorio:
                        erros.append(f"{rotulo}: não pode ficar vazio.")
                    else:
                        resultado[chave] = None
                    continue
                try:
                    resultado[chave] = conversor(texto)
                except (ValueError, InvalidOperation):
                    erros.append(f"{rotulo}: informe {formato}.")
            if not erros:
                return resultado
            sg.popup("\n".join(erros), title="Dados inválidos")
    finally:
        janela.close()


# ------------------------------------------------------------ menu de botões
def menu_botoes(titulo: str, opcoes: list[str], voltar: str = "Voltar") -> int:
    """Mostra um botão por opção. Devolve 1..n, ou 0 se clicar em Voltar/fechar a janela."""
    layout = [[sg.Text(titulo, font=("Helvetica", 16))]]
    layout += [[sg.Button(texto, key=i, size=(38, 1))] for i, texto in enumerate(opcoes, 1)]
    layout += [[sg.Button(voltar, key=0, size=(38, 1))]]
    janela = sg.Window(titulo, layout, modal=True, element_justification="c")
    botao, _ = janela.read()
    janela.close()
    return 0 if botao is None else botao


# ------------------------------------------------------------------- tabelas
CAMPOS_CONHECIDOS = (
    "id", "nome", "cpf", "celular", "data_nascimento", "especialidade",
    "registro_profissional", "cidade", "descricao", "custo", "tipo_atendimento_nome",
    "paciente_cpf", "responsavel_legal_cpf", "data", "hora_inicio", "hora_fim",
    "valor", "data_pagamento", "valor_pago", "parcelas", "cpf_pagador",
    "numero_cartao", "bandeira", "profissional_responsavel_cpf", "profissional_cpf",
    "clinica_nome",
)


def _tabular(itens: list) -> tuple[list[str], list[list[str]]]:
    linhas, colunas = [], []
    for item in itens:
        if isinstance(item, dict):
            linha = item
        else:
            linha = {c: getattr(item, c) for c in CAMPOS_CONHECIDOS if hasattr(item, c)}
        for coluna in linha:
            if coluna not in colunas:
                colunas.append(coluna)
        linhas.append(linha)
    matriz = [[_para_texto(linha.get(c)) for c in colunas] for linha in linhas]
    return colunas, matriz


def exibir_tabela(itens: list, titulo: str = "Lista") -> None:
    if not itens:
        sg.popup("Nenhum item encontrado.", title=titulo)
        return
    colunas, linhas = _tabular(itens)
    layout = [
        [sg.Table(values=linhas, headings=colunas, auto_size_columns=True,
                num_rows=min(15, len(linhas)), justification="left")],
        [sg.Button("Fechar")],
    ]
    janela = sg.Window(titulo, layout, modal=True)
    janela.read()
    janela.close()


def selecionar_item(itens: list, titulo: str = "Selecione um item"):
    """Mostra a tabela e devolve o objeto da linha escolhida (usar em Alterar/Excluir)."""
    if not itens:
        sg.popup("Nenhum item encontrado.", title=titulo)
        raise OperacaoCanceladaException()
    colunas, linhas = _tabular(itens)
    layout = [
        [sg.Table(values=linhas, headings=colunas, key="-TAB-", auto_size_columns=True,
                num_rows=min(15, len(linhas)), justification="left",
                select_mode=sg.TABLE_SELECT_MODE_BROWSE)],
        [sg.Button("Selecionar"), sg.Button("Cancelar")],
    ]
    janela = sg.Window(titulo, layout, modal=True)
    try:
        while True:
            botao, valores = janela.read()
            if botao in (None, "Cancelar"):
                raise OperacaoCanceladaException()
            if valores["-TAB-"]:
                return itens[valores["-TAB-"][0]]
            sg.popup("Selecione uma linha.", title=titulo)
    finally:
        janela.close()