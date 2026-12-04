import textwrap
from datetime import date, datetime, time
from decimal import Decimal, InvalidOperation
from typing import Callable, TypeVar

import FreeSimpleGUI as sg

from exceptions.erro_operacao_cancelada import OperacaoCanceladaException

T = TypeVar("T")

# ------------------------------------------------------------ tema branco e lilás
BRANCO = "#FFFFFF"
LILAS = "#CDBDEE"         # botões e cabeçalhos
LILAS_CLARO = "#F1EBFB"   # campos e linhas alternadas
ROXO_ESCURO = "#3E2C63"   # textos
COR_PRIMARIA = (BRANCO, "#6D4BA8")   # botões de ação principal (Confirmar, Sim, Selecionar)

sg.theme_add_new("BrancoLilas", {
    "BACKGROUND": BRANCO,
    "TEXT": ROXO_ESCURO,
    "INPUT": LILAS_CLARO,
    "TEXT_INPUT": ROXO_ESCURO,
    "SCROLL": LILAS,
    "BUTTON": (ROXO_ESCURO, LILAS),
    "PROGRESS": (LILAS, LILAS_CLARO),
    "BORDER": 1,
    "SLIDER_DEPTH": 0,
    "PROGRESS_DEPTH": 0,
})
sg.theme("BrancoLilas")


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


def _buscar_codigo(titulo: str, opcoes: list[tuple]) -> str | None:
    """Abre a lista "codigo - descricao" e devolve o código escolhido (ou None)."""
    if not opcoes:
        sg.popup("Nenhum cadastro encontrado.", title="Aviso")
        return None
    indice = escolher_na_lista(titulo, [f"{codigo} - {descricao}" for codigo, descricao in opcoes])
    return None if indice is None else opcoes[indice][0]


def formulario(titulo: str, campos: list[tuple], valores_iniciais: dict | None = None,
            botao_ok: str = "Salvar", buscas: dict | None = None) -> dict:
    """Mostra todos os campos numa única janela e valida ao clicar em Salvar.

    campos: lista de (chave, rotulo, conversor, formato, obrigatorio)
    Ex.: ("data_nascimento", "Data de nascimento", converter_data, "uma data DD/MM/AAAA", True)
    buscas (opcional): {chave_do_campo: (titulo_da_busca, [(codigo, descricao), ...])}
    coloca um botão Buscar ao lado do campo, que preenche o código escolhido.
    Retorna {chave: valor convertido}. Levanta OperacaoCanceladaException ao cancelar.
    """
    iniciais = valores_iniciais or {}
    buscas = buscas or {}
    layout = [[sg.Text(titulo, font=("Helvetica", 12, "bold"), pad=(5, (0, 8)))]]
    largura = max(24, max((len(c[1]) for c in campos), default=0) + 2)
    for chave, rotulo, *_ in campos:
        linha = [sg.Text(rotulo, size=(largura, 1)),
                sg.Input(_para_texto(iniciais.get(chave)), key=chave, size=(32, 1))]
        if chave in buscas:
            linha.append(sg.Button("Buscar", key=("buscar", chave), size=(8, 1)))
        layout.append(linha)
    layout.append([sg.Button(botao_ok, button_color=COR_PRIMARIA), sg.Button("Cancelar")])
    janela = sg.Window(titulo, layout, modal=True, finalize=True)
    try:
        while True:
            botao, valores = janela.read()
            if botao in (None, "Cancelar"):
                raise OperacaoCanceladaException()
            if isinstance(botao, tuple) and botao[0] == "buscar":
                codigo = _buscar_codigo(*buscas[botao[1]])
                if codigo is not None:
                    janela[botao[1]].update(codigo)
                continue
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


# ------------------------------------------------- confirmação e escolha em lista
def confirmar(titulo: str, mensagem: str, sim: str = "Sim", nao: str = "Não") -> bool:
    """Janela de confirmação com dois botões. Fechar a janela conta como "Não"."""
    texto = "\n".join(textwrap.fill(par, 58) if par else "" for par in mensagem.split("\n"))
    layout = [
        [sg.Text(texto)],
        [sg.Button(sim, key="sim", button_color=COR_PRIMARIA), sg.Button(nao, key="nao")],
    ]
    janela = sg.Window(titulo, layout, modal=True)
    botao, _ = janela.read()
    janela.close()
    return botao == "sim"


def escolher_na_lista(titulo: str, linhas: list[str], rotulo_ok: str = "Selecionar",
                    largura: int = 72) -> int | None:
    """Lista de uma linha por item. Devolve o índice escolhido, ou None se cancelar."""
    layout = [
        [sg.Text(titulo, font=("Helvetica", 12, "bold"), pad=(5, (0, 8)))],
        [sg.Listbox(linhas, key="-LISTA-", size=(largura, min(max(len(linhas), 4), 12)),
                    default_values=linhas[:1], select_mode=sg.LISTBOX_SELECT_MODE_SINGLE,
                    highlight_background_color=LILAS, highlight_text_color=ROXO_ESCURO)],
        [sg.Button(rotulo_ok, key="ok", button_color=COR_PRIMARIA), sg.Button("Cancelar")],
    ]
    janela = sg.Window(titulo, layout, modal=True)
    try:
        while True:
            botao, valores = janela.read()
            if botao in (None, "Cancelar"):
                return None
            if valores["-LISTA-"]:
                return linhas.index(valores["-LISTA-"][0])
            sg.popup("Selecione um item da lista.", title="Aviso")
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
                num_rows=min(15, len(linhas)), justification="left",
                alternating_row_color=LILAS_CLARO, header_background_color=LILAS,
                header_text_color=ROXO_ESCURO)],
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
                alternating_row_color=LILAS_CLARO, header_background_color=LILAS,
                header_text_color=ROXO_ESCURO, select_mode=sg.TABLE_SELECT_MODE_BROWSE)],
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
