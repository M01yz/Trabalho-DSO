from .DAO import DAO
from .paciente import Paciente
from .pessoa import Pessoa


class PessoaDAO(DAO):
    def __init__(self, datasource: str = "pessoas.pkl"):
        super().__init__(datasource)

    def add(self, pessoa: Pessoa) -> None:
        if not isinstance(pessoa, Pessoa):
            raise TypeError("O DAO de pessoas aceita apenas instâncias de Pessoa.")
        super().add(pessoa.cpf, pessoa)

    def get(self, key: str) -> Pessoa | None:
        if not isinstance(key, str):
            raise TypeError("O CPF deve ser informado como texto.")
        pessoa = super().get(key)
        return pessoa if isinstance(pessoa, Pessoa) else None

    def remove(self, key: str) -> None:
        if not isinstance(key, str):
            raise TypeError("O CPF deve ser informado como texto.")
        super().remove(key)


class PacienteDAO(PessoaDAO):
    def __init__(self, datasource: str = "pacientes.pkl"):
        super().__init__(datasource)

    def add(self, paciente: Paciente) -> None:
        if not isinstance(paciente, Paciente):
            raise TypeError("O DAO de pacientes aceita apenas instâncias de Paciente.")
        super().add(paciente)

    def get(self, key: str) -> Paciente | None:
        pessoa = super().get(key)
        return pessoa if isinstance(pessoa, Paciente) else None
