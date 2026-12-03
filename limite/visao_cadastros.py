import FreeSimpleGUI as sg

from ._entrada import (
    OperacaoCanceladaException,
    converter_data,
    converter_decimal,
    converter_hora,
    converter_inteiro,
    converter_texto,
    exibir_tabela,
    formatar_valor,
    formulario,
    menu_botoes,
    solicitar_inteiro,
    solicitar_texto,
)
from entidades.horario_funcionamento import DIAS_SEMANA


def _campo(chave, rotulo, conversor=converter_texto, formato="um texto"):
    return (chave, rotulo, conversor, formato, True)


_NOME = _campo("nome", "Nome")
_CPF = _campo("cpf", "CPF")
_CELULAR = _campo("celular", "Celular")
_DESCRICAO = _campo("descricao", "Descrição")
_NASCIMENTO = _campo("data_nascimento", "Data de nascimento (DD/MM/AAAA)",
                     converter_data, "uma data no formato DD/MM/AAAA")
_ESPECIALIDADE = _campo("especialidade", "Especialidade")
_REGISTRO = _campo("registro_profissional", "Registro profissional")
_TIPO_ATEND = _campo("tipo_atendimento", "Nome do tipo de atendimento")
_PROF_CPF = _campo("profissional_responsavel_cpf", "CPF do profissional responsável")
_CUSTO = _campo("custo", "Custo", converter_decimal, "um valor numérico")

_ROTULOS_TIPO = {
    "clinica": "Clínica",
    "tipo_atendimento": "Tipo de atendimento",
    "paciente": "Paciente",
    "profissional": "Profissional",
    "responsavel_legal": "Responsável legal",
    "procedimento": "Procedimento",
}
_TIPOS_PESSOA = ("paciente", "profissional", "responsavel_legal")

_CAMPOS_INCLUSAO = {
    "clinica": [_NOME, _DESCRICAO, _campo("cidade", "Cidade")],
    "tipo_atendimento": [_NOME, _DESCRICAO],
    "paciente": [_NASCIMENTO, _NOME, _CPF, _CELULAR],
    "profissional": [_NOME, _CPF, _CELULAR, _ESPECIALIDADE, _REGISTRO,
                     _campo("nome_clinica", "Nome da clínica de atuação")],
    "responsavel_legal": [_NOME, _CPF, _CELULAR],
    "procedimento": [_campo("id", "ID do procedimento", converter_inteiro, "um número inteiro"),
                     _TIPO_ATEND, _PROF_CPF, _DESCRICAO, _CUSTO],
}
_CAMPOS_ALTERACAO = {
    "clinica": [_NOME, _campo("cidade", "Cidade"), _DESCRICAO],
    "tipo_atendimento": [_NOME, _DESCRICAO],
    "paciente": [_NOME, _CELULAR, _NASCIMENTO],
    "profissional": [_NOME, _CELULAR, _ESPECIALIDADE, _REGISTRO],
    "responsavel_legal": [_NOME, _CELULAR],
    "procedimento": [_TIPO_ATEND, _PROF_CPF, _DESCRICAO, _CUSTO],
}


