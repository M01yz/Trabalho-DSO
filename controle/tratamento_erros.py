from collections.abc import Callable

from exceptions.erro_operacao_cancelada import OperacaoCanceladaException
from exceptions.erro_regra_negocio import ErroRegraNegocio


def executar_com_tratamento(
    acao: Callable[[], object],
    exibir_mensagem: Callable[[str], None],
) -> bool:
    """Executa uma opção do menu. Cancelar só volta ao menu; erros de regra de negócio
    viram uma mensagem para o usuário. Devolve True se a ação terminou sem erro."""
    try:
        acao()
    except OperacaoCanceladaException:
        return False
    except (ErroRegraNegocio, ValueError) as erro:
        exibir_mensagem(f"Não foi possível concluir a operação:\n{erro}")
        return False
    return True


def abrir_menu(
    escolher_opcao: Callable[[], str | None],
    acoes: dict[str, Callable[[], object]],
    exibir_mensagem: Callable[[str], None],
) -> None:
    """Repete o menu até o usuário clicar em Retornar (escolher_opcao devolve None)."""
    while True:
        opcao = escolher_opcao()
        if opcao is None:
            return
        executar_com_tratamento(acoes[opcao], exibir_mensagem)
