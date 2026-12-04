from abc import ABC, abstractmethod


class Entidade(ABC):
    def __init__(self, id_entidade: int):
        if id_entidade is None or isinstance(id_entidade, bool):
            raise ValueError("id_entidade inválido")
        hash(id_entidade)
        self.__id = id_entidade

    def __setstate__(self, state: dict) -> None:
        state = dict(state)
        tinha_id_legado = "id" in state
        id_legado = state.pop("id", None)
        self.__dict__.update(state)

        if "_Entidade__id" not in self.__dict__ and tinha_id_legado:
            if isinstance(id_legado, str):
                try:
                    id_legado = int(id_legado)
                except ValueError:
                    pass
            if id_legado is None or isinstance(id_legado, bool):
                raise ValueError("id_entidade inválido")
            hash(id_legado)
            self.__id = id_legado

    @property # 
    def id(self) -> int:
        return self.__id

    @abstractmethod
    def __str__(self) -> str:
        return f"id={self.id}"

    def __eq__(self, outro) -> bool:
        if type(self) is type(outro):
            if not hasattr(self, "_Entidade__id") or not hasattr(
                outro, "_Entidade__id"
            ):
                # O pickle pode comparar itens do set antes de restaurar o ID.
                return self is outro
            return type(self.id) is type(outro.id) and self.id == outro.id
        return False

    def __ne__(self, outro) -> bool:
        return not self.__eq__(outro)

    def __lt__(self, outro) -> bool:
        if type(self) is type(outro):
            if not hasattr(self, "_Entidade__id") or not hasattr(
                outro, "_Entidade__id"
            ):
                return NotImplemented
            if type(self.id) is not type(outro.id):
                return NotImplemented
            return self.id < outro.id
        return NotImplemented

    def __le__(self, outro) -> bool:
        if type(self) is type(outro):
            if not hasattr(self, "_Entidade__id") or not hasattr(
                outro, "_Entidade__id"
            ):
                return NotImplemented
            if type(self.id) is not type(outro.id):
                return NotImplemented
            return self.id <= outro.id
        return NotImplemented

    def __gt__(self, outro) -> bool:
        if type(self) is type(outro):
            if not hasattr(self, "_Entidade__id") or not hasattr(
                outro, "_Entidade__id"
            ):
                return NotImplemented
            if type(self.id) is not type(outro.id):
                return NotImplemented
            return self.id > outro.id
        return NotImplemented

    def __ge__(self, outro) -> bool:
        if type(self) is type(outro):
            if not hasattr(self, "_Entidade__id") or not hasattr(
                outro, "_Entidade__id"
            ):
                return NotImplemented
            if type(self.id) is not type(outro.id):
                return NotImplemented
            return self.id >= outro.id
        return NotImplemented

    def __hash__(self) -> int:
        if not hasattr(self, "_Entidade__id"):
            # recria o set após a restauração dos IDs para preservar a proriedade se a == b, hash(a) == hash(b)
            return 0
        return hash((type(self), self.id))