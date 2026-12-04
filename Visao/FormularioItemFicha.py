from collections.abc import Mapping

from DAO.Excecao import PersistenceException
from Entidade.Exercicio import Exercicio
from Entidade.FichaTreino import FichaTreino
from Entidade.ItemFicha import ItemFicha
from Visao.Formularios import (
    CampoFormulario,
    criar_formulario,
    listar_registros,
    texto_positivo,
)


def construir_formulario(dao_controller):
    def carregar_itens_ficha() -> list[ItemFicha]:
        itens = [
            item
            for ficha in listar_registros(dao_controller, FichaTreino)
            for item in ficha.itens
        ]
        return sorted(itens)

    def buscar_item_ficha(id_item: int) -> ItemFicha:
        for ficha in listar_registros(dao_controller, FichaTreino):
            for item in ficha.itens:
                if type(item.id) is type(id_item) and item.id == id_item:
                    return item
        raise PersistenceException("buscar", "entidade não encontrada", id_item)

    def salvar_item_ficha(item: ItemFicha, valores: Mapping[str, object]) -> None:
        for existente in carregar_itens_ficha():
            if existente.id == item.id:
                raise PersistenceException(
                    "salvar", "entidade já existe no conjunto", item.id
                )
        ficha = valores["ficha"]
        ficha.adicionar_item(item)
        try:
            dao_controller.persistir(FichaTreino, "Ficha")
        except Exception:
            if item in ficha.itens:
                ficha.itens.remove(item)
            raise

    def atualizar_item_ficha(item: ItemFicha, valores: Mapping[str, object]) -> None:
        ficha_destino = valores["ficha"]
        ficha_origem = None
        indice_origem = -1
        for ficha in listar_registros(dao_controller, FichaTreino):
            for idx, existente in enumerate(ficha.itens):
                if existente.id == item.id:
                    ficha_origem = ficha
                    indice_origem = idx
                    break
            if ficha_origem is not None:
                break
        if ficha_origem is None:
            raise PersistenceException("atualizar", "entidade não encontrada", item.id)

        item_antigo = ficha_origem.itens[indice_origem]
        if ficha_origem is ficha_destino:
            item.id_ficha = ficha_destino.id
            ficha_origem.itens[indice_origem] = item
        else:
            ficha_origem.itens.pop(indice_origem)
            ficha_destino.adicionar_item(item)

        try:
            dao_controller.persistir(FichaTreino, "Ficha")
        except Exception:
            if ficha_origem is ficha_destino:
                ficha_origem.itens[indice_origem] = item_antigo
            else:
                if item in ficha_destino.itens:
                    ficha_destino.itens.remove(item)
                ficha_origem.itens.insert(indice_origem, item_antigo)
            raise

    def apagar_item_ficha(id_item: int) -> ItemFicha:
        for ficha in listar_registros(dao_controller, FichaTreino):
            for idx, item in enumerate(ficha.itens):
                if type(item.id) is type(id_item) and item.id == id_item:
                    removido = ficha.itens.pop(idx)
                    try:
                        dao_controller.persistir(FichaTreino, "Ficha")
                    except Exception:
                        ficha.itens.insert(idx, removido)
                        raise
                    return removido
        raise PersistenceException("apagar", "entidade não encontrada", id_item)

    return criar_formulario(
        dao_controller,
        "Cadastro de item da ficha",
        "Escolha uma ficha e um exercício, depois informe séries e repetições.",
        ItemFicha,
        (
            CampoFormulario(
                "ficha",
                "Ficha",
                opcoes=lambda: listar_registros(dao_controller, FichaTreino),
                exibir_opcao=lambda ficha: (
                    f"{ficha.id} | {getattr(ficha.aluno, 'nome', 'Aluno')}"
                ),
                mensagem_sem_opcoes="Cadastre uma ficha antes de adicionar itens.",
                obter_valor=lambda item: next(
                    (
                        ficha
                        for ficha in listar_registros(dao_controller, FichaTreino)
                        if ficha.id == item.id_ficha
                    ),
                    None,
                ),
            ),
            CampoFormulario(
                "exercicio",
                "Exercício",
                opcoes=lambda: listar_registros(dao_controller, Exercicio),
                exibir_opcao=lambda exercicio: f"{exercicio.id} | {exercicio.nome}",
                mensagem_sem_opcoes="Cadastre um exercício antes de adicionar itens.",
            ),
            CampoFormulario(
                "series",
                "Séries",
                conversor=texto_positivo,
                filtro="numeros",
            ),
            CampoFormulario(
                "repeticoes",
                "Repetições",
                conversor=texto_positivo,
                filtro="numeros",
            ),
        ),
        (
            ("ID", lambda item: item.id),
            ("Ficha", lambda item: item.id_ficha),
            ("Exercício", lambda item: getattr(item.exercicio, "nome", "")),
            ("Séries", lambda item: item.series),
            ("Repetições", lambda item: item.repeticoes),
        ),
        lambda novo_id, valores: ItemFicha(
            novo_id,
            exercicio=valores["exercicio"],
            series=valores["series"],
            repeticoes=valores["repeticoes"],
            id_ficha=valores["ficha"].id,
        ),
        salvar_item_ficha,
        atualizar_item_ficha,
        apagar_item_ficha,
        carregar_itens_ficha,
        buscar_item_ficha,
    )
