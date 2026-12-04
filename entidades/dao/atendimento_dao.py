from entidades.atendimento import Atendimento

from .dao import DAO


class AtendimentoDAO(DAO):
    def __init__(self, datasource: str = "dados/atendimentos.pkl"):
        super().__init__(datasource)

    def tipo_aceito(self) -> type:
        return Atendimento

    def chave(self, objeto: Atendimento) -> str:
        return objeto.id
