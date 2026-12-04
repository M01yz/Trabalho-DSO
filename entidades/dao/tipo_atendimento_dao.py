from entidades.tipo_atendimento import TipoAtendimento

from .dao import DAO


class TipoAtendimentoDAO(DAO):
    def __init__(self, datasource: str = "dados/tipos_atendimento.pkl"):
        super().__init__(datasource)

    def tipo_aceito(self) -> type:
        return TipoAtendimento

    def chave(self, objeto: TipoAtendimento) -> str:
        return objeto.id
