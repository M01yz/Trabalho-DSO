from datetime import date

from .pessoa import Pessoa


class Profissional(Pessoa):
    def __init__(
        self,
        nome: str,
        cpf: str,
        celular: str,
        especialidade: str,
        registro_profissional: str,
        data_nascimento: date,
    ):
        super().__init__(nome, cpf, celular, data_nascimento)
        self.__especialidade = especialidade
        self.__registro_profissional = registro_profissional

    @property
    def especialidade(self):
        return self.__especialidade

    @especialidade.setter
    def especialidade(self, especialidade):
        self.__especialidade = especialidade

    @property
    def registro_profissional(self):
        return self.__registro_profissional

    @registro_profissional.setter
    def registro_profissional(self, registro_profissional: str):
        self.__registro_profissional = registro_profissional

    def tipo_pessoa(self) -> str:
        return "Profissional"
