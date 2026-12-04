from decimal import InvalidOperation

import FreeSimpleGUI as sg

from ._entrada import (
    COR_PRIMARIA,
    OperacaoCanceladaException,
    confirmar,
    converter_data,
    converter_decimal,
    converter_hora,
    converter_inteiro,
    converter_texto,
    escolher_na_lista,
    exibir_tabela,
    formatar_valor,
    formulario,
    menu_botoes,
    solicitar_texto,
)

# campo do formulário -> (rótulo, título da janela de busca, chave da lista em `opcoes`)
_BUSCAS = {
    "paciente_cpf": ("CPF do paciente", "Buscar: CPF do paciente", "pacientes"),
    "profissional_cpf": ("CPF do profissional", "Buscar: CPF do profissional", "profissionais"),
    "clinica_codigo": ("Código da clínica", "Buscar: código da clínica", "clinicas"),
    "tipo_atendimento_codigo": (
        "Código do tipo de atendimento",
        "Buscar: código do tipo de atendimento",
        "tipos_atendimento",
    ),
}


def _campo(chave, rotulo, conversor=converter_texto, formato="um texto"):
    return (chave, rotulo, conversor, formato, True)


def _v(item, chave, padrao=None):
    """Lê um campo de um dict ou de um objeto."""
    valor = item.get(chave, padrao) if isinstance(item, dict) else getattr(item, chave, padrao)
    return padrao if valor is None else valor


def _reais(valor) -> str:
    return f"R$ {float(valor):.2f}"


def _resumo(a) -> str:
    return (
        f"{_v(a, 'codigo', '')} | {formatar_valor(_v(a, 'data'))} | "
        f"{formatar_valor(_v(a, 'hora_inicio'))} às {formatar_valor(_v(a, 'hora_fim'))} | "
        f"{_v(a, 'paciente_nome', '')} | {_v(a, 'profissional_nome', '')} | {_v(a, 'clinica_nome', '')}"
    )


def _bloco_atendimento(a) -> str:
    valor = float(_v(a, "valor", 0))
    procedimentos = float(_v(a, "valor_procedimentos", 0))
    total = float(_v(a, "total", valor + procedimentos))
    pago = float(_v(a, "valor_pago", 0))
    restante = float(_v(a, "restante", total - pago))
    return "\n".join([
        _resumo(a),
        f"    Acompanhante: {_v(a, 'acompanhante_nome', 'Nenhum')} | Tipo: {_v(a, 'tipo_nome', '')}",
        f"    Atendimento: {_reais(valor)} | Procedimentos: {_reais(procedimentos)} | Total: {_reais(total)}",
        f"    Pago: {_reais(pago)} | Restante: {_reais(restante)}",
    ])


def _texto_inicial(chave, valor) -> str:
    if chave == "valor" and valor is not None:
        return f"{float(valor):.2f}"
    return formatar_valor(valor)


