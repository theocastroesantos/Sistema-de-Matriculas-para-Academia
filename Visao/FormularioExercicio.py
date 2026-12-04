from Visao.Formularios import CampoFormulario, criar_formulario
from Entidade.Exercicio import Exercicio


def construir_formulario(dao_controller):
    return criar_formulario(
        dao_controller,
        "Cadastro de exercício",
        "Cadastre um exercício e seu grupo muscular.",
        Exercicio,
        (
            CampoFormulario("nome", "Nome", filtro="letras"),
            CampoFormulario("grupo_muscular", "Grupo muscular", filtro="letras"),
        ),
        (
            ("ID", lambda exercicio: exercicio.id),
            ("Nome", lambda exercicio: exercicio.nome),
            ("Grupo muscular", lambda exercicio: exercicio.grupo_muscular),
        ),
        lambda novo_id, valores: Exercicio(
            novo_id, valores["nome"], valores["grupo_muscular"]
        ),
    )
