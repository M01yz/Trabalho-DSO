"""Telas dos cadastros: pacientes, profissionais, responsáveis legais, clínicas e
tipos de atendimento. Todas seguem o mesmo roteiro do wireframe:
menu -> Dados do X (incluir/alterar) -> Selecione o X -> lista em quadros -> Excluir o X?"""
from ._entrada import (
    aviso,
    campo,
    confirmar,
    converter_data,
    converter_hora,
    exibir_blocos,
    formatar_valor,
    formulario,
    menu_botoes,
    selecionar,
)

_DATA = "uma data no formato DD/MM/AAAA"
_HORA = "um horário no formato HH:MM"

_NOME = campo("nome", "Nome")
_CELULAR = campo("celular", "Celular")
_CPF = campo("cpf", "CPF")
_NASCIMENTO = campo("data_nascimento", "Data de Nascimento (dd/mm/aaaa)", converter_data, _DATA)
_CODIGO = campo("id", "Código")

# Para cada cadastro: textos das telas, campos e chave (que não muda ao alterar).
_CADASTROS = {
    "paciente": {
        "plural": "Pacientes", "nome": "paciente", "artigo": "o",
        "dados": "Dados do Paciente", "chave": "cpf",
        "campos": [_NOME, _CELULAR, _CPF, _NASCIMENTO],
    },
    "profissional": {
        "plural": "Profissionais", "nome": "profissional", "artigo": "o",
        "dados": "Dados do Profissional", "chave": "cpf",
        "campos": [_NOME, _CELULAR, _CPF, _NASCIMENTO,
                   campo("especialidade", "Especialidade"),
                   campo("registro_profissional", "Registro Profissional")],
    },
    "responsavel_legal": {
        "plural": "Responsáveis legais", "nome": "responsável legal", "artigo": "o",
        "dados": "Dados do Responsável Legal", "chave": "cpf",
        "campos": [_NOME, _CELULAR, _CPF, _NASCIMENTO],
    },
    "clinica": {
        "plural": "Clínicas", "nome": "clínica", "artigo": "a",
        "dados": "Dados da Clínica", "chave": "id",
        "campos": [_CODIGO, _NOME, campo("localizacao", "Localização"),
                   campo("descricao", "Descrição"),
                   campo("hora_abertura", "Horário de Abertura (HH:MM)", converter_hora, _HORA),
                   campo("hora_fechamento", "Horário de Fechamento (HH:MM)", converter_hora, _HORA)],
    },
    "tipo_atendimento": {
        "plural": "Tipos de Atendimento", "nome": "tipo de atendimento", "artigo": "o",
        "dados": "Dados do Tipo de Atendimento", "chave": "id",
        "campos": [_CODIGO, _NOME],
    },
}

_OPCOES_MENU = ["incluir", "alterar", "listar", "excluir"]
_OPCOES_CLINICA = _OPCOES_MENU + ["vincular", "desvincular"]
_ROTULOS_MENU = {
    "incluir": "Incluir", "alterar": "Alterar", "listar": "Listar", "excluir": "Excluir",
    "vincular": "Vincular Profissional", "desvincular": "Desvincular Profissional",
}


def _validar_expediente(dados: dict) -> list[str]:
    if dados.get("hora_abertura") and dados.get("hora_fechamento") \
            and dados["hora_abertura"] >= dados["hora_fechamento"]:
        return ["O horário de abertura deve ser anterior ao de fechamento."]
    return []


# ------------------------------------------------------------ textos dos itens
def _linha(tipo: str, item) -> str:
    """Texto de cada item nas telas "Selecione o X"."""
    if tipo == "clinica":
        return f"Código: {item.id} | Nome: {item.nome}\nLocalização: {item.localizacao}"
    if tipo == "tipo_atendimento":
        return f"Código: {item.id} | Nome: {item.nome}"
    return f"CPF: {item.cpf} | Nome: {item.nome}\nCelular: {item.celular}"


