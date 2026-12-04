import unittest

from DAO.EntidadeDAO import EntidadeDAO
from DAO.Excecao import PersistenceException
from Entidade.Exercicio import Exercicio


class TestExercicioDAO(unittest.TestCase):
    def setUp(self) -> None:
        self.dao: EntidadeDAO[Exercicio] = EntidadeDAO(Exercicio)

    def test_salvar_id_inexistente(self) -> None:
        exercicio = Exercicio(1, "Supino Reto", "Peito")
        self.dao.salvar(exercicio)

        encontrado = self.dao.buscar(1)
        self.assertEqual(encontrado, exercicio)
        self.assertEqual(encontrado.nome, "Supino Reto")
        self.assertEqual(encontrado.grupo_muscular, "Peito")
        self.assertEqual(len(self.dao.carregar()), 1)

    def test_salvar_id_existente(self) -> None:
        original = Exercicio(1, "Supino Reto", "Peito")
        duplicado = Exercicio(1, "Agachamento", "Pernas")
        self.dao.salvar(original)

        with self.assertRaises(PersistenceException) as ctx:
            self.dao.salvar(duplicado)

        self.assertEqual(ctx.exception.operacao, "salvar")
        registros = self.dao.carregar()
        self.assertEqual(len(registros), 1)
        self.assertEqual(registros[0].nome, "Supino Reto")
        self.assertEqual(registros[0].grupo_muscular, "Peito")

    def test_atualizar_id_inexistente(self) -> None:
        original = Exercicio(1, "Supino Reto", "Peito")
        self.dao.salvar(original)
        inexistente = Exercicio(9, "Remada", "Costas")

        with self.assertRaises(PersistenceException) as ctx:
            self.dao.atualizar(inexistente)

        self.assertEqual(ctx.exception.operacao, "atualizar")
        registros = self.dao.carregar()
        self.assertEqual(len(registros), 1)
        self.assertEqual(registros[0].id, 1)
        self.assertEqual(registros[0].nome, "Supino Reto")

    def test_atualizar_id_existente(self) -> None:
        original = Exercicio(1, "Supino Reto", "Peito")
        self.dao.salvar(original)
        atualizado = Exercicio(1, "Supino Inclinado", "Peito Superior")

        self.dao.atualizar(atualizado)

        encontrado = self.dao.buscar(1)
        self.assertEqual(len(self.dao.carregar()), 1)
        self.assertEqual(encontrado.nome, "Supino Inclinado")
        self.assertEqual(encontrado.grupo_muscular, "Peito Superior")

    def test_apagar_id_inexistente(self) -> None:
        original = Exercicio(1, "Supino Reto", "Peito")
        self.dao.salvar(original)

        with self.assertRaises(PersistenceException) as ctx:
            self.dao.apagar(9)

        self.assertEqual(ctx.exception.operacao, "apagar")
        registros = self.dao.carregar()
        self.assertEqual(len(registros), 1)
        self.assertEqual(registros[0].id, 1)
        self.assertEqual(registros[0].nome, "Supino Reto")

    def test_apagar_id_existente(self) -> None:
        original = Exercicio(1, "Supino Reto", "Peito")
        self.dao.salvar(original)

        removido = self.dao.apagar(1)

        self.assertEqual(removido, original)
        self.assertEqual(removido.nome, "Supino Reto")
        self.assertEqual(removido.grupo_muscular, "Peito")
        with self.assertRaises(PersistenceException):
            self.dao.buscar(1)

    def test_buscar_id_inexistente(self) -> None:
        with self.assertRaises(PersistenceException) as ctx:
            self.dao.buscar(9)

        self.assertEqual(ctx.exception.operacao, "buscar")

    def test_buscar_id_existente(self) -> None:
        original = Exercicio(1, "Supino Reto", "Peito")
        self.dao.salvar(original)

        encontrado = self.dao.buscar(1)

        self.assertEqual(encontrado, original)
        self.assertEqual(encontrado.nome, "Supino Reto")
        self.assertEqual(encontrado.grupo_muscular, "Peito")


if __name__ == "__main__":
    unittest.main()