import FreeSimpleGUI as sg

from ._entrada import (
    OperacaoCanceladaException,
    confirmar,
    converter_decimal,
    converter_texto,
    escolher_na_lista,
    formulario,
    menu_botoes,
)


def _campo(chave, rotulo, conversor=converter_texto, formato="um texto"):
    return (chave, rotulo, conversor, formato, True)


def _v(item, chave, padrao=None):
    """Lê um campo de um dict ou de um objeto."""
    valor = item.get(chave, padrao) if isinstance(item, dict) else getattr(item, chave, padrao)
    return padrao if valor is None else valor


def _linha(p) -> str:
    return (
        f"{_v(p, 'id', '')} | {_v(p, 'descricao', '')} | R$ {float(_v(p, 'custo', 0)):.2f} | "
        f"Profissional: {_v(p, 'profissional_nome', '')}"
    )


class VisaoProcedimentos:
    def menu_procedimentos(self) -> int:
        """1 Incluir, 2 Alterar, 3 Listar, 4 Excluir; 0 = Retornar (ou fechar a janela).
        Em qualquer opção, o controlador deve primeiro chamar
        VisaoAtendimentos.selecionar_atendimento()."""
        return menu_botoes(
            "Procedimentos", ["Incluir", "Alterar", "Listar", "Excluir"], voltar="Retornar"
        )

    # ------------------------------------------------- incluir / alterar
    def solicitar_procedimento(self, profissionais: list | None = None) -> dict:
        """Tela "Incluir procedimento".
        profissionais (para o botão Buscar): lista de (cpf, descrição), ex.: ("98765432100", "Joao Lima").
        Devolve: id, descricao, custo (float) e profissional_responsavel_cpf."""
        campos = [
            _campo("id", "Código do procedimento"),
            self._campo_descricao(),
            self._campo_custo(),
            self._campo_profissional(),
        ]
        dados = formulario("Incluir procedimento", campos, botao_ok="Confirmar",
                        buscas=self._buscas(profissionais))
        dados["custo"] = float(dados["custo"])
        return dados

    def solicitar_dados_alteracao(self, codigo: str, profissionais: list | None = None,
                                valores_iniciais: dict | None = None) -> dict:
        """Tela "Alterar procedimento <codigo>", com os dados atuais preenchidos.
        valores_iniciais: descricao, custo e profissional_responsavel_cpf.
        Devolve as mesmas chaves da inclusão, menos `id` (o código não muda)."""
        iniciais = dict(valores_iniciais or {})
        if iniciais.get("custo") is not None:
            iniciais["custo"] = f"{float(iniciais['custo']):.2f}"
        campos = [self._campo_descricao(), self._campo_custo(), self._campo_profissional()]
        dados = formulario(f"Alterar procedimento {codigo}", campos, iniciais,
                        botao_ok="Confirmar", buscas=self._buscas(profissionais))
        dados["custo"] = float(dados["custo"])
        return dados

    @staticmethod
    def _campo_descricao():
        return _campo("descricao", "Descrição")

    @staticmethod
    def _campo_custo():
        return _campo("custo", "Custo (R$)", converter_decimal, "um valor numérico")

    @staticmethod
    def _campo_profissional():
        return _campo("profissional_responsavel_cpf", "CPF do profissional")

    @staticmethod
    def _buscas(profissionais):
        return {"profissional_responsavel_cpf": ("Buscar: CPF do profissional", profissionais or [])}

    # ---------------------------------------------- selecionar / excluir
    def selecionar_procedimento(self, procedimentos: list):
        """Tela "Selecione o procedimento" (Alterar e Excluir), com os procedimentos do
        atendimento escolhido. Cada item (dict ou objeto) precisa de: id, descricao, custo,
        profissional_nome. Devolve o item escolhido."""
        if not procedimentos:
            sg.popup("Nenhum procedimento encontrado.", title="Aviso")
            raise OperacaoCanceladaException()
        indice = escolher_na_lista("Selecione o procedimento", [_linha(p) for p in procedimentos])
        if indice is None:
            raise OperacaoCanceladaException()
        return procedimentos[indice]

    def confirmar_exclusao(self, codigo: str) -> bool:
        return confirmar("Confirmação", f"Excluir o procedimento {codigo}?")

    # ------------------------------------------------------------ listar
    def exibir_procedimentos(self, itens: list, codigo_atendimento: str | None = None) -> None:
        """Lista todos os procedimentos do atendimento numa janela só."""
        titulo = (f"Procedimentos do atendimento {codigo_atendimento}"
                if codigo_atendimento else "Procedimentos")
        if not itens:
            sg.popup("Nenhum procedimento encontrado.", title="Aviso")
            return
        layout = [
            [sg.Text(titulo, font=("Helvetica", 12, "bold"), pad=(5, (0, 8)))],
            [sg.Multiline("\n".join(_linha(p) for p in itens),
                        size=(72, min(max(len(itens), 3), 14)), disabled=True)],
            [sg.Button("Fechar")],
        ]
        janela = sg.Window(titulo, layout, modal=True)
        janela.read()
        janela.close()
