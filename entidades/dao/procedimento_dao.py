from entidades.procedimento import Procedimento

from .dao import DAO


class ProcedimentoDAO(DAO):
    def __init__(self, datasource: str = "dados/procedimentos.pkl"):
        super().__init__(datasource)

    def tipo_aceito(self) -> type:
        return Procedimento

    def chave(self, objeto: Procedimento) -> str:
        return objeto.id
