from Visao.Formularios import CampoFormulario, criar_formulario
from Entidade.Instrutor import Instrutor


def construir_formulario(dao_controller):
    return criar_formulario(
        dao_controller,
        "Cadastro de instrutor",
        "Informe os dados profissionais do instrutor.",
        Instrutor,
        (
            CampoFormulario("nome", "Nome", filtro="letras"),
            CampoFormulario("cref", "CREF"),
        ),
        (
            ("ID", lambda instrutor: instrutor.id),
            ("Nome", lambda instrutor: instrutor.nome),
            ("CREF", lambda instrutor: instrutor.cref),
        ),
        lambda novo_id, valores: Instrutor(
            novo_id, valores["nome"], valores["cref"]
        ),
    )
