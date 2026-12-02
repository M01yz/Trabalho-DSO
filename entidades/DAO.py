import pickle
from pathlib import Path
from typing import Any


class DAO:
    def __init__(self, datasource: str | Path):
        self.__datasource = Path(datasource)
        self.__cache: dict[Any, Any] = {}
        try:
            self.__load()
        except FileNotFoundError:
            self.__dump()

    def __load(self) -> None:
        with self.__datasource.open("rb") as arquivo:
            dados = pickle.load(arquivo)
        if not isinstance(dados, dict):
            raise ValueError(
                f"O arquivo de dados {self.__datasource} não contém um dicionário."
            )
        self.__cache = dados

    def __dump(self) -> None:
        with self.__datasource.open("wb") as arquivo:
            pickle.dump(self.__cache, arquivo)

    def add(self, key: Any, objeto: Any) -> None:
        self.__cache[key] = objeto
        self.__dump()

    def get(self, key: Any) -> Any | None:
        return self.__cache.get(key)

    def remove(self, key: Any) -> None:
        if key in self.__cache:
            del self.__cache[key]
            self.__dump()

    def get_all(self):
        return self.__cache.values()

    def replace_all(self, dados: dict[Any, Any]) -> None:
        self.__cache = dict(dados)
        self.__dump()