def _bloco(tipo: str, item) -> str:
    """Quadro de cada item nas telas de listagem."""
    if tipo == "clinica":
        profissionais = ", ".join(f"{p.nome} ({p.cpf})" for p in item.profissionais) or "Nenhum"
        return "\n".join([
            f"Código: {item.id}",
            f"Nome: {item.nome}",
            f"Localização: {item.localizacao}",
            f"Descrição: {item.descricao}",
            f"Horário: {formatar_valor(item.hora_abertura)} às {formatar_valor(item.hora_fechamento)}",
            f"Profissionais: {profissionais}",
        ])
    if tipo == "tipo_atendimento":
        return f"Código: {item.id}\nNome: {item.nome}"
    linhas = [
        f"Nome: {item.nome}",
        f"Celular: {item.celular}",
        f"CPF: {item.cpf}",
        f"Data de Nascimento: {formatar_valor(item.data_nascimento)}",
    ]
    if tipo == "profissional":
        linhas += [f"Especialidade: {item.especialidade}",
                   f"Registro Profissional: {item.registro_profissional}"]
    return "\n".join(linhas)


class VisaoCadastros:
    # ------------------------------------------------------------------ menu
    def menu(self, tipo: str) -> str | None:
        """Menu do cadastro. Devolve "incluir", "alterar", "listar", "excluir"
        (clínicas também "vincular" e "desvincular"), ou None para Retornar."""
        opcoes = _OPCOES_CLINICA if tipo == "clinica" else _OPCOES_MENU
        escolha = menu_botoes(_CADASTROS[tipo]["plural"], [_ROTULOS_MENU[o] for o in opcoes])
        return None if escolha == 0 else opcoes[escolha - 1]

    # ------------------------------------------------- incluir / alterar
    def solicitar_dados(self, tipo: str, item=None) -> dict:
        """Tela "Dados do X". Sem `item` é a inclusão (campos vazios); com `item` é a
        alteração: os campos vêm preenchidos e a chave (CPF ou código) fica bloqueada
        e não volta no resultado."""
        config = _CADASTROS[tipo]
        iniciais, bloqueados = None, ()
        if item is not None:
            iniciais = {chave: getattr(item, chave, None) for chave, *_ in config["campos"]}
            bloqueados = (config["chave"],)
        return formulario(config["dados"], config["campos"], iniciais,
                          somente_leitura=bloqueados,
                          validar=_validar_expediente if tipo == "clinica" else None)

    # ---------------------------------------------- selecionar / excluir
    def selecionar(self, tipo: str, itens: list):
        config = _CADASTROS[tipo]
        return selecionar(f"Selecione {config['artigo']} {config['nome']}", itens,
                          lambda item: _linha(tipo, item),
                          f"Nenhum(a) {config['nome']} cadastrado(a).")

    def selecionar_profissional(self, profissionais: list, mensagem_vazio: str):
        return selecionar("Selecione o profissional", profissionais,
                          lambda p: f"Nome: {p.nome} | CPF: {p.cpf}", mensagem_vazio)

    def confirmar_exclusao(self, tipo: str, item) -> bool:
        config = _CADASTROS[tipo]
        if tipo == "clinica":
            detalhe = (f"{item.nome} ({item.id})\n"
                       "Os profissionais vinculados a essa clínica não serão excluídos.")
        elif tipo == "tipo_atendimento":
            detalhe = f"{item.nome}\nCódigo: {item.id}"
        elif tipo == "profissional":
            detalhe = f"{item.nome} | CPF: {item.cpf}\nTambém será desvinculado das clínicas."
        else:
            detalhe = f"{item.nome}\nCPF: {item.cpf}"
        return confirmar("Confirmação", f"Excluir {config['artigo']} {config['nome']}?", detalhe)

    # ------------------------------------------------------------ listar
    def exibir_lista(self, tipo: str, itens: list) -> None:
        config = _CADASTROS[tipo]
        exibir_blocos(config["plural"], [_bloco(tipo, item) for item in itens],
                      mensagem_vazio=f"Nenhum(a) {config['nome']} cadastrado(a).")

    def exibir_mensagem(self, texto: str) -> None:
        aviso(texto)
