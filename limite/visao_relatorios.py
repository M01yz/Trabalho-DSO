from ._entrada import aviso, exibir_tabela, menu_botoes


class VisaoRelatorios:
    def menu_relatorios(self) -> int:
        """Devolve 1 a 4, ou 0 para Retornar / fechar a janela."""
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

    def exibir_mensagem(self, texto: str) -> None:
        aviso(texto)
