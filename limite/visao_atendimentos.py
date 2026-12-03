from ._entrada import (
    converter_data,
    converter_decimal,
    converter_hora,
    converter_inteiro,
    converter_texto,
    exibir_tabela,
    formulario,
    menu_botoes,
    solicitar_texto,
)


def _campo(chave, rotulo, conversor=converter_texto, formato="um texto", obrigatorio=True):
    return (chave, rotulo, conversor, formato, obrigatorio)


# Campos comuns ao agendamento e à alteração de um atendimento
_CAMPOS_ATENDIMENTO = [
    _campo("paciente_cpf", "CPF do paciente"),
    _campo("tipo_atendimento", "Tipo de atendimento"),
    _campo("responsavel_legal_cpf", "CPF do responsável legal (opcional)", obrigatorio=False),
    _campo("data", "Data (DD/MM/AAAA)", converter_data, "uma data no formato DD/MM/AAAA"),
    _campo("hora_inicio", "Horário de início (HH:MM)", converter_hora, "um horário no formato HH:MM"),
    _campo("hora_fim", "Horário de término (HH:MM)", converter_hora, "um horário no formato HH:MM"),
    _campo("valor", "Valor", converter_decimal, "um valor numérico"),
]


class VisaoAtendimentos:
    def menu_atendimentos(self) -> int:
        """Devolve 1 a 3, ou 0 se o usuário clicar em Voltar / fechar a janela."""
        return menu_botoes(
            "Atendimentos",
            [
                "Agendar/modificar atendimento",
                "Incluir/modificar procedimento",
                "Listar atendimentos",
            ],
        )

    def solicitar_agendamento(self) -> dict:
        campos = [_campo("nome_clinica", "Nome da clínica")] + _CAMPOS_ATENDIMENTO
        dados = formulario("Agendar atendimento", campos)
        dados["valor"] = float(dados["valor"])
        return dados

    def solicitar_dados_alteracao(self, valores_iniciais: dict | None = None) -> dict:
        """valores_iniciais (opcional): dados atuais do atendimento, para pré-preencher o formulário."""
        dados = formulario("Alterar atendimento", _CAMPOS_ATENDIMENTO, valores_iniciais)
        dados["valor"] = float(dados["valor"])
        return dados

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

    def exibir_atendimentos(self, itens: list) -> None:
        exibir_tabela(itens, "Atendimentos")

    def exibir_opcoes(self, titulo: str, itens: list) -> None:
        exibir_tabela(itens, titulo)

    def exibir_procedimentos(self, itens: list) -> None:
        exibir_tabela(itens, "Procedimentos")
