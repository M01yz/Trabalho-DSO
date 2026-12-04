import FreeSimpleGUI as sg

from ._entrada import FONTE_TITULO, aviso

_LARGURA = 22


def _coluna(titulo: str, botoes: list[tuple[str, str]]) -> sg.Column:
    linhas = [[sg.Text(titulo, font=("Segoe UI", 9), pad=(5, (0, 4)))]]
    linhas += [[sg.Button(texto, key=chave, size=(_LARGURA, 1))] for texto, chave in botoes]
    return sg.Column(linhas, vertical_alignment="top", pad=((0, 12), 0))


class VisaoPrincipal:
    def menu_principal(self) -> str | None:
        """Tela inicial. Devolve a chave do botão clicado ("paciente", "profissional",
        "clinica", "tipo_atendimento", "responsavel_legal", "atendimentos",
        "procedimentos", "pagamentos", "relatorios"), ou None para Finalizar sistema
        (ou fechar a janela)."""
        layout = [
            [sg.Text("Sistema de Clínicas do Moonie e da Bianca", font=FONTE_TITULO,
                     pad=(5, (0, 14)))],
            [
                _coluna("Cadastros", [
                    ("Pacientes", "paciente"),
                    ("Profissionais", "profissional"),
                    ("Clínicas", "clinica"),
                    ("Tipos de atendimento", "tipo_atendimento"),
                    ("Responsáveis legais", "responsavel_legal"),
                ]),
                _coluna("Registros", [
                    ("Atendimentos", "atendimentos"),
                    ("Procedimentos", "procedimentos"),
                    ("Pagamentos", "pagamentos"),
                ]),
                _coluna("Consultas", [("Relatórios", "relatorios")]),
            ],
            [sg.Button("Finalizar sistema", key="sair", size=(16, 1), pad=(5, (16, 0)))],
        ]
        janela = sg.Window("Clínicas", layout, margins=(18, 14))
        evento, _ = janela.read()
        janela.close()
        return None if evento in (None, "sair") else evento

    def exibir_mensagem(self, mensagem: str) -> None:
        aviso(mensagem)
