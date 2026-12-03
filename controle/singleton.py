class Singleton:
    _instancia = None

    def __init_subclass__(cls) -> None:
        super().__init_subclass__()
        cls._instancia = None

    def __new__(cls, *args, **kwargs):
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
        return cls._instancia
