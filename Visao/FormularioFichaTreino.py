from collections.abc import Mapping

from DAO.Excecao import PersistenceException
from Entidade.Aluno import Aluno
from Entidade.FichaTreino import FichaTreino
from Entidade.Instrutor import Instrutor
from Visao.Formularios import CampoFormulario, criar_formulario, listar_registros


def construir_formulario(dao_controller):
    def atualizar_ficha(ficha: FichaTreino, valores: Mapping[str, object]) -> None:
        try:
            ficha_antiga = dao_controller.buscar(FichaTreino, ficha.id)
        except PersistenceException as erro:
            raise PersistenceException("atualizar", erro.problema, erro.valor) from erro
        ficha.itens = list(ficha_antiga.itens)
        dao_controller.atualizar(ficha)
        dao_controller.persistir(FichaTreino, ficha.getNameModel())

    return criar_formulario(
        dao_controller,
        "Cadastro de ficha de treino",
        "Selecione o aluno e o instrutor responsáveis pela ficha.",
        FichaTreino,
        (
            CampoFormulario(
                "aluno",
                "Aluno",
                opcoes=lambda: listar_registros(dao_controller, Aluno),
                exibir_opcao=lambda aluno: f"{aluno.id} | {aluno.nome}",
                mensagem_sem_opcoes="Cadastre um aluno antes de criar uma ficha.",
            ),
            CampoFormulario(
                "instrutor",
                "Instrutor",
                opcoes=lambda: listar_registros(dao_controller, Instrutor),
                exibir_opcao=lambda instrutor: f"{instrutor.id} | {instrutor.nome}",
                mensagem_sem_opcoes="Cadastre um instrutor antes de criar uma ficha.",
            ),
        ),
        (
            ("ID", lambda ficha: ficha.id),
            ("Aluno", lambda ficha: getattr(ficha.aluno, "nome", "")),
            ("Instrutor", lambda ficha: getattr(ficha.instrutor, "nome", "")),
        ),
        lambda novo_id, valores: FichaTreino(
            novo_id,
            aluno=valores["aluno"],
            instrutor=valores["instrutor"],
        ),
        atualizar_entidade=atualizar_ficha,
    )