class VisaoAtendimentos:
    # ------------------------------------------------------------------ menu
    def menu_atendimentos(self) -> int:
        """1 Incluir, 2 Alterar, 3 Listar, 4 Excluir; 0 = Retornar (ou fechar a janela)."""
        return menu_botoes(
            "Atendimentos", ["Incluir", "Alterar", "Listar", "Excluir"], voltar="Retornar"
        )

    # ------------------------------------------------- incluir / alterar
    def solicitar_agendamento(self, opcoes: dict | None = None) -> dict:
        """Tela "Incluir atendimento".

        opcoes (usada pelos botões Buscar): dicionário com listas de (código, descrição):
        {"pacientes": [...], "profissionais": [...], "clinicas": [...], "tipos_atendimento": [...]}
        Devolve: codigo, paciente_cpf, profissional_cpf, clinica_codigo,
        tipo_atendimento_codigo, data, hora_inicio, hora_fim, valor (float)."""
        return self._formulario_atendimento("Incluir atendimento", opcoes, None, com_codigo=True)

    def solicitar_dados_alteracao(self, codigo: str, opcoes: dict | None = None,
                                  valores_iniciais: dict | None = None) -> dict:
        """Tela "Alterar atendimento <codigo>", com os dados atuais preenchidos.
        Devolve as mesmas chaves da inclusão, menos `codigo` (o código não muda)."""
        return self._formulario_atendimento(
            f"Alterar atendimento {codigo}", opcoes, valores_iniciais, com_codigo=False
        )

    def _formulario_atendimento(self, titulo, opcoes, iniciais, com_codigo) -> dict:
        iniciais = iniciais or {}

        def linha(rotulo, chave, buscar=False):
            r = [sg.Text(rotulo, size=(32, 1)),
                 sg.Input(_texto_inicial(chave, iniciais.get(chave)), key=chave, size=(24, 1))]
            if buscar:
                r.append(sg.Button("Buscar", key=("buscar", chave), size=(8, 1)))
            return r

        layout = [[sg.Text(titulo, font=("Helvetica", 12, "bold"), pad=(5, (0, 8)))]]
        if com_codigo:
            layout.append(linha("Código do atendimento", "codigo"))
        for chave, (rotulo, _, _) in _BUSCAS.items():
            layout.append(linha(rotulo, chave, buscar=True))
        layout += [
            linha("Data (dd/mm/aaaa)", "data"),
            linha("Horário de início (hh:mm)", "hora_inicio"),
            linha("Horário de fim (hh:mm)", "hora_fim"),
            linha("Valor do atendimento (R$)", "valor"),
            [sg.Button("Confirmar", button_color=COR_PRIMARIA), sg.Button("Cancelar")],
        ]

        janela = sg.Window(titulo, layout, modal=True, finalize=True)
        try:
            while True:
                evento, valores = janela.read()
                if evento in (None, "Cancelar"):
                    raise OperacaoCanceladaException()
                if isinstance(evento, tuple) and evento[0] == "buscar":
                    chave = evento[1]
                    codigo = self._buscar(chave, opcoes)
                    if codigo is not None:
                        janela[chave].update(codigo)
                    continue
                dados, erros = self._validar(valores, com_codigo)
                if not erros:
                    return dados
                sg.popup("\n".join(erros), title="Aviso")  # a janela continua com o que foi digitado
        finally:
            janela.close()

    @staticmethod
    def _validar(valores: dict, com_codigo: bool) -> tuple[dict, list[str]]:
        dados, erros = {}, []

        def pega(chave, rotulo, conversor=converter_texto, formato="um texto"):
            texto = (valores.get(chave) or "").strip()
            if not texto:
                erros.append(f"{rotulo}: não pode ficar vazio.")
                return
            try:
                dados[chave] = conversor(texto)
            except (ValueError, InvalidOperation):
                erros.append(f"{rotulo}: informe {formato}.")

        if com_codigo:
            pega("codigo", "Código do atendimento")
        for chave, (rotulo, _, _) in _BUSCAS.items():
            pega(chave, rotulo)
        pega("data", "Data", converter_data, "uma data no formato DD/MM/AAAA")
        pega("hora_inicio", "Horário de início", converter_hora, "um horário no formato HH:MM")
        pega("hora_fim", "Horário de fim", converter_hora, "um horário no formato HH:MM")
        pega("valor", "Valor do atendimento", converter_decimal, "um valor numérico")
        if "hora_inicio" in dados and "hora_fim" in dados and dados["hora_inicio"] >= dados["hora_fim"]:
            erros.append("O horário de início deve ser anterior ao horário de fim.")
        if "valor" in dados:
            dados["valor"] = float(dados["valor"])
        return dados, erros

    @staticmethod
    def _buscar(chave: str, opcoes: dict | None) -> str | None:
        _, titulo, grupo = _BUSCAS[chave]
        itens = (opcoes or {}).get(grupo) or []
        if not itens:
            sg.popup("Nenhum cadastro encontrado.", title="Aviso")
            return None
        indice = escolher_na_lista(titulo, [f"{codigo} - {descricao}" for codigo, descricao in itens])
        return None if indice is None else itens[indice][0]

    # ---------------------------------------------- selecionar / excluir
    def selecionar_atendimento(self, atendimentos: list):
        """Tela "Selecione o atendimento" (Alterar, Excluir, Procedimentos e Pagamentos).
        Cada item (dict ou objeto) precisa de: codigo, data, hora_inicio, hora_fim,
        paciente_nome, profissional_nome, clinica_nome. Devolve o item escolhido."""
        if not atendimentos:
            sg.popup("Nenhum atendimento encontrado.", title="Aviso")
            raise OperacaoCanceladaException()
        indice = escolher_na_lista("Selecione o atendimento", [_resumo(a) for a in atendimentos])
        if indice is None:
            raise OperacaoCanceladaException()
        return atendimentos[indice]

    def confirmar_exclusao(self, codigo: str) -> bool:
        return confirmar(
            "Confirmação",
            f"Excluir o atendimento {codigo}?\nOs procedimentos e pagamentos dele também serão excluídos.",
        )

    # ------------------------------------------------------ acompanhante
    def confirmar_acompanhante(self, nome_paciente: str) -> bool:
        """Só deve ser chamada quando o paciente é menor de idade."""
        return confirmar(
            "Confirmação",
            f"O paciente {nome_paciente} é menor de idade e só pode ser atendido com um "
            "acompanhante maior de idade.\nSem acompanhante, o atendimento não será registrado.\n\n"
            "Deseja informar o acompanhante agora?",
        )

    def solicitar_dados_acompanhante(self) -> dict | None:
        """Devolve nome, celular, cpf e data_nascimento; ou None se cancelar/fechar
        (conta como "sem acompanhante")."""
        campos = [
            _campo("nome", "Nome do acompanhante"),
            _campo("celular", "Celular"),
            _campo("cpf", "CPF"),
            _campo("data_nascimento", "Data de nascimento (dd/mm/aaaa)",
                   converter_data, "uma data no formato DD/MM/AAAA"),
        ]
        try:
            return formulario("Dados do acompanhante", campos, botao_ok="Confirmar")
        except OperacaoCanceladaException:
            return None

    # ------------------------------------------------------------ listar
    def exibir_atendimentos(self, itens: list) -> None:
        """Lista todos numa janela só. Além dos campos de selecionar_atendimento, cada item
        pode ter: acompanhante_nome, tipo_nome, valor, valor_procedimentos, valor_pago
        (total e restante são calculados se não vierem)."""
        if not itens:
            sg.popup("Nenhum atendimento encontrado.", title="Aviso")
            return
        texto = "\n\n".join(_bloco_atendimento(a) for a in itens)
        layout = [
            [sg.Text("Atendimentos", font=("Helvetica", 12, "bold"), pad=(5, (0, 8)))],
            [sg.Multiline(texto, size=(84, 14), disabled=True, font=("Courier", 10))],
            [sg.Button("Fechar")],
        ]
        janela = sg.Window("Atendimentos", layout, modal=True)
        janela.read()
        janela.close()

    # ------------------- mantidos (usados depois de selecionar o atendimento)
    def solicitar_atendimento_por_paciente(self) -> str:
        return solicitar_texto("CPF do paciente do atendimento: ")

    def solicitar_procedimento(self, id_procedimento: int | None = None) -> dict:
        campos = [
            _campo("tipo_atendimento", "Tipo de atendimento"),
            _campo("profissional_responsavel_cpf", "CPF do profissional responsável"),
            _campo("descricao", "Descrição do procedimento"),
            _campo("custo", "Custo", converter_decimal, "um valor numérico"),
        ]
        if id_procedimento is None:
            campos.insert(0, _campo("id", "ID do procedimento", converter_inteiro, "um número inteiro"))
        dados = formulario("Procedimento", campos)
        return {
            "id": id_procedimento if id_procedimento is not None else dados["id"],
            "tipo_atendimento": dados["tipo_atendimento"],
            "profissional_responsavel_cpf": dados["profissional_responsavel_cpf"],
            "descricao": dados["descricao"],
            "custo": float(dados["custo"]),
        }

    def exibir_opcoes(self, titulo: str, itens: list) -> None:
        exibir_tabela(itens, titulo)

    def exibir_procedimentos(self, itens: list) -> None:
        exibir_tabela(itens, "Procedimentos")