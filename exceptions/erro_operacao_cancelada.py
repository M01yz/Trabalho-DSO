class OperacaoCanceladaException(Exception):
    """Levantada pela camada de limite quando o usuário desiste de uma operação,
    clicando em Cancelar/Voltar ou fechando a janela.

    Não é um erro: o controlador captura a exceção e simplesmente volta ao menu.
    """

    def __init__(self, mensagem: str = "Operação cancelada pelo usuário."):
        super().__init__(mensagem)
