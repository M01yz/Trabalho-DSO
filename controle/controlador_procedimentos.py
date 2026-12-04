from entidades.procedimento import Procedimento
from entidades.profissional import Profissional
from entidades.repositorio_sistema import RepositorioSistema
from entidades.servico_procedimentos import ServicoProcedimentos
from limite.visao_atendimentos import VisaoAtendimentos
from limite.visao_procedimentos import VisaoProcedimentos
from controle.singleton import Singleton
from controle.tratamento_erros import abrir_menu


class ControladorProcedimentos(Singleton):
    """Procedimentos sempre pertencem a um atendimento: toda opção começa
    escolhendo o atendimento."""

    def __init__(
        self,
        repositorio_sistema: RepositorioSistema,
        visao: VisaoProcedimentos | None = None,
        visao_atendimentos: VisaoAtendimentos | None = None,
        servico: ServicoProcedimentos | None = None,
    ) -> None:
        if hasattr(self, "_singleton_initialized"):
            return
        self.__repositorio_sistema = repositorio_sistema
        self.__visao = visao if visao is not None else VisaoProcedimentos()
        self.__visao_atendimentos = (
            visao_atendimentos if visao_atendimentos is not None else VisaoAtendimentos()
        )
        self.__servico = servico or ServicoProcedimentos(repositorio_sistema)
        self._singleton_initialized = True

    # ------------------------------------------------------------ telas
    def abrir_tela(self) -> None:
        abrir_menu(
            self.__visao.menu_procedimentos,
            {
                "incluir": self.__tela_incluir,
                "alterar": self.__tela_alterar,
                "listar": self.__tela_listar,
                "excluir": self.__tela_excluir,
            },
            self.__visao.exibir_mensagem,
        )

    def __selecionar_atendimento(self):
        return self.__visao_atendimentos.selecionar_atendimento(
            self.__repositorio_sistema.listar("atendimentos")
        )

    def __opcoes_profissionais(self) -> list[tuple[str, str]]:
        return [(p.cpf, p.nome) for p in self.listar_profissionais()]

    def __tela_incluir(self) -> None:
        atendimento = self.__selecionar_atendimento()
        dados = self.__visao.solicitar_procedimento(self.__opcoes_profissionais())
        self.incluir(atendimento.id, dados)
        self.__visao.exibir_mensagem("Procedimento incluído com sucesso.")

    def __tela_alterar(self) -> None:
        atendimento = self.__selecionar_atendimento()
        procedimento = self.__visao.selecionar_procedimento(atendimento.procedimentos)
        iniciais = {
            "descricao": procedimento.descricao,
            "custo": float(procedimento.custo),
            "profissional_responsavel_cpf": procedimento.profissional_responsavel_cpf,
        }
        dados = self.__visao.solicitar_dados_alteracao(
            procedimento.id, self.__opcoes_profissionais(), iniciais
        )
        self.alterar(procedimento.id, dados)
        self.__visao.exibir_mensagem("Procedimento alterado com sucesso.")

    def __tela_listar(self) -> None:
        atendimento = self.__selecionar_atendimento()
        self.__visao.exibir_procedimentos(atendimento.procedimentos, atendimento.id)

    def __tela_excluir(self) -> None:
        atendimento = self.__selecionar_atendimento()
        procedimento = self.__visao.selecionar_procedimento(atendimento.procedimentos)
        if self.__visao.confirmar_exclusao(procedimento.id):
            self.excluir(procedimento.id)
            self.__visao.exibir_mensagem("Procedimento excluído com sucesso.")

    # ------------------------------------------------------------ operações
    def incluir(self, atendimento_id: str, dados: dict) -> Procedimento:
        return self.__servico.incluir(atendimento_id, dados)

    def alterar(self, procedimento_id: str, dados: dict) -> None:
        self.__servico.alterar(procedimento_id, dados)

    def excluir(self, procedimento_id: str) -> None:
        self.__servico.excluir(procedimento_id)

    def listar(self) -> list[Procedimento]:
        return self.__servico.listar()

    def listar_profissionais(self) -> list[Profissional]:
        return self.__servico.listar_profissionais()
