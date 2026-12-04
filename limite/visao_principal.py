import FreeSimpleGUI as sg

from ._entrada import (
    BRANCO,
    ROXO_ESCURO,
    menu_botoes,
    selecionar_item,
    solicitar_inteiro,
    solicitar_texto,
)

# Cada botão do menu principal -> número do cadastro (mesma numeração de menu_cadastros)
_CADASTROS = {
    "clinica": 1,
    "tipo_atendimento": 2,
    "paciente": 3,
    "profissional": 4,
    "responsavel_legal": 5,
}
# Botões que continuam devolvendo o número do menu principal original
_REGISTROS = {"atendimentos": 2, "pagamentos": 3, "relatorios": 4, "procedimentos": 5}


def _botao(texto: str, chave: str, largura: int = 24) -> sg.Button:
    return sg.Button(texto, key=chave, size=(largura, 1), pad=(5, 5), border_width=1)


def _secao(titulo: str, linhas: list) -> sg.Frame:
    return sg.Frame(
        titulo,
        linhas,
        font=("Helvetica", 10, "bold"),
        title_color=ROXO_ESCURO,
        background_color=BRANCO,
        pad=(0, 8),
    )


class VisaoPrincipal:
    def __init__(self):
        self._cadastro_escolhido: int | None = None
        self._voltar_ao_principal = False

    def menu_principal(self) -> int:
        """Tela inicial. Devolve 1 a 4 como antes, 5 para Procedimentos (novo), ou 0 para sair
        (botão ou fechar a janela).

        Os botões de cadastro devolvem 1 (Cadastros) e guardam qual cadastro foi escolhido;
        menu_cadastros() usa essa escolha sem abrir outra janela."""
        self._cadastro_escolhido = None
        self._voltar_ao_principal = False

        layout = [
            [sg.Text("Sistema de Atendimento de Clínicas", font=("Helvetica", 16, "bold"),
                    pad=(0, (0, 10)))],
            [_secao("Cadastros", [
                [_botao("Pacientes", "paciente"), _botao("Profissionais", "profissional")],
                [_botao("Clínicas", "clinica"), _botao("Tipos de atendimento", "tipo_atendimento")],
                [_botao("Responsáveis legais", "responsavel_legal")],
            ])],
            [_secao("Registros", [
                [_botao("Atendimentos", "atendimentos"), _botao("Procedimentos", "procedimentos")],
                [_botao("Pagamentos", "pagamentos")],
            ])],
            [_secao("Consultas", [[_botao("Relatórios", "relatorios")]])],
            [sg.Button("Finalizar sistema", key="sair", size=(18, 1), pad=(0, 12), border_width=1)],
        ]
        janela = sg.Window("Clínicas", layout, margins=(20, 16), background_color=BRANCO)
        evento, _ = janela.read()
        janela.close()

        if evento in _CADASTROS:
            self._cadastro_escolhido = _CADASTROS[evento]
            return 1
        return _REGISTROS.get(evento, 0)  # "sair" ou janela fechada -> 0

    def menu_cadastros(self) -> int:
        """Devolve 1 a 6, ou 0 para Voltar.

        Se o usuário veio de um botão do menu principal, devolve esse cadastro direto e,
        na chamada seguinte (ao voltar das operações), devolve 0 para retornar ao menu principal."""
        if self._cadastro_escolhido is not None:
            escolha, self._cadastro_escolhido = self._cadastro_escolhido, None
            self._voltar_ao_principal = True
            return escolha
        if self._voltar_ao_principal:
            self._voltar_ao_principal = False
            return 0
        return menu_botoes(
            "Cadastros",
            [
                "Clínicas",
                "Tipos de atendimento",
                "Pacientes",
                "Profissionais",
                "Responsáveis legais",
                "Procedimentos",
            ],
        )

    def menu_operacoes(self, descricao: str) -> int:
        """Devolve 1 a 4 (Incluir, Alterar, Excluir, Listar), ou 0 para Voltar."""
        return menu_botoes(descricao, ["Incluir", "Alterar", "Excluir", "Listar"])

    def solicitar_id(self, tipo: str) -> int | str:
        if tipo in ("paciente", "profissional", "responsavel_legal"):
            return solicitar_texto("CPF: ")
        if tipo == "procedimento":
            return solicitar_inteiro("ID do procedimento: ")
        raise ValueError(
            f"Este cadastro não possui identificador informado pelo usuário: {tipo}."
        )

    def exibir_mensagem(self, mensagem: str) -> None:
        sg.popup(mensagem, title="Aviso")

    def solicitar_numero_da_lista(self, descricao: str, itens: list | None = None) -> int:
        """Sem `itens`: pede o número digitado, como antes.
        Com `itens`: mostra a tabela, o usuário clica na linha e o método devolve
        a posição dela (1, 2, 3...). Só use `itens` se o número da lista for a posição."""
        if itens is None:
            return solicitar_inteiro(f"Selecione o número do {descricao}: ")
        escolhido = selecionar_item(itens, f"Selecione o {descricao}")
        return itens.index(escolhido) + 1