"""Telas de atendimentos (e a tela "Selecione o atendimento", usada também por
procedimentos e pagamentos)."""
from ._entrada import (
    OperacaoCanceladaException,
    aviso,
    campo,
    confirmar,
    converter_data,
    converter_hora,
    converter_valor_positivo,
    exibir_blocos,
    formatar_valor,
    formulario,
    menu_botoes,
    reais,
    selecionar,
)

_DATA = "uma data no formato DD/MM/AAAA"
_HORA = "um horário no formato HH:MM"

# campo -> (rótulo, título da janela Buscar, grupo em `opcoes`)
_BUSCAS = {
    "paciente_cpf": ("CPF do paciente", "Buscar: CPF do paciente", "pacientes"),
    "profissional_cpf": ("CPF do profissional", "Buscar: CPF do profissional", "profissionais"),
    "clinica_codigo": ("Código da clínica", "Buscar: código da clínica", "clinicas"),
    "tipo_atendimento_codigo": ("Código do tipo de atendimento",
                                "Buscar: código do tipo de atendimento", "tipos_atendimento"),
}
_CAMPOS = (
    [campo(chave, rotulo) for chave, (rotulo, _, _) in _BUSCAS.items()]
    + [
        campo("data", "Data (dd/mm/aaaa)", converter_data, _DATA),
        campo("hora_inicio", "Horário de início (hh:mm)", converter_hora, _HORA),
        campo("hora_fim", "Horário de fim (hh:mm)", converter_hora, _HORA),
        campo("valor", "Valor do atendimento (R$)", converter_valor_positivo,
              "um valor numérico maior que zero"),
    ]
)
_OPCOES_MENU = ["incluir", "alterar", "listar", "excluir"]


def _validar_horarios(dados: dict) -> list[str]:
    if dados["hora_inicio"] >= dados["hora_fim"]:
        return ["O horário de início deve ser anterior ao horário de fim."]
    return []


def _nome(pessoa_ou_clinica) -> str:
    return pessoa_ou_clinica.nome if pessoa_ou_clinica is not None else "-"


def resumo_atendimento(a) -> str:
    """Duas linhas: código | data | horário, e paciente | profissional | clínica."""
    return (
        f"{a.id} | {formatar_valor(a.data)} | {formatar_valor(a.hora_inicio)} às "
        f"{formatar_valor(a.hora_fim)}\n{_nome(a.paciente)} | {_nome(a.profissional)} | "
        f"{_nome(a.clinica)}"
    )


def _bloco(a) -> str:
    procedimentos = sum(p.custo for p in a.procedimentos)
    acompanhante = a.responsavel_legal.nome if a.responsavel_legal is not None else "Nenhum"
    return "\n".join([
        f"{a.id} | {formatar_valor(a.data)} | {formatar_valor(a.hora_inicio)} às "
        f"{formatar_valor(a.hora_fim)}",
        f"{_nome(a.paciente)} | {_nome(a.profissional)} | {_nome(a.clinica)}",
        f"Acompanhante: {acompanhante} | Tipo: {a.tipo_atendimento.nome}",
        f"Atendimento: {reais(a.valor_inicial)} | Procedimentos: {reais(procedimentos)} | "
        f"Total: {reais(a.valor)}",
        f"Pago: {reais(a.total_pago())} | Restante: {reais(a.saldo_restante())}",
    ])


def _buscas(opcoes: dict | None) -> dict:
    opcoes = opcoes or {}
    return {chave: (titulo, opcoes.get(grupo, []))
            for chave, (_, titulo, grupo) in _BUSCAS.items()}


class VisaoAtendimentos:
    # ------------------------------------------------------------------ menu
    def menu_atendimentos(self) -> str | None:
        """Devolve "incluir", "alterar", "listar", "excluir", ou None para Retornar."""
        escolha = menu_botoes("Atendimentos", ["Incluir", "Alterar", "Listar", "Excluir"])
        return None if escolha == 0 else _OPCOES_MENU[escolha - 1]

    # ------------------------------------------------- incluir / alterar
    def solicitar_agendamento(self, opcoes: dict | None = None) -> dict:
        """Tela "Incluir atendimento".
        opcoes (para os botões Buscar): {"pacientes": [(cpf, nome)], "profissionais": [...],
        "clinicas": [(codigo, nome)], "tipos_atendimento": [...]}.
        Devolve: codigo, paciente_cpf, profissional_cpf, clinica_codigo,
        tipo_atendimento_codigo, data, hora_inicio, hora_fim, valor (float)."""
        campos = [campo("codigo", "Código do atendimento")] + _CAMPOS
        return formulario("Incluir atendimento", campos, buscas=_buscas(opcoes),
                          validar=_validar_horarios)

    def solicitar_dados_alteracao(self, codigo: str, opcoes: dict | None = None,
                                  valores_iniciais: dict | None = None) -> dict:
        """Tela "Alterar atendimento", com os dados atuais preenchidos.
        Devolve as mesmas chaves da inclusão, menos `codigo` (o código não muda)."""
        return formulario("Alterar atendimento", _CAMPOS, valores_iniciais,
                          buscas=_buscas(opcoes), validar=_validar_horarios,
                          titulo_janela=f"Alterar atendimento {codigo}")

    # ---------------------------------------------- selecionar / excluir
    def selecionar_atendimento(self, atendimentos: list):
        """Tela "Selecione o atendimento" (também usada por procedimentos e pagamentos)."""
        return selecionar("Selecione o atendimento", atendimentos, resumo_atendimento,
                          "Nenhum atendimento cadastrado.")

    def confirmar_exclusao(self, codigo: str) -> bool:
        return confirmar("Confirmação", "Gostaria de cancelar o atendimento?",
                         "Procedimentos e pagamentos associados a ele também serão excluídos.")

    # ------------------------------------------------------ acompanhante
    def confirmar_acompanhante(self, nome_paciente: str) -> bool:
        """Só deve ser chamada quando o paciente é menor de idade."""
        return confirmar(
            "Aviso",
            "Paciente menor de idade!",
            f"O paciente {nome_paciente} é menor de idade e só pode ser atendido com um "
            "acompanhante maior de idade.\nSem acompanhante, o atendimento não será "
            "registrado.\n\nDeseja informar o acompanhante agora?",
        )

    def solicitar_dados_acompanhante(self) -> dict | None:
        """Devolve nome, celular, cpf e data_nascimento; ou None se cancelar."""
        campos = [
            campo("nome", "Nome do acompanhante"),
            campo("celular", "Celular"),
            campo("cpf", "CPF"),
            campo("data_nascimento", "Data de Nascimento (dd/mm/aaaa)", converter_data, _DATA),
        ]
        try:
            return formulario("Dados do acompanhante", campos)
        except OperacaoCanceladaException:
            return None

    # ------------------------------------------------------------ listar
    def exibir_atendimentos(self, itens: list) -> None:
        exibir_blocos("Atendimentos", [_bloco(a) for a in itens],
                      titulo_janela="Listar atendimentos",
                      mensagem_vazio="Nenhum atendimento cadastrado.")

    def exibir_mensagem(self, texto: str) -> None:
        aviso(texto)
