from abc import ABC, abstractmethod
from datetime import date, datetime

from exceptions.erro_cadastro_invalido import ErroCadastroInvalido


class Pessoa(ABC):
    def __init__(self, nome: str, cpf: str, celular: str, data_nascimento: date):
        self.__nome = nome
        self.__cpf = cpf
        self.__celular = celular
        self.data_nascimento = data_nascimento

    @property
    def nome(self):
        return self.__nome

    @nome.setter
    def nome(self, nome):
        self.__nome = nome

    @property
    def cpf(self):
        return self.__cpf

    @cpf.setter
    def cpf(self, cpf):
        self.__cpf = cpf

    @property
    def celular(self):
        return self.__celular

    @celular.setter
    def celular(self, celular):
        self.__celular = celular

    @property
    def data_nascimento(self) -> date:
        return self.__data_nascimento

    @data_nascimento.setter
    def data_nascimento(self, data_nascimento: date) -> None:
        if not isinstance(data_nascimento, date) or isinstance(data_nascimento, datetime):
            raise ErroCadastroInvalido("A data de nascimento deve ser uma data válida.")
        self.__data_nascimento = data_nascimento

    def idade_na_data(self, data: date) -> int:
        if not isinstance(data, date) or isinstance(data, datetime):
            raise ErroCadastroInvalido(
                "A data de referência para calcular a idade é inválida."
            )
        nascimento = self.__data_nascimento
        return data.year - nascimento.year - (
            (data.month, data.day) < (nascimento.month, nascimento.day)
        )

    def maior_de_idade(self, data: date) -> bool:
        return self.idade_na_data(data) >= 18

    def validar_cpf(self) -> bool:
        return len(self.cpf) == 11 and self.cpf.isdigit()

    @abstractmethod
    def tipo_pessoa(self) -> str:
        pass
