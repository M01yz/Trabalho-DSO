from ._entrada import exibir_tabela, menu_botoes


class VisaoRelatorios:
    def menu_relatorios(self) -> int:
        """Devolve 1 a 4, ou 0 se o usuário clicar em Voltar / fechar a janela."""
        return menu_botoes(
            "Relatórios",
            [
                "Clínicas com mais atendimentos",
                "Atendimentos por valor",
                "Procedimentos mais populares",
                "Procedimentos por custo",
            ],
        )

    def exibir_tabela(self, dados: list, titulo: str = "Relatório") -> None:
        exibir_tabela(dados, titulo)
    