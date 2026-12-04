from datetime import date

from .pessoa import Pessoa


class Paciente(Pessoa):
    def __init__(self, data_nascimento: date, nome: str, cpf: str, celular: str):
        super().__init__(nome, cpf, celular, data_nascimento)

    def pode_atender_sozinho(self, data: date) -> bool:
        return self.maior_de_idade(data)

    def tipo_pessoa(self) -> str:
        return "Paciente"
