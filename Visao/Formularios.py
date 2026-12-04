from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from tkinter import ttk

from DAO.Excecao import PersistenceException


@dataclass
class CampoFormulario:
    chave: str
    rotulo: str
    conversor: Callable[[str], object] = str
    opcoes: Callable[[], Sequence[object]] | None = None
    exibir_opcao: Callable[[object], str] = str
    mensagem_sem_opcoes: str | None = None
    filtro: str | None = None
    obter_valor: Callable[[object], object] | None = None


ColunaTabela = tuple[str, Callable[[object], object]]
CriadorEntidade = Callable[[int, Mapping[str, object]], object]
SalvarEntidade = Callable[[object, Mapping[str, object]], None]
AtualizarEntidade = Callable[[object, Mapping[str, object]], None]
ApagarEntidade = Callable[[int], object]
CarregarEntidades = Callable[[], Sequence[object]]
BuscarEntidade = Callable[[int], object]


def listar_registros(dao_controller, tipo_entidade: type) -> list[object]:
    try:
        return list(dao_controller.carregar(tipo_entidade))
    except PersistenceException:
        return []


def _chave_ordenacao(valor: object) -> tuple[int, object]:
    if isinstance(valor, (int, float)) and not isinstance(valor, bool):
        return (0, valor)
    return (1, str(valor).lower())


