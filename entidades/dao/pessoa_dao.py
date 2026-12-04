"""Pessoas (pacientes, profissionais e responsáveis legais) num único arquivo,
usando o CPF como chave: assim o CPF não se repete entre os três tipos."""
from entidades.pessoa import Pessoa

from .dao import DAO


class PessoaDAO(DAO):
    def __init__(self, datasource: str = "dados/pessoas.pkl"):
        super().__init__(datasource)

    def tipo_aceito(self) -> type:
        return Pessoa

    def chave(self, objeto: Pessoa) -> str:
        return objeto.cpf
