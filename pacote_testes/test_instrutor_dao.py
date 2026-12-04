import unittest

from DAO.EntidadeDAO import EntidadeDAO
from DAO.Excecao import PersistenceException
from Entidade.Instrutor import Instrutor


class TestInstrutorDAO(unittest.TestCase):
    def setUp(self) -> None:
        self.dao: EntidadeDAO[Instrutor] = EntidadeDAO(Instrutor)

    def test_salvar_id_inexistente(self) -> None:
        instrutor = Instrutor(1, "Alguem", "1")
        self.dao.salvar(instrutor)

        encontrado = self.dao.buscar(1)
        self.assertEqual(encontrado, instrutor)
        self.assertEqual(encontrado.nome, "Alguem")
        self.assertEqual(encontrado.cref, "1")
        self.assertEqual(len(self.dao.carregar()), 1)

    def test_salvar_id_existente(self) -> None:
        original = Instrutor(1, "Alguem", "1")
        duplicado = Instrutor(1, "Outro Instrutor", "9")
        self.dao.salvar(original)

        with self.assertRaises(PersistenceException) as ctx:
            self.dao.salvar(duplicado)

        self.assertEqual(ctx.exception.operacao, "salvar")
        registros = self.dao.carregar()
        self.assertEqual(len(registros), 1)
        self.assertEqual(registros[0].nome, "Alguem")
        self.assertEqual(registros[0].cref, "1")

    def test_atualizar_id_inexistente(self) -> None:
        original = Instrutor(1, "Alguem", "1")
        self.dao.salvar(original)
        inexistente = Instrutor(9, "Fantasma", "9")

        with self.assertRaises(PersistenceException) as ctx:
            self.dao.atualizar(inexistente)

        self.assertEqual(ctx.exception.operacao, "atualizar")
        registros = self.dao.carregar()
        self.assertEqual(len(registros), 1)
        self.assertEqual(registros[0].id, 1)
        self.assertEqual(registros[0].nome, "Alguem")

    def test_atualizar_id_existente(self) -> None:
        original = Instrutor(1, "Alguem", "1")
        self.dao.salvar(original)
        atualizado = Instrutor(1, "Fulano", "2")

        self.dao.atualizar(atualizado)

        encontrado = self.dao.buscar(1)
        self.assertEqual(len(self.dao.carregar()), 1)
        self.assertEqual(encontrado.nome, "Fulano")
        self.assertEqual(encontrado.cref, "2")

    def test_apagar_id_inexistente(self) -> None:
        original = Instrutor(1, "Alguem", "1")
        self.dao.salvar(original)

        with self.assertRaises(PersistenceException) as ctx:
            self.dao.apagar(9)

        self.assertEqual(ctx.exception.operacao, "apagar")
        registros = self.dao.carregar()
        self.assertEqual(len(registros), 1)
        self.assertEqual(registros[0].id, 1)
        self.assertEqual(registros[0].nome, "Alguem")

    def test_apagar_id_existente(self) -> None:
        original = Instrutor(1, "Alguem", "1")
        self.dao.salvar(original)

        removido = self.dao.apagar(1)

        self.assertEqual(removido, original)
        self.assertEqual(removido.nome, "Alguem")
        self.assertEqual(removido.cref, "1")
        with self.assertRaises(PersistenceException):
            self.dao.buscar(1)

    def test_buscar_id_inexistente(self) -> None:
        with self.assertRaises(PersistenceException) as ctx:
            self.dao.buscar(9)

        self.assertEqual(ctx.exception.operacao, "buscar")

    def test_buscar_id_existente(self) -> None:
        original = Instrutor(1, "Alguem", "1")
        self.dao.salvar(original)

        encontrado = self.dao.buscar(1)

        self.assertEqual(encontrado, original)
        self.assertEqual(encontrado.nome, "Alguem")
        self.assertEqual(encontrado.cref, "1")


if __name__ == "__main__":
    unittest.main()