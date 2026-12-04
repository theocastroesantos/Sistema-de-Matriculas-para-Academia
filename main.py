from Visao.Formularios import construir_formularios
from Visao.Menu import Menu
from DAO.ControladorDAO import ControladorDAO
from DAO.Excecao import PersistenceException
from Entidade.Aluno import Aluno
from Entidade.Exercicio import Exercicio
from Entidade.FichaTreino import FichaTreino
from Entidade.Instrutor import Instrutor


class Programa:
    @staticmethod
    def main():
        dao_controller = ControladorDAO(
            [Aluno, Exercicio, FichaTreino, Instrutor]
        )
        for entidade in dao_controller.DAOS:
            try:
                dao_controller.recuperar(entidade, entidade.getNameModel())
            except PersistenceException:
                pass

        form_factories = construir_formularios(dao_controller)
        Menu(dao_controller, form_factories=form_factories).mainloop()


if __name__ == "__main__":
    Programa.main()
