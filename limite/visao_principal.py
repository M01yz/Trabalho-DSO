import FreeSimpleGUI as sg

from ._entrada import (
    menu_botoes,
    selecionar_item,
    solicitar_inteiro,
    solicitar_texto,
)


class VisaoPrincipal:
    def menu_principal(self) -> int:
        """Devolve 1 a 4, ou 0 para Sair (também ao fechar a janela)."""
        return menu_botoes(
            "Sistema de Gestão",
            ["Cadastros", "Atendimentos", "Pagamentos", "Relatórios"],
            voltar="Sair",
        )

    def menu_cadastros(self) -> int:
        """Devolve 1 a 6, ou 0 para Voltar."""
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
