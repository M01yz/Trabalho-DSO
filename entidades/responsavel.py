from datetime import date

from .pessoa import Pessoa


class ResponsavelLegal(Pessoa):
    """Acompanhante maior de idade de um paciente menor."""

    def __init__(self, nome: str, cpf: str, celular: str, data_nascimento: date):
        super().__init__(nome, cpf, celular, data_nascimento)

    def tipo_pessoa(self) -> str:
        return "Responsável"


Responsavel = ResponsavelLegal
