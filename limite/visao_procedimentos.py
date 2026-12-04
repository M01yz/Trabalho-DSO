"""Telas de procedimentos. Em toda opção o controlador escolhe antes o atendimento
(VisaoAtendimentos.selecionar_atendimento)."""
from ._entrada import (
    aviso,
    campo,
    confirmar,
    converter_valor_positivo,
    exibir_blocos,
    formulario,
    menu_botoes,
    reais,
    selecionar,
)

_OPCOES_MENU = ["incluir", "alterar", "listar", "excluir"]
_DESCRICAO = campo("descricao", "Descrição")
_CUSTO = campo("custo", "Custo (R$)", converter_valor_positivo, "um valor numérico maior que zero")
_PROFISSIONAL = campo("profissional_responsavel_cpf", "CPF do profissional")


def _linha(p) -> str:
    return (f"{p.id} | {p.descricao} | {reais(p.custo)} | "
            f"Profissional: {p.profissional_responsavel.nome}")


def _buscas(profissionais: list | None) -> dict:
    return {"profissional_responsavel_cpf": ("Buscar: CPF do profissional", profissionais or [])}


class VisaoProcedimentos:
    def menu_procedimentos(self) -> str | None:
        """Devolve "incluir", "alterar", "listar", "excluir", ou None para Retornar."""
        escolha = menu_botoes("Procedimentos", ["Incluir", "Alterar", "Listar", "Excluir"])
        return None if escolha == 0 else _OPCOES_MENU[escolha - 1]

    # ------------------------------------------------- incluir / alterar
    def solicitar_procedimento(self, profissionais: list | None = None) -> dict:
        """Tela "Incluir procedimento". profissionais: [(cpf, nome)] para o Buscar.
        Devolve: id, descricao, custo (float) e profissional_responsavel_cpf."""
        campos = [campo("id", "Código do procedimento"), _DESCRICAO, _CUSTO, _PROFISSIONAL]
        return formulario("Incluir procedimento", campos, buscas=_buscas(profissionais))

    def solicitar_dados_alteracao(self, codigo: str, profissionais: list | None = None,
                                  valores_iniciais: dict | None = None) -> dict:
        """Tela "Alterar procedimento <codigo>", com os dados atuais preenchidos."""
        return formulario(f"Alterar procedimento {codigo}", [_DESCRICAO, _CUSTO, _PROFISSIONAL],
                          valores_iniciais, buscas=_buscas(profissionais))

    # ---------------------------------------------- selecionar / excluir
    def selecionar_procedimento(self, procedimentos: list):
        return selecionar("Selecione o procedimento", procedimentos, _linha,
                          "Este atendimento não tem procedimentos.")

    def confirmar_exclusao(self, codigo: str) -> bool:
        return confirmar("Confirmação", f"Excluir o procedimento {codigo}?")

    # ------------------------------------------------------------ listar
    def exibir_procedimentos(self, itens: list, codigo_atendimento: str) -> None:
        titulo = f"Procedimentos do atendimento {codigo_atendimento}"
        if not itens:
            aviso("Este atendimento não tem procedimentos.")
            return
        exibir_blocos(titulo, ["\n".join(_linha(p) for p in itens)])

    def exibir_mensagem(self, texto: str) -> None:
        aviso(texto)
