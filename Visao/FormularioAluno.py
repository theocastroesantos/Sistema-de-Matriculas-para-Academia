from Visao.Formularios import CampoFormulario, criar_formulario
from Entidade.Aluno import Aluno


def construir_formulario(dao_controller):
    return criar_formulario(
        dao_controller,
        "Cadastro de aluno",
        "Informe os dados do aluno para adicioná-lo ao sistema.",
        Aluno,
        (
            CampoFormulario("nome", "Nome", filtro="letras"),
            CampoFormulario("matricula", "Matrícula", filtro="numeros"),
        ),
        (
            ("ID", lambda aluno: aluno.id),
            ("Nome", lambda aluno: aluno.nome),
            ("Matrícula", lambda aluno: aluno.matricula),
        ),
        lambda novo_id, valores: Aluno(
            novo_id, valores["nome"], valores["matricula"]
        ),
    )
