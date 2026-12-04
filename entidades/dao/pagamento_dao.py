from entidades.pagamento import Pagamento

from .dao import DAO


class PagamentoDAO(DAO):
    def __init__(self, datasource: str = "dados/pagamentos.pkl"):
        super().__init__(datasource)

    def tipo_aceito(self) -> type:
        return Pagamento

    def chave(self, objeto: Pagamento) -> str:
        return objeto.id