class FormularioCadastro(ttk.Frame):
    def __init__(
        self,
        parent,
        titulo: str,
        descricao: str,
        dao_controller,
        tipo_entidade: type,
        campos: Sequence[CampoFormulario],
        colunas: Sequence[ColunaTabela],
        criar_entidade: CriadorEntidade,
        salvar_entidade: SalvarEntidade | None = None,
        atualizar_entidade: AtualizarEntidade | None = None,
        apagar_entidade: ApagarEntidade | None = None,
        carregar_entidades: CarregarEntidades | None = None,
        buscar_entidade: BuscarEntidade | None = None,
    ):
        super().__init__(parent, style="App.TFrame")
        self.dao_controller = dao_controller
        self.tipo_entidade = tipo_entidade
        self.campos = campos
        self.colunas = colunas
        self.criar_entidade = criar_entidade
        self.salvar_entidade = salvar_entidade or self._salvar_no_controlador
        self.atualizar_entidade = atualizar_entidade or self._atualizar_no_controlador
        self.apagar_entidade = apagar_entidade or self._apagar_no_controlador
        self.carregar_entidades = carregar_entidades
        self.buscar_entidade = buscar_entidade
        self.entradas: dict[str, ttk.Widget] = {}
        self.opcoes_por_campo: dict[str, dict[str, object]] = {}
        self._registros_por_item: dict[str, object] = {}
        self._registros_visiveis: list[object] = []
        self._id_selecionado: int | None = None
        self._ordenacao_coluna: int | None = None
        self._ordenacao_reversa: bool = False

        self.columnconfigure(0, weight=1)

        ttk.Label(self, text=titulo, style="PageTitle.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Label(
            self,
            text=descricao,
            style="Body.TLabel",
            wraplength=800,
            justify="left",
        ).grid(row=1, column=0, sticky="w", pady=(8, 20))

        self._criar_campos()
        self.status = ttk.Label(self, text="", style="Body.TLabel")
        self.status.grid(row=3, column=0, sticky="w", pady=(8, 12))

        ttk.Separator(self).grid(row=4, column=0, sticky="ew", pady=(0, 14))
        self._criar_barra_tabela()
        self._criar_tabela()
        self.refresh()

    def _criar_campos(self) -> None:
        formulario = ttk.Frame(self, style="App.TFrame")
        formulario.grid(row=2, column=0, sticky="ew")
        formulario.columnconfigure(1, weight=1)
        formulario.columnconfigure(3, weight=1)

        for index, campo in enumerate(self.campos):
            coluna = (index % 2) * 2
            linha = (index // 2) * 2
            ttk.Label(formulario, text=campo.rotulo).grid(
                row=linha, column=coluna, sticky="w", padx=(0, 12), pady=(0, 5)
            )

            if campo.opcoes is None:
                entrada = ttk.Entry(formulario)
                if campo.filtro is not None:
                    entrada.configure(
                        validate="key",
                        validatecommand=(
                            formulario.register(
                                lambda texto, filtro=campo.filtro: self._validar_texto(
                                    texto, filtro
                                )
                            ),
                            "%P",
                        ),
                    )
            else:
                entrada = ttk.Combobox(formulario, state="readonly")
                self.opcoes_por_campo[campo.chave] = {}

            entrada.grid(
                row=linha + 1,
                column=coluna,
                columnspan=2,
                sticky="ew",
                padx=(0, 18),
                pady=(0, 12),
            )
            self.entradas[campo.chave] = entrada

        botoes = ttk.Frame(formulario, style="App.TFrame")
        botoes.grid(
            row=((len(self.campos) + 1) // 2) * 2,
            column=0,
            columnspan=4,
            sticky="w",
            pady=(2, 0),
        )
        ttk.Button(
            botoes,
            text="Cadastrar",
            command=self._cadastrar,
        ).pack(side="left")
        ttk.Button(
            botoes,
            text="Editar",
            command=self._editar,
        ).pack(side="left", padx=(8, 0))
        ttk.Button(
            botoes,
            text="Apagar",
            command=self._apagar,
        ).pack(side="left", padx=(8, 0))
        ttk.Button(
            botoes,
            text="Limpar",
            command=self._limpar,
        ).pack(side="left", padx=(8, 0))

    def _criar_barra_tabela(self) -> None:
        barra_topo = ttk.Frame(self, style="App.TFrame")
        barra_topo.grid(row=5, column=0, sticky="ew")
        barra_topo.columnconfigure(0, weight=1)

        ttk.Label(barra_topo, text="Registros cadastrados", style="CardTitle.TLabel").grid(
            row=0, column=0, sticky="w"
        )

        busca_frame = ttk.Frame(barra_topo, style="App.TFrame")
        busca_frame.grid(row=0, column=1, sticky="e")
        ttk.Label(busca_frame, text="Buscar por ID:", style="Body.TLabel").pack(
            side="left", padx=(0, 6)
        )
        self.entrada_busca = ttk.Entry(busca_frame, width=10)
        self.entrada_busca.pack(side="left", padx=(0, 6))
        ttk.Button(
            busca_frame,
            text="Buscar",
            command=self._buscar,
        ).pack(side="left", padx=(0, 6))
        ttk.Button(
            busca_frame,
            text="Mostrar todos",
            command=self._mostrar_todos,
        ).pack(side="left")

    def _criar_tabela(self) -> None:
        tabela_frame = ttk.Frame(self, style="App.TFrame")
        tabela_frame.grid(row=6, column=0, sticky="nsew", pady=(10, 0))
        self.rowconfigure(6, weight=1)
        tabela_frame.columnconfigure(0, weight=1)
        tabela_frame.rowconfigure(0, weight=1)

        self.tabela = ttk.Treeview(
            tabela_frame,
            columns=tuple(f"coluna_{i}" for i in range(len(self.colunas))),
            show="headings",
            height=8,
        )
        for index, (rotulo, _) in enumerate(self.colunas):
            coluna = f"coluna_{index}"
            self.tabela.heading(
                coluna,
                text=rotulo,
                command=lambda idx=index: self._ordenar_por_coluna(idx),
            )
            self.tabela.column(coluna, width=140, anchor="w")

        self.tabela.bind("<<TreeviewSelect>>", self._selecionar_registro)

        barra = ttk.Scrollbar(
            tabela_frame,
            orient="vertical",
            command=self.tabela.yview,
        )
        self.tabela.configure(yscrollcommand=barra.set)
        self.tabela.grid(row=0, column=0, sticky="nsew")
        barra.grid(row=0, column=1, sticky="ns")

    def _nome_arquivo_entidade(self) -> str:
        if hasattr(self.tipo_entidade, "getNameModel"):
            return self.tipo_entidade.getNameModel()
        return self.tipo_entidade.__name__

    def _renderizar_tabela(self, registros: Sequence[object]) -> None:
        itens = list(registros)
        if self._ordenacao_coluna is not None and 0 <= self._ordenacao_coluna < len(self.colunas):
            _, obter = self.colunas[self._ordenacao_coluna]
            itens.sort(
                key=lambda registro: _chave_ordenacao(obter(registro)),
                reverse=self._ordenacao_reversa,
            )

        self._registros_visiveis = itens
        self._registros_por_item.clear()
        for item in self.tabela.get_children():
            self.tabela.delete(item)

        for registro in itens:
            valores = tuple(str(obter(registro)) for _, obter in self.colunas)
            item_id = self.tabela.insert("", "end", values=valores)
            self._registros_por_item[item_id] = registro

    def _ordenar_por_coluna(self, indice_coluna: int) -> None:
        if self._ordenacao_coluna == indice_coluna:
            self._ordenacao_reversa = not self._ordenacao_reversa
        else:
            self._ordenacao_coluna = indice_coluna
            self._ordenacao_reversa = False
        self._renderizar_tabela(self._registros_visiveis)

    def _selecionar_registro(self, _event=None) -> None:
        selecionados = self.tabela.selection()
        if not selecionados:
            return
        registro = self._registros_por_item.get(selecionados[0])
        if registro is None:
            return
        self._preencher_formulario(registro)

    def _preencher_formulario(self, registro: object) -> None:
        self._id_selecionado = getattr(registro, "id", None)
        for campo in self.campos:
            entrada = self.entradas[campo.chave]
            valor = (
                campo.obter_valor(registro)
                if campo.obter_valor is not None
                else getattr(registro, campo.chave, None)
            )
            if isinstance(entrada, ttk.Combobox):
                if valor is None:
                    entrada.set("")
                else:
                    texto_opcao = campo.exibir_opcao(valor)
                    if texto_opcao in self.opcoes_por_campo.get(campo.chave, {}):
                        entrada.set(texto_opcao)
                    else:
                        entrada.set("")
            else:
                entrada.delete(0, "end")
                if valor is not None:
                    entrada.insert(0, str(valor))

    def refresh(self) -> None:
        registros = self._carregar_registros()
        sem_opcoes = False
        self._renderizar_tabela(registros)

        for campo in self.campos:
            if campo.opcoes is None:
                continue
            valores = campo.opcoes()
            exibicoes = [campo.exibir_opcao(valor) for valor in valores]
            self.opcoes_por_campo[campo.chave] = dict(zip(exibicoes, valores))
            entrada = self.entradas[campo.chave]
            entrada.configure(values=exibicoes)
            if entrada.get() not in exibicoes:
                entrada.set("")

            if not valores and campo.mensagem_sem_opcoes:
                self._mostrar_status(campo.mensagem_sem_opcoes, erro=True)
                sem_opcoes = True

        if not registros and not sem_opcoes:
            self._mostrar_status("Nenhum registro cadastrado.")
        elif not sem_opcoes:
            self._mostrar_status("")

    def _carregar_registros(self) -> list[object]:
        if self.carregar_entidades is not None:
            return list(self.carregar_entidades())
        return listar_registros(self.dao_controller, self.tipo_entidade)

    def _salvar_no_controlador(self, entidade: object, valores: Mapping[str, object]) -> None:
        self.dao_controller.salvar(entidade)
        self.dao_controller.persistir(self.tipo_entidade, self._nome_arquivo_entidade())

    def _atualizar_no_controlador(self, entidade: object, valores: Mapping[str, object]) -> None:
        self.dao_controller.atualizar(entidade)
        self.dao_controller.persistir(self.tipo_entidade, self._nome_arquivo_entidade())

    def _apagar_no_controlador(self, id_entidade: int) -> object:
        removido = self.dao_controller.apagar(self.tipo_entidade, id_entidade)
        self.dao_controller.persistir(self.tipo_entidade, self._nome_arquivo_entidade())
        return removido

    def _buscar_no_controlador(self, id_entidade: int) -> object:
        if self.buscar_entidade is not None:
            return self.buscar_entidade(id_entidade)
        return self.dao_controller.buscar(self.tipo_entidade, id_entidade)

    def _cadastrar(self) -> None:
        try:
            valores = self._ler_valores()
            registros = self._carregar_registros()
            proximo_id = (
                max(
                    (
                        registro.id
                        for registro in registros
                        if isinstance(registro.id, int)
                    ),
                    default=0,
                )
                + 1
            )
            entidade = self.criar_entidade(proximo_id, valores)
            self.salvar_entidade(entidade, valores)
        except (ValueError, PersistenceException, OSError) as erro:
            mensagem = getattr(erro, "erros", None) or str(erro)
            self._mostrar_status(
                mensagem or "Não foi possível cadastrar o registro.",
                erro=True,
            )
            return

        self._limpar()
        self.refresh()
        self._mostrar_status("Cadastro realizado com sucesso.")

    def _editar(self) -> None:
        if self._id_selecionado is None:
            self._mostrar_status("Selecione um registro na tabela para editar.", erro=True)
            return
        try:
            valores = self._ler_valores()
            entidade = self.criar_entidade(self._id_selecionado, valores)
            self.atualizar_entidade(entidade, valores)
        except (ValueError, PersistenceException, OSError) as erro:
            mensagem = getattr(erro, "erros", None) or str(erro)
            self._mostrar_status(
                mensagem or "Não foi possível editar o registro.",
                erro=True,
            )
            return

        self._limpar()
        self.refresh()
        self._mostrar_status("Registro atualizado com sucesso.")

    def _apagar(self) -> None:
        id_alvo = self._id_selecionado
        if id_alvo is None:
            texto_busca = self.entrada_busca.get().strip()
            if not texto_busca:
                self._mostrar_status(
                    "Selecione um registro na tabela ou informe um ID para apagar.",
                    erro=True,
                )
                return
            try:
                id_alvo = int(texto_busca)
            except ValueError:
                self._mostrar_status("Informe um ID numérico válido para apagar.", erro=True)
                return

        try:
            self.apagar_entidade(id_alvo)
        except (ValueError, PersistenceException, OSError) as erro:
            mensagem = getattr(erro, "erros", None) or str(erro)
            self._mostrar_status(
                mensagem or "Não foi possível apagar o registro.",
                erro=True,
            )
            return

        self.entrada_busca.delete(0, "end")
        self._limpar()
        self.refresh()
        self._mostrar_status("Registro apagado com sucesso.")

    def _buscar(self) -> None:
        texto = self.entrada_busca.get().strip()
        if not texto:
            self._mostrar_status("Informe um ID para buscar.", erro=True)
            return
        try:
            id_busca = int(texto)
            registro = self._buscar_no_controlador(id_busca)
        except ValueError:
            self._mostrar_status("Informe um ID numérico válido para buscar.", erro=True)
            return
        except PersistenceException as erro:
            self._mostrar_status(str(erro), erro=True)
            return

        self._renderizar_tabela([registro])
        self._preencher_formulario(registro)
        self._mostrar_status("Registro encontrado.")

    def _mostrar_todos(self) -> None:
        self.entrada_busca.delete(0, "end")
        self._limpar()
        self.refresh()

    def _ler_valores(self) -> dict[str, object]:
        valores: dict[str, object] = {}
        for campo in self.campos:
            entrada = self.entradas[campo.chave]
            texto = entrada.get().strip()
            if not texto:
                raise ValueError(f"Preencha o campo {campo.rotulo}.")

            if campo.opcoes is None:
                try:
                    valores[campo.chave] = campo.conversor(texto)
                except ValueError as erro:
                    raise ValueError(f"Valor inválido para {campo.rotulo}.") from erro
                continue

            opcao = self.opcoes_por_campo[campo.chave].get(texto)
            if opcao is None:
                raise ValueError(f"Selecione uma opção válida para {campo.rotulo}.")
            valores[campo.chave] = opcao

        return valores

    def _limpar(self) -> None:
        self._id_selecionado = None
        for entrada in self.entradas.values():
            if isinstance(entrada, ttk.Combobox):
                entrada.set("")
            else:
                entrada.delete(0, "end")
        if hasattr(self, "tabela"):
            self.tabela.selection_remove(self.tabela.selection())

    @staticmethod
    def _validar_texto(texto: str, filtro: str) -> bool:
        if texto == "":
            return True
        if filtro == "numeros":
            return texto.isdigit()
        if filtro == "letras":
            return all(caractere.isalpha() or caractere.isspace() for caractere in texto)
        return True

    def _mostrar_status(self, texto: str, erro: bool = False) -> None:
        self.status.configure(
            text=texto,
            foreground="#b42318" if erro else "#52627a",
        )


def texto_positivo(texto: str) -> int:
    valor = int(texto)
    if valor <= 0:
        raise ValueError("O valor precisa ser maior que zero.")
    return valor


def construir_formularios(dao_controller) -> dict[str, Callable]:
    from Entidade.Aluno import Aluno
    from Entidade.Exercicio import Exercicio
    from Entidade.FichaTreino import FichaTreino
    from Entidade.Instrutor import Instrutor
    from Entidade.ItemFicha import ItemFicha

    def criar_formulario(
        titulo: str,
        descricao: str,
        tipo_entidade: type,
        campos: Sequence[CampoFormulario],
        colunas: Sequence[ColunaTabela],
        criar_entidade: CriadorEntidade,
        salvar_entidade: SalvarEntidade | None = None,
        atualizar_entidade: AtualizarEntidade | None = None,
        apagar_entidade: ApagarEntidade | None = None,
        carregar_entidades: CarregarEntidades | None = None,
        buscar_entidade: BuscarEntidade | None = None,
    ) -> Callable:
        return lambda parent: FormularioCadastro(
            parent,
            titulo,
            descricao,
            dao_controller,
            tipo_entidade,
            campos,
            colunas,
            criar_entidade,
            salvar_entidade,
            atualizar_entidade,
            apagar_entidade,
            carregar_entidades,
            buscar_entidade,
        )

    def atualizar_ficha(ficha: FichaTreino, valores: Mapping[str, object]) -> None:
        try:
            ficha_antiga = dao_controller.buscar(FichaTreino, ficha.id)
        except PersistenceException as erro:
            raise PersistenceException("atualizar", erro.problema, erro.valor) from erro
        ficha.itens = list(ficha_antiga.itens)
        dao_controller.atualizar(ficha)
        dao_controller.persistir(FichaTreino, ficha.getNameModel())

    def carregar_itens_ficha() -> list[ItemFicha]:
        itens: list[ItemFicha] = []
        for ficha in listar_registros(dao_controller, FichaTreino):
            for item in ficha.itens:
                itens.append(item)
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
                raise PersistenceException("salvar", "entidade já existe no conjunto", item.id)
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

    return {
        "Aluno": criar_formulario(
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
        ),
        "Instrutor": criar_formulario(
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
        ),
        "Exercício": criar_formulario(
            "Cadastro de exercício",
            "Cadastre um exercício e seu grupo muscular.",
            Exercicio,
            (
                CampoFormulario("nome", "Nome", filtro="letras"),
                CampoFormulario(
                    "grupo_muscular", "Grupo muscular", filtro="letras"
                ),
            ),
            (
                ("ID", lambda exercicio: exercicio.id),
                ("Nome", lambda exercicio: exercicio.nome),
                ("Grupo muscular", lambda exercicio: exercicio.grupo_muscular),
            ),
            lambda novo_id, valores: Exercicio(
                novo_id, valores["nome"], valores["grupo_muscular"]
            ),
        ),
        "Ficha": criar_formulario(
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
        ),
        "Item Ficha": criar_formulario(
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
        ),
    }
