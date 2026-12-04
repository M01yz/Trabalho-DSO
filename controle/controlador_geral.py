from controle.controlador_atendimentos import ControladorAtendimentos
from controle.controlador_clinicas import ControladorClinicas
from controle.controlador_pagamentos import ControladorPagamentos
from controle.controlador_pessoas import ControladorPessoas
from controle.controlador_procedimentos import ControladorProcedimentos
from controle.controlador_relatorios import ControladorRelatorios
from controle.controlador_tipos_atendimento import ControladorTiposAtendimento
from controle.singleton import Singleton
from controle.tratamento_erros import executar_com_tratamento
from entidades.repositorio_sistema import RepositorioSistema
from limite.visao_atendimentos import VisaoAtendimentos
from limite.visao_cadastros import VisaoCadastros
from limite.visao_pagamentos import VisaoPagamentos
from limite.visao_principal import VisaoPrincipal
from limite.visao_procedimentos import VisaoProcedimentos


class ControladorGeral(Singleton):
    """Controlador principal: cria o repositório e os demais controladores e
    encaminha cada botão do menu principal para o controlador responsável."""

    def __init__(self) -> None:
        if hasattr(self, "_singleton_initialized"):
            return
        self.__repositorio = RepositorioSistema()
        self.__visao_principal = VisaoPrincipal()
        visao_cadastros = VisaoCadastros()
        visao_atendimentos = VisaoAtendimentos()

        self.__controlador_pessoas = ControladorPessoas(self.__repositorio, visao_cadastros)
        self.__controlador_clinicas = ControladorClinicas(self.__repositorio, visao_cadastros)
        self.__controlador_tipos_atendimento = ControladorTiposAtendimento(
            self.__repositorio, visao_cadastros
        )
        self.__controlador_atendimentos = ControladorAtendimentos(
            self.__repositorio, visao_atendimentos
        )
        self.__controlador_procedimentos = ControladorProcedimentos(
            self.__repositorio, VisaoProcedimentos(), visao_atendimentos
        )
        self.__controlador_pagamentos = ControladorPagamentos(
            self.__repositorio, VisaoPagamentos(), visao_atendimentos
        )
        self.__controlador_relatorios = ControladorRelatorios(self.__repositorio)
        self._singleton_initialized = True

    def executar(self) -> None:
        """Mostra o menu principal até o usuário clicar em Finalizar sistema."""
        while True:
            opcao = self.__visao_principal.menu_principal()
            if opcao is None:
                return
            executar_com_tratamento(
                lambda: self.__abrir_tela(opcao),
                self.__visao_principal.exibir_mensagem,
            )

    def __abrir_tela(self, opcao: str) -> None:
        if opcao in ("paciente", "profissional", "responsavel_legal"):
            self.__controlador_pessoas.abrir_tela(opcao)
        elif opcao == "clinica":
            self.__controlador_clinicas.abrir_tela()
        elif opcao == "tipo_atendimento":
            self.__controlador_tipos_atendimento.abrir_tela()
        elif opcao == "atendimentos":
            self.__controlador_atendimentos.abrir_tela()
        elif opcao == "procedimentos":
            self.__controlador_procedimentos.abrir_tela()
        elif opcao == "pagamentos":
            self.__controlador_pagamentos.abrir_tela()
        elif opcao == "relatorios":
            self.__controlador_relatorios.abrir_tela()
        else:
            raise ValueError(f"Opção inválida no menu principal: {opcao}.")
