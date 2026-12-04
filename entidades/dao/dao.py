import pickle
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any


class DAO(ABC):
    """Base do padrão DAO: guarda os objetos de um tipo num dicionário (chave -> objeto)
    e grava esse dicionário num arquivo próprio com pickle.

    Cada DAO concreto informa o arquivo, a classe aceita e qual atributo é a chave."""

    def __init__(self, datasource: str | Path):
        self.__datasource = Path(datasource)
        self.__cache: dict[Any, Any] = {}
        try:
            self.__load()
        except FileNotFoundError:
            self.__dump()

    # ------------------------------------------------------------ o que cada DAO define
    @abstractmethod
    def tipo_aceito(self) -> type:
        """Classe dos objetos que este DAO guarda."""

    @abstractmethod
    def chave(self, objeto: Any) -> Any:
        """Identificador único do objeto (ex.: CPF ou código)."""

    # ------------------------------------------------------------ arquivo
    @property
    def datasource(self) -> Path:
        return self.__datasource

    def __load(self) -> None:
        with self.__datasource.open("rb") as arquivo:
            dados = pickle.load(arquivo)
        if not isinstance(dados, dict):
            raise ValueError(
                f"O arquivo de dados {self.__datasource} não contém um dicionário."
            )
        self.__cache = dados

    def __dump(self) -> None:
        self.__datasource.parent.mkdir(parents=True, exist_ok=True)
        with self.__datasource.open("wb") as arquivo:
            pickle.dump(self.__cache, arquivo)

    def persistir(self) -> None:
        """Grava o estado atual do cache. Usado quando um objeto já guardado
        foi modificado (ex.: um atendimento ganhou um pagamento)."""
        self.__dump()

    # ------------------------------------------------------------ operações
    def __validar(self, objeto: Any) -> None:
        if not isinstance(objeto, self.tipo_aceito()):
            raise TypeError(
                f"{type(self).__name__} aceita apenas instâncias de "
                f"{self.tipo_aceito().__name__}."
            )

    def add(self, objeto: Any) -> None:
        self.__validar(objeto)
        self.__cache[self.chave(objeto)] = objeto
        self.__dump()

    def update(self, objeto: Any) -> None:
        self.__validar(objeto)
        chave = self.chave(objeto)
        if chave not in self.__cache:
            raise KeyError(f"Objeto com chave {chave} não encontrado em {type(self).__name__}.")
        self.__cache[chave] = objeto
        self.__dump()

    def get(self, chave: Any) -> Any | None:
        return self.__cache.get(chave)

    def remove(self, chave: Any) -> None:
        if chave in self.__cache:
            del self.__cache[chave]
            self.__dump()

    def get_all(self) -> list:
        return list(self.__cache.values())
