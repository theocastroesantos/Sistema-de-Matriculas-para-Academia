import unittest

from DAO.EntidadeDAO import EntidadeDAO
from DAO.Excecao import PersistenceException
from Entidade.Aluno import Aluno


class TestAlunoDAO(unittest.TestCase):
    def setUp(self) -> None:
        self.dao: EntidadeDAO[Aluno] = EntidadeDAO(Aluno)

    def test_salvar_id_inexistente(self) -> None:
        aluno = Aluno(1, "Caio Paixão", "001")
        self.dao.salvar(aluno)

        encontrado = self.dao.buscar(1)
        self.assertEqual(encontrado, aluno)
        self.assertEqual(encontrado.nome, "Caio Paixão")
        self.assertEqual(encontrado.matricula, "001")
        self.assertEqual(len(self.dao.carregar()), 1)

    def test_salvar_id_existente(self) -> None:
        original = Aluno(1, "Caio Paixão", "001")
        duplicado = Aluno(1, "Theo Castro", "002")
        self.dao.salvar(original)

        with self.assertRaises(PersistenceException) as ctx:
            self.dao.salvar(duplicado)

        self.assertEqual(ctx.exception.operacao, "salvar")
        registros = self.dao.carregar()
        self.assertEqual(len(registros), 1)
        self.assertEqual(registros[0].nome, "Caio Paixão")
        self.assertEqual(registros[0].matricula, "001")

    def test_atualizar_id_inexistente(self) -> None:
        original = Aluno(1, "Caio Paixão", "001")
        self.dao.salvar(original)
        inexistente = Aluno(9, "Danilo", "003")

        with self.assertRaises(PersistenceException) as ctx:
            self.dao.atualizar(inexistente)

        self.assertEqual(ctx.exception.operacao, "atualizar")
        registros = self.dao.carregar()
        self.assertEqual(len(registros), 1)
        self.assertEqual(registros[0].id, 1)
        self.assertEqual(registros[0].nome, "Caio Paixão")
        self.assertEqual(registros[0].matricula, "001")

    def test_atualizar_id_existente(self) -> None:
        original = Aluno(1, "Caio Paixão", "001")
        self.dao.salvar(original)
        atualizado = Aluno(1, "Theo Castro", "002")

        self.dao.atualizar(atualizado)

        encontrado = self.dao.buscar(1)
        self.assertEqual(len(self.dao.carregar()), 1)
        self.assertEqual(encontrado.nome, "Theo Castro")
        self.assertEqual(encontrado.matricula, "002")

    def test_apagar_id_inexistente(self) -> None:
        original = Aluno(1, "Danilo", "003")
        self.dao.salvar(original)

        with self.assertRaises(PersistenceException) as ctx:
            self.dao.apagar(9)

        self.assertEqual(ctx.exception.operacao, "apagar")
        registros = self.dao.carregar()
        self.assertEqual(len(registros), 1)
        self.assertEqual(registros[0].id, 1)
        self.assertEqual(registros[0].nome, "Danilo")

    def test_apagar_id_existente(self) -> None:
        original = Aluno(1, "Theo Castro", "002")
        self.dao.salvar(original)

        removido = self.dao.apagar(1)

        self.assertEqual(removido, original)
        self.assertEqual(removido.nome, "Theo Castro")
        self.assertEqual(removido.matricula, "002")
        with self.assertRaises(PersistenceException):
            self.dao.buscar(1)

    def test_buscar_id_inexistente(self) -> None:
        with self.assertRaises(PersistenceException) as ctx:
            self.dao.buscar(9)

        self.assertEqual(ctx.exception.operacao, "buscar")

    def test_buscar_id_existente(self) -> None:
        original = Aluno(1, "Danilo", "003")
        self.dao.salvar(original)

        encontrado = self.dao.buscar(1)

        self.assertEqual(encontrado, original)
        self.assertEqual(encontrado.nome, "Danilo")
        self.assertEqual(encontrado.matricula, "003")


if __name__ == "__main__":
    unittest.main()