class VisaoCadastros:
    def menu_cadastros(self) -> None:
        """Na versão gráfica a escolha do tipo é feita por botões em solicitar_dados(),
        então este método não precisa mais mostrar nada."""
        return None

    def solicitar_nome_clinica(self) -> str:
        return solicitar_texto("Nome da clínica: ")

    def solicitar_cpf_pessoa(self) -> str:
        return solicitar_texto("CPF da pessoa: ")

    def solicitar_dados_pessoa(self) -> dict:
        return formulario("Dados da pessoa", [_NOME, _CELULAR])

    def solicitar_dados(self, somente_tipo: bool = False, tipo: str | None = None) -> dict:
        if tipo is not None:
            if tipo not in _ROTULOS_TIPO:
                raise ValueError(f"Tipo de cadastro inválido: {tipo}.")
        else:
            tipos = [t for t in _ROTULOS_TIPO if not somente_tipo or t in _TIPOS_PESSOA]
            escolha = menu_botoes("Tipo de cadastro", [_ROTULOS_TIPO[t] for t in tipos])
            if escolha == 0:
                raise OperacaoCanceladaException()
            tipo = tipos[escolha - 1]

        dados: dict = {"tipo": tipo}
        if somente_tipo:
            return dados
        dados.update(self._coletar(tipo, _CAMPOS_INCLUSAO[tipo], f"Cadastro: {_ROTULOS_TIPO[tipo]}"))
        return dados

    def solicitar_id(self, tipo: str) -> int | str:
        if tipo in _TIPOS_PESSOA:
            return self.solicitar_cpf_pessoa()
        if tipo == "procedimento":
            return solicitar_inteiro("ID do procedimento: ")
        if tipo in ("clinica", "tipo_atendimento"):
            return solicitar_texto(f"Nome de {tipo.replace('_', ' ')}: ")
        raise ValueError(f"Tipo de cadastro inválido: {tipo}.")

    def solicitar_dados_alteracao(self, tipo: str, valores_iniciais: dict | None = None) -> dict:
        """valores_iniciais (opcional): dados atuais, para pré-preencher o formulário."""
        if tipo not in _CAMPOS_ALTERACAO:
            raise ValueError(f"Tipo de cadastro inválido: {tipo}.")
        return self._coletar(tipo, _CAMPOS_ALTERACAO[tipo],
                             f"Alterar: {_ROTULOS_TIPO[tipo]}", valores_iniciais)

    def _coletar(self, tipo: str, campos: list, titulo: str, iniciais: dict | None = None) -> dict:
        dados = formulario(titulo, campos, iniciais)
        if "custo" in dados:
            dados["custo"] = float(dados["custo"])
        if tipo == "clinica":
            dados["horarios_funcionamento"] = self.solicitar_horarios_funcionamento(
                (iniciais or {}).get("horarios_funcionamento")
            )
        return dados

    def solicitar_horarios_funcionamento(self, horarios_iniciais: list[dict] | None = None) -> list[dict]:
        atuais = {h["dia_semana"]: h for h in (horarios_iniciais or [])}
        layout = [
            [sg.Text("Marque os dias em que a clínica funciona e informe os horários (HH:MM).")],
            [sg.Text("", size=(14, 1)), sg.Text("Abertura", size=(10, 1)), sg.Text("Fechamento", size=(10, 1))],
        ]
        for dia in DIAS_SEMANA:
            h = atuais.get(dia)
            layout.append([
                sg.Checkbox(dia.capitalize(), key=("func", dia), default=h is not None, size=(12, 1)),
                sg.Input(formatar_valor(h["hora_abertura"]) if h else "", key=("abre", dia), size=(10, 1)),
                sg.Input(formatar_valor(h["hora_fechamento"]) if h else "", key=("fecha", dia), size=(10, 1)),
            ])
        layout.append([sg.Button("Salvar"), sg.Button("Cancelar")])

        janela = sg.Window("Horários de funcionamento", layout, modal=True, finalize=True)
        try:
            while True:
                botao, valores = janela.read()
                if botao in (None, "Cancelar"):
                    raise OperacaoCanceladaException()
                horarios, erros = [], []
                for dia in DIAS_SEMANA:
                    if not valores[("func", dia)]:
                        continue
                    try:
                        abertura = converter_hora((valores[("abre", dia)] or "").strip())
                        fechamento = converter_hora((valores[("fecha", dia)] or "").strip())
                    except ValueError:
                        erros.append(f"{dia.capitalize()}: informe os horários no formato HH:MM.")
                        continue
                    if abertura >= fechamento:
                        erros.append(f"{dia.capitalize()}: a abertura deve ocorrer antes do fechamento.")
                        continue
                    horarios.append({"dia_semana": dia, "hora_abertura": abertura,
                                     "hora_fechamento": fechamento})
                if not erros:
                    return horarios
                sg.popup("\n".join(erros), title="Horários inválidos")
        finally:
            janela.close()

    def exibir_listagem(self, itens: list, titulo: str = "Listagem") -> None:
        exibir_tabela(itens, titulo)

    def exibir_mensagem(self, texto: str) -> None:
        sg.popup(texto, title="Aviso")
