from datetime import date

from .pagamento import Pagamento


class PagamentoDinheiro(Pagamento):
    def __init__(
        self,
        id: str,
        data_pagamento: date,
        valor_pago: float,
        parcelas: int = 1,
        atendimento_id: str | None = None,
    ):
        super().__init__(id, data_pagamento, valor_pago, parcelas, atendimento_id)

    @property
    def modalidade(self) -> str:
        return "dinheiro"

    def validar_modalidade(self) -> None:
        return None