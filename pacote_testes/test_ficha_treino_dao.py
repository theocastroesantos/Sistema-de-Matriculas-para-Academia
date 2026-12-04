import unittest

from DAO.EntidadeDAO import EntidadeDAO
from DAO.Excecao import PersistenceException
from Entidade.Aluno import Aluno
from Entidade.Exercicio import Exercicio
from Entidade.FichaTreino import FichaTreino
from Entidade.Instrutor import Instrutor
from Entidade.ItemFicha import ItemFicha


class TestFichaTreinoDAO(unittest.TestCase):
    def setUp(self) -> None:
        self.dao: EntidadeDAO[FichaTreino] = EntidadeDAO(FichaTreino)
        self.aluno_1 = Aluno(1, "Theo", "MAT001")
        self.aluno_2 = Aluno(2, "Luciano", "MAT002")
        self.aluno_3 = Aluno(3, "Danilo", "MAT003")
        self.instrutor_1 = Instrutor(1, "Fulano", "1")
        self.instrutor_2 = Instrutor(2, "Ciclano", "2")
        self.instrutor_3 = Instrutor(3, "Fantasma", "3")
        self.instrutor_4 = Instrutor(4, "Alguem", "4")
        self.exercicio_1 = Exercicio(1, "Supino Reto", "Peito")
        self.exercicio_2 = Exercicio(2, "Agachamento", "Pernas")

    def _criar_ficha_com_item(
        self,
        id_ficha: int,
        aluno: Aluno,
        instrutor: Instrutor,
        id_item: int,
        exercicio: Exercicio,
        series: int,
        repeticoes: int,
    ) -> FichaTreino:
        ficha = FichaTreino(id_ficha, aluno, instrutor)
        item = ItemFicha(id_item, exercicio, series, repeticoes, id_ficha)
        ficha.adicionar_item(item)
        return ficha

    def test_salvar_id_inexistente(self) -> None:
        ficha = self._criar_ficha_com_item(
            1, self.aluno_1, self.instrutor_1, 1, self.exercicio_1, 3, 12
        )
        self.dao.salvar(ficha)

        encontrada = self.dao.buscar(1)
        self.assertEqual(encontrada, ficha)
        self.assertEqual(encontrada.aluno, self.aluno_1)
        self.assertEqual(encontrada.instrutor, self.instrutor_1)
        self.assertEqual(len(encontrada.itens), 1)
        self.assertEqual(encontrada.itens[0].exercicio, self.exercicio_1)
        self.assertEqual(encontrada.itens[0].series, 3)
        self.assertEqual(encontrada.itens[0].repeticoes, 12)
        self.assertEqual(encontrada.itens[0].id_ficha, 1)
        self.assertEqual(len(self.dao.carregar()), 1)

    def test_salvar_id_existente(self) -> None:
        original = self._criar_ficha_com_item(
            1, self.aluno_1, self.instrutor_1, 1, self.exercicio_1, 3, 12
        )
        duplicada = self._criar_ficha_com_item(
            1, self.aluno_2, self.instrutor_2, 2, self.exercicio_2, 4, 8
        )
        self.dao.salvar(original)

        with self.assertRaises(PersistenceException) as ctx:
            self.dao.salvar(duplicada)

        self.assertEqual(ctx.exception.operacao, "salvar")
        registros = self.dao.carregar()
        self.assertEqual(len(registros), 1)
        self.assertEqual(registros[0].aluno, self.aluno_1)
        self.assertEqual(len(registros[0].itens), 1)
        self.assertEqual(registros[0].itens[0].exercicio, self.exercicio_1)

    def test_atualizar_id_inexistente(self) -> None:
        original = self._criar_ficha_com_item(
            1, self.aluno_1, self.instrutor_1, 1, self.exercicio_1, 3, 12
        )
        self.dao.salvar(original)
        inexistente = self._criar_ficha_com_item(
            9, self.aluno_3, self.instrutor_3, 2, self.exercicio_2, 4, 10
        )

        with self.assertRaises(PersistenceException) as ctx:
            self.dao.atualizar(inexistente)

        self.assertEqual(ctx.exception.operacao, "atualizar")
        registros = self.dao.carregar()
        self.assertEqual(len(registros), 1)
        self.assertEqual(registros[0].id, 1)
        self.assertEqual(registros[0].aluno, self.aluno_1)
        self.assertEqual(registros[0].itens[0].exercicio, self.exercicio_1)

    def test_atualizar_id_existente(self) -> None:
        original = self._criar_ficha_com_item(
            1, self.aluno_1, self.instrutor_1, 1, self.exercicio_1, 3, 12
        )
        self.dao.salvar(original)
        atualizada = self._criar_ficha_com_item(
            1, self.aluno_2, self.instrutor_2, 2, self.exercicio_2, 5, 6
        )

        self.dao.atualizar(atualizada)

        encontrada = self.dao.buscar(1)
        self.assertEqual(len(self.dao.carregar()), 1)
        self.assertEqual(encontrada.aluno, self.aluno_2)
        self.assertEqual(encontrada.instrutor, self.instrutor_2)
        self.assertEqual(len(encontrada.itens), 1)
        self.assertEqual(encontrada.itens[0].exercicio, self.exercicio_2)
        self.assertEqual(encontrada.itens[0].series, 5)
        self.assertEqual(encontrada.itens[0].repeticoes, 6)

    def test_apagar_id_inexistente(self) -> None:
        original = self._criar_ficha_com_item(
            1, self.aluno_3, self.instrutor_3, 1, self.exercicio_1, 3, 12
        )
        self.dao.salvar(original)

        with self.assertRaises(PersistenceException) as ctx:
            self.dao.apagar(9)

        self.assertEqual(ctx.exception.operacao, "apagar")
        registros = self.dao.carregar()
        self.assertEqual(len(registros), 1)
        self.assertEqual(registros[0].id, 1)
        self.assertEqual(registros[0].aluno, self.aluno_3)
        self.assertEqual(len(registros[0].itens), 1)

    def test_apagar_id_existente(self) -> None:
        original = self._criar_ficha_com_item(
            1, self.aluno_2, self.instrutor_4, 1, self.exercicio_1, 3, 12
        )
        self.dao.salvar(original)

        removida = self.dao.apagar(1)

        self.assertEqual(removida, original)
        self.assertEqual(removida.aluno, self.aluno_2)
        self.assertEqual(removida.instrutor, self.instrutor_4)
        self.assertEqual(len(removida.itens), 1)
        self.assertEqual(removida.itens[0].exercicio, self.exercicio_1)
        with self.assertRaises(PersistenceException):
            self.dao.buscar(1)

    def test_buscar_id_inexistente(self) -> None:
        with self.assertRaises(PersistenceException) as ctx:
            self.dao.buscar(9)

        self.assertEqual(ctx.exception.operacao, "buscar")

    def test_buscar_id_existente(self) -> None:
        original = self._criar_ficha_com_item(
            1, self.aluno_3, self.instrutor_4, 1, self.exercicio_1, 3, 12
        )
        self.dao.salvar(original)

        encontrada = self.dao.buscar(1)

        self.assertEqual(encontrada, original)
        self.assertEqual(encontrada.aluno, self.aluno_3)
        self.assertEqual(encontrada.instrutor, self.instrutor_4)
        self.assertEqual(len(encontrada.itens), 1)
        self.assertEqual(encontrada.itens[0].exercicio, self.exercicio_1)


if __name__ == "__main__":
    unittest.main()