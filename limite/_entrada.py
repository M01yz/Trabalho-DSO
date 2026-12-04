"""Peças de interface usadas por todas as telas (tema, formulários, listas, avisos)."""
import textwrap
from datetime import date, datetime, time
from decimal import Decimal, InvalidOperation
from typing import Callable

import FreeSimpleGUI as sg

from exceptions.erro_operacao_cancelada import OperacaoCanceladaException

# ------------------------------------------------------------ tema branco e lilás
BRANCO = "#FFFFFF"
LILAS = "#CDBDEE"         # botões e item selecionado
LILAS_CLARO = "#F4F0FB"   # fundo dos campos
ROXO_ESCURO = "#2E2540"   # textos
COR_PRIMARIA = (ROXO_ESCURO, LILAS)  # mantido por compatibilidade: todos os botões são lilás

FONTE = ("Segoe UI", 10)
FONTE_TITULO = ("Segoe UI", 13, "bold")
LARGURA_BOTAO_MENU = 26

sg.theme_add_new("BrancoLilas", {
    "BACKGROUND": BRANCO,
    "TEXT": ROXO_ESCURO,
    "INPUT": BRANCO,
    "TEXT_INPUT": ROXO_ESCURO,
    "SCROLL": LILAS,
    "BUTTON": (ROXO_ESCURO, LILAS),
    "PROGRESS": (LILAS, LILAS_CLARO),
    "BORDER": 1,
    "SLIDER_DEPTH": 0,
    "PROGRESS_DEPTH": 0,
})
sg.theme("BrancoLilas")
sg.set_options(font=FONTE, element_padding=(5, 4), margins=(14, 12))


# ---------------------------------------------------------------- conversores
def converter_texto(valor: str) -> str:
    return valor


def converter_inteiro(valor: str) -> int:
    return int(valor)


def converter_data(valor: str) -> date:
    return datetime.strptime(valor, "%d/%m/%Y").date()


def converter_hora(valor: str) -> time:
    return datetime.strptime(valor, "%H:%M").time()


def converter_decimal(valor: str) -> Decimal:
    return Decimal(valor.replace("R$", "").strip().replace(".", "").replace(",", ".")
                   if "," in valor else valor.replace("R$", "").strip())


def converter_valor_positivo(valor: str) -> float:
    numero = converter_decimal(valor)
    if numero <= 0:
        raise ValueError
    return float(numero)


def formatar_valor(valor) -> str:
    """Converte datas, horas e números para o texto mostrado nas telas."""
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


def reais(valor) -> str:
    return "R$ " + f"{float(valor or 0):.2f}".replace(".", ",")


def campo(chave, rotulo, conversor=converter_texto, formato="um texto", obrigatorio=True):
    """Descrição de um campo de formulário: (chave, rótulo, conversor, formato, obrigatório)."""
    return (chave, rotulo, conversor, formato, obrigatorio)


def _titulo(texto: str) -> list:
    return [sg.Text(texto, font=FONTE_TITULO, pad=(5, (0, 10)))]


def _quebrar(texto: str, largura: int = 60) -> str:
    return "\n".join(textwrap.fill(par, largura) if par else "" for par in texto.split("\n"))


def _botoes(*rotulos_chaves) -> list:
    return [sg.Button(rotulo, key=chave, size=(10, 1), pad=((5, 5), (12, 0)))
            for rotulo, chave in rotulos_chaves]


# ------------------------------------------------------------ menu de botões
def menu_botoes(titulo: str, opcoes: list[str], voltar: str = "Retornar") -> int:
    """Título e um botão por opção, um embaixo do outro, e o botão de retorno no fim.
    Devolve 1..n, ou 0 para Retornar / fechar a janela."""
    layout = [_titulo(titulo)]
    layout += [[sg.Button(texto, key=i, size=(LARGURA_BOTAO_MENU, 1))]
               for i, texto in enumerate(opcoes, 1)]
    layout += [[sg.Button(voltar, key=0, size=(LARGURA_BOTAO_MENU, 1))]]
    janela = sg.Window(titulo, layout, modal=True)
    botao, _ = janela.read()
    janela.close()
    return 0 if botao is None else botao


# ------------------------------------------------------------ avisos
def aviso(mensagem: str, titulo: str = "Aviso") -> None:
    layout = [[sg.Text(_quebrar(mensagem))], _botoes(("OK", "ok"))]
    janela = sg.Window(titulo, layout, modal=True)
    janela.read()
    janela.close()


