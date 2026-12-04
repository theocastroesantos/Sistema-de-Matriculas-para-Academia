from typing import Any, Dict, Iterable, Optional, Tuple, Type, TypeVar
from DAO.EntidadeDAO import EntidadeDAO
from DAO.Excecao import PersistenceException
from Entidade.Entidade import Entidade


E = TypeVar("E", bound=Entidade) # E está limitado por entidade ou subclasses entidade. 


class ControladorDAO:
    _instancia: Optional["ControladorDAO"] = None  # opcionalmente a instancia deve ser entidade ou none.
    _daos: Dict[Type[Entidade], EntidadeDAO]
    _inicializado: bool = False # em primeira análise o sistema não está inicializado

    def __new__(cls, tipos_DAO: Optional[Iterable[Type[Entidade]]] = None) -> "ControladorDAO":
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
            cls._instancia._daos = {}
        return cls._instancia # se já existe, retorna a referencia.

    def __init__(self, tipos_DAO: Optional[Iterable[Type[Entidade]]] = None) -> None:
        if not self._inicializado:
            self._inicializado = True
        if tipos_DAO is not None:
            for tipo_DAO in tipos_DAO:
                self._registrar_dao(tipo_DAO)

    def _registrar_dao(self, tipo_DAO: Type[Entidade]) -> None:
        if not isinstance(tipo_DAO, type) or not issubclass(tipo_DAO, Entidade) or tipo_DAO is Entidade:
            raise PersistenceException(
                "inicializar DAO",
                "Tipo inválido ou não é subclasse de Entidade",
                tipo_DAO,
            )
        if tipo_DAO not in self._daos:
            self._daos[tipo_DAO] = EntidadeDAO(tipo_DAO)

    def _validar_matricula_unica(self, operacao: str, entidade: Entidade, ignorar_id: Optional[Any] = None) -> None:
        if not hasattr(entidade, "matricula"):
            return
        dao = self.gerenciaDAO(type(entidade))
        try:
            existentes = dao.carregar()
        except PersistenceException:
            return
        matricula_nova = str(entidade.matricula).strip()
        for existente in existentes:
            if ignorar_id is not None and existente.id == ignorar_id:
                continue
            if str(getattr(existente, "matricula", "")).strip() == matricula_nova:
                raise PersistenceException(operacao, "matrícula já cadastrada", matricula_nova)

    @property # cria um atributo somente de leitura para evitar modificações erradas.
    def DAOS(self) -> Dict[Type[Entidade], EntidadeDAO]:
        return dict(self._daos)

    def gerenciaDAO(self, tipo_DAO: Type[E]) -> EntidadeDAO:
        if not isinstance(tipo_DAO, type) or not issubclass(tipo_DAO, Entidade) or tipo_DAO not in self._daos:
            raise PersistenceException(
                "gerenciar DAO",
                "Entidade não gerenciada pelo controlador",
                tipo_DAO,
            )
        return self._daos[tipo_DAO]

    def salvar(self, entidade: E) -> None:
        if not isinstance(entidade, Entidade):
            raise PersistenceException("salvar", "objeto não é uma instância de Entidade", entidade)
        self._validar_matricula_unica("salvar", entidade)
        self.gerenciaDAO(type(entidade)).salvar(entidade)

    def atualizar(self, entidade: E) -> None:
        if not isinstance(entidade, Entidade):
            raise PersistenceException("atualizar", "Objeto não é uma instância de Entidade", entidade)
        self._validar_matricula_unica("atualizar", entidade, ignorar_id=entidade.id)
        self.gerenciaDAO(type(entidade)).atualizar(entidade)

    def apagar(self, tipo_DAO: Type[E], id_entidade: Any) -> E:
        return self.gerenciaDAO(tipo_DAO).apagar(id_entidade)

    def buscar(self, tipo_DAO: Type[E], id_entidade: Any) -> E:
        return self.gerenciaDAO(tipo_DAO).buscar(id_entidade)

    def carregar(self, tipo_DAO: Type[E]) -> Tuple[E, ...]:
        return self.gerenciaDAO(tipo_DAO).carregar()

    def persistir(self, tipo_DAO: Type[E], nome_arquivo: Optional[str] = None) -> None:
        arquivo = nome_arquivo if nome_arquivo is not None and nome_arquivo.strip() else tipo_DAO.__name__
        self.gerenciaDAO(tipo_DAO).persistir(arquivo)

    def recuperar(self, tipo_DAO: Type[E], nome_arquivo: Optional[str] = None) -> None:
        arquivo = nome_arquivo if nome_arquivo is not None and nome_arquivo.strip() else tipo_DAO.__name__
        self.gerenciaDAO(tipo_DAO).recuperar(arquivo)