from entidades.clinica import Clinica

from .dao import DAO


class ClinicaDAO(DAO):
    def __init__(self, datasource: str = "dados/clinicas.pkl"):
        super().__init__(datasource)

    def tipo_aceito(self) -> type:
        return Clinica

    def chave(self, objeto: Clinica) -> str:
        return objeto.id
