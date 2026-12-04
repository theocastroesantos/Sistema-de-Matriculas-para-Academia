import os
import pickle
import tempfile
from typing import Any, Generic, Optional, Set, Tuple, Type, TypeVar
from DAO.Excecao import PersistenceException
from Entidade.Entidade import Entidade

E = TypeVar("E", bound=Entidade)


# nota : picklerror(exceção nativa da biblioteca)

class EntidadeDAO(Generic[E]):
    def __init__(self, tipo_entidade: Optional[Type[E]] = None) -> None:
        self._tipo_entidade: Optional[Type[E]] = tipo_entidade
        self._entidades: Set[E] = set()

    def _validar_entidade(self, operacao: str, entidade: Any) -> None:
        if not isinstance(entidade, Entidade):
            raise PersistenceException(operacao, "objeto não instanciado em entidade", entidade)
        if self._tipo_entidade is not None and not isinstance(entidade, self._tipo_entidade):
            raise PersistenceException(operacao, "entidade incompatível com o tipo gerenciado pelo seu DAO", entidade)

    def _encontrar(self, id_entidade: Any) -> Optional[E]:
        for entidade in self._entidades:
            if type(entidade.id) is type(id_entidade) and entidade.id == id_entidade:
                return entidade
        return None

    def buscar(self, id_entidade: Any) -> E:
        entidade = self._encontrar(id_entidade)
        if entidade is None:
            raise PersistenceException("buscar", "entidade não encontrada", id_entidade)
        return entidade

    def salvar(self, entidade: E) -> None:
        self._validar_entidade("salvar", entidade)

        if entidade in self._entidades or self._encontrar(entidade.id) is not None:
            raise PersistenceException("salvar", "entidade já existe no conjunto", entidade.id)

        try:
            self._entidades.add(entidade)
        except Exception as erro:
            raise PersistenceException("salvar", f"erro ao adicionar entidade: {erro}", entidade)

    def atualizar(self, entidade: E) -> None:
        self._validar_entidade("atualizar", entidade)

        entidade_antiga = self._encontrar(entidade.id)
        if entidade_antiga is None:
            raise PersistenceException("atualizar", "entidade não encontrada", entidade.id)

        try:
            hash(entidade)
        except Exception as erro:
            raise PersistenceException("atualizar", f"erro ao atualizar entidade: {erro}", entidade)

        self._entidades.remove(entidade_antiga)
        try:
            self._entidades.add(entidade)
        except Exception as erro:
            self._entidades.add(entidade_antiga)
            raise PersistenceException("atualizar", f"erro ao atualizar entidade: {erro}", entidade)

    def apagar(self, id_entidade: Any) -> E:
        entidade_alvo = self._encontrar(id_entidade)
        if entidade_alvo is None:
            raise PersistenceException("apagar", "entidade não encontrada", id_entidade)
        self._entidades.remove(entidade_alvo)
        return entidade_alvo

    def carregar(self) -> Tuple[E, ...]:
        if not self._entidades:
            raise PersistenceException("carregar", "conjunto vazio")
        try:
            return tuple(sorted(self._entidades))
        except TypeError as erro:
            raise PersistenceException("carregar", f"erro ao ordenar entidades: {erro}")

    def persistir(self, nome_arquivo: str) -> None:
        if not isinstance(nome_arquivo, str) or not nome_arquivo.strip():
            raise PersistenceException("persistir", "nome de arquivo inválido", nome_arquivo)

        diretorio = os.path.dirname(os.path.abspath(nome_arquivo)) or "."
        caminho_temp: Optional[str] = None
        try:
            with tempfile.NamedTemporaryFile("wb", dir=diretorio, delete=False) as arquivo_temp:
                caminho_temp = arquivo_temp.name
                pickle.dump(self._entidades, arquivo_temp)
            os.replace(caminho_temp, nome_arquivo)
        except (OSError, pickle.PickleError, TypeError, AttributeError) as erro:
            if caminho_temp is not None and os.path.exists(caminho_temp):
                try:
                    os.remove(caminho_temp)
                except OSError:
                    pass
            raise PersistenceException("persistir", f"falha ao gravar arquivo: {erro}", nome_arquivo)

    def recuperar(self, nome_arquivo: str) -> None:
        if not isinstance(nome_arquivo, str) or not nome_arquivo.strip():
            raise PersistenceException("recuperar", "nome de arquivo inválido", nome_arquivo)

        try:
            with open(nome_arquivo, "rb") as arquivo:
                dados = pickle.load(arquivo)
                if not isinstance(dados, set):
                    raise PersistenceException("recuperar", "formatação de dados inválida no arquivo", nome_arquivo)
                for item in dados:
                    if not isinstance(item, Entidade) or not hasattr(item, "_Entidade__id"):
                        raise PersistenceException("recuperar", "formatação de dados inválida no arquivo", nome_arquivo)
                    if self._tipo_entidade is not None and not isinstance(item, self._tipo_entidade):
                        raise PersistenceException("recuperar", "entidade incompatível com o tipo gerenciado pelo DAO", nome_arquivo)
                self._entidades = set(dados)
        except FileNotFoundError:
            self._entidades = set()
        except PersistenceException:
            raise
        except (OSError, pickle.UnpicklingError, EOFError, AttributeError, ModuleNotFoundError, ValueError, TypeError) as erro: # tipos de exceção relacionadas a arquivo corrompido
            raise PersistenceException("recuperar", f"arquivo corrompido: {erro}", nome_arquivo)