def confirmar(titulo: str, pergunta: str, detalhe: str = "",
              sim: str = "Sim", nao: str = "Não") -> bool:
    """Janela de confirmação: pergunta em negrito, detalhe e os botões Sim/Não.
    Fechar a janela conta como "Não"."""
    layout = [_titulo(pergunta)]
    if detalhe:
        layout.append([sg.Text(_quebrar(detalhe))])
    layout.append(_botoes((sim, "sim"), (nao, "nao")))
    janela = sg.Window(titulo, layout, modal=True)
    botao, _ = janela.read()
    janela.close()
    return botao == "sim"


# ------------------------------------------------ formulário (vários campos)
def _buscar_codigo(titulo: str, opcoes: list[tuple]) -> str | None:
    """Abre a lista "codigo - descricao" e devolve o código escolhido (ou None)."""
    if not opcoes:
        aviso("Nenhum cadastro encontrado.")
        return None
    indice = escolher_na_lista(titulo, [f"{codigo} - {descricao}" for codigo, descricao in opcoes])
    return None if indice is None else opcoes[indice][0]


def formulario(titulo: str, campos: list[tuple], valores_iniciais: dict | None = None,
               botao_ok: str = "Confirmar", buscas: dict | None = None,
               somente_leitura: tuple = (), titulo_janela: str | None = None,
               validar: Callable[[dict], list[str]] | None = None) -> dict:
    """Mostra todos os campos numa janela e valida tudo ao clicar em Confirmar.

    campos: lista de campo(...), ou seja (chave, rotulo, conversor, formato, obrigatorio).
    buscas: {chave: (titulo_da_busca, [(codigo, descricao), ...])} põe um botão Buscar
            ao lado do campo, que preenche o código escolhido.
    somente_leitura: chaves mostradas, mas que não podem ser editadas (ex.: o CPF ao alterar).
            Elas não entram no resultado.
    validar: função extra que recebe os dados convertidos e devolve a lista de erros.
    Levanta OperacaoCanceladaException ao cancelar ou fechar a janela."""
    iniciais = valores_iniciais or {}
    buscas = buscas or {}
    tem_busca = bool(buscas)
    largura_rotulo = max(26, max(len(c[1]) for c in campos) + 2)
    layout = [_titulo(titulo)]
    for chave, rotulo, *_ in campos:
        bloqueado = chave in somente_leitura
        linha = [sg.Text(rotulo, size=(largura_rotulo, 1)),
                 sg.Input(formatar_valor(iniciais.get(chave)), key=chave,
                          size=(30 if tem_busca else 38, 1), disabled=bloqueado,
                          disabled_readonly_background_color=LILAS_CLARO)]
        if chave in buscas:
            linha.append(sg.Button("Buscar", key=("buscar", chave), size=(7, 1)))
        layout.append(linha)
    layout.append(_botoes((botao_ok, "ok"), ("Cancelar", "cancelar")))
    janela = sg.Window(titulo_janela or titulo, layout, modal=True, finalize=True)
    try:
        while True:
            botao, valores = janela.read()
            if botao in (None, "cancelar"):
                raise OperacaoCanceladaException()
            if isinstance(botao, tuple) and botao[0] == "buscar":
                codigo = _buscar_codigo(*buscas[botao[1]])
                if codigo is not None:
                    janela[botao[1]].update(codigo)
                continue
            resultado, erros = {}, []
            for chave, rotulo, conversor, formato, obrigatorio in campos:
                if chave in somente_leitura:
                    continue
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
            if not erros and validar is not None:
                erros = validar(resultado)
            if not erros:
                return resultado
            aviso("\n".join(erros), "Dados inválidos")
    finally:
        janela.close()


# ------------------------------------------------- escolha em lista
def escolher_na_lista(titulo: str, itens: list[str], rotulo_ok: str = "Selecionar",
                      titulo_janela: str | None = None) -> int | None:
    """Lista de itens clicáveis (cada item pode ter mais de uma linha); o item escolhido
    fica lilás e o primeiro já vem selecionado. Devolve o índice escolhido, ou None se
    cancelar. Clique duplo também seleciona."""
    largura = min(max(max((len(l) for t in itens for l in t.split("\n")), default=0) + 2, 48), 100)
    blocos = [
        [sg.Text(texto, key=("item", i), enable_events=True, size=(largura, texto.count("\n") + 1),
                 background_color=LILAS if i == 0 else BRANCO, text_color=ROXO_ESCURO, pad=(0, 0),
                 border_width=8)]
        for i, texto in enumerate(itens)
    ]
    linhas_total = sum(t.count("\n") + 2 for t in itens)
    rolagem = linhas_total > 18
    lista = sg.Column(blocos, background_color=BRANCO, scrollable=rolagem,
                      vertical_scroll_only=True, size=(None, 360) if rolagem else (None, None),
                      pad=(0, 0))
    layout = [
        _titulo(titulo),
        [sg.Frame("", [[lista]], relief=sg.RELIEF_SOLID, border_width=1, pad=(5, 0),
                  background_color=BRANCO)],
        _botoes((rotulo_ok, "ok"), ("Cancelar", "cancelar")),
    ]
    janela = sg.Window(titulo_janela or titulo, layout, modal=True, finalize=True)
    for i in range(len(itens)):
        janela[("item", i)].Widget.bind("<Double-Button-1>", lambda _e, i=i: janela.write_event_value("duplo", i))
    selecionado = 0
    try:
        while True:
            evento, valores = janela.read()
            if evento in (None, "cancelar"):
                return None
            if evento == "ok":
                return selecionado
            if evento == "duplo":
                return valores["duplo"]
            if isinstance(evento, tuple) and evento[0] == "item":
                janela[("item", selecionado)].update(background_color=BRANCO)
                selecionado = evento[1]
                janela[("item", selecionado)].update(background_color=LILAS)
    finally:
        janela.close()


def selecionar(titulo: str, itens: list, descrever: Callable[[object], str],
               mensagem_vazio: str = "Nenhum cadastro encontrado."):
    """Mostra os itens (um por linha) e devolve o escolhido.
    Levanta OperacaoCanceladaException se a lista estiver vazia ou o usuário cancelar."""
    if not itens:
        aviso(mensagem_vazio)
        raise OperacaoCanceladaException()
    indice = escolher_na_lista(titulo, [descrever(item) for item in itens])
    if indice is None:
        raise OperacaoCanceladaException()
    return itens[indice]


# ------------------------------------------------------------ listagens
def exibir_blocos(titulo: str, blocos: list[str], titulo_janela: str | None = None,
                  mensagem_vazio: str = "Nenhum cadastro encontrado.", rodape: str = "",
                  largura: int = 62) -> None:
    """Cada item num quadro próprio, um embaixo do outro, e o botão Fechar."""
    if not blocos and not rodape:
        aviso(mensagem_vazio)
        return
    quadros = [[sg.Frame("", [[sg.Text(bloco, size=(largura, bloco.count("\n") + 1),
                                       pad=(6, 4))]],
                         pad=(0, 4), relief=sg.RELIEF_SOLID, border_width=1)]
               for bloco in blocos]
    linhas_total = sum(bloco.count("\n") + 2 for bloco in blocos)
    rolagem = linhas_total > 24
    conteudo = sg.Column(quadros, scrollable=rolagem, vertical_scroll_only=True,
                         size=(None, 460) if rolagem else (None, None), pad=(5, 0))
    layout = [_titulo(titulo), [conteudo]]
    if rodape:
        layout.append([sg.Text(rodape, pad=(5, (6, 0)))])
    layout.append(_botoes(("Fechar", "fechar")))
    janela = sg.Window(titulo_janela or titulo, layout, modal=True, finalize=True)
    janela.read()
    janela.close()


def exibir_tabela(itens: list, titulo: str = "Lista") -> None:
    """Tabela simples (usada pelos relatórios). `itens` é uma lista de dicionários."""
    if not itens:
        aviso("Nenhum item encontrado.", titulo)
        return
    colunas: list[str] = []
    for item in itens:
        for coluna in item:
            if coluna not in colunas:
                colunas.append(coluna)
    linhas = [[formatar_valor(item.get(c)) for c in colunas] for item in itens]
    cabecalhos = [c.replace("_", " ").capitalize() for c in colunas]
    layout = [
        _titulo(titulo),
        [sg.Table(values=linhas, headings=cabecalhos, auto_size_columns=True,
                  num_rows=min(15, len(linhas)), justification="left",
                  alternating_row_color=LILAS_CLARO, header_background_color=LILAS,
                  header_text_color=ROXO_ESCURO, selected_row_colors=(ROXO_ESCURO, LILAS))],
        _botoes(("Fechar", "fechar")),
    ]
    janela = sg.Window(titulo, layout, modal=True)
    janela.read()
    janela.close()
