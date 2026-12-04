from controle.controlador_atendimentos import ControladorAtendimentos
from controle.controlador_clinicas import ControladorClinicas
from controle.controlador_pagamentos import ControladorPagamentos
from controle.controlador_pessoas import ControladorPessoas
from controle.controlador_procedimentos import ControladorProcedimentos
from controle.controlador_relatorios import ControladorRelatorios
from controle.controlador_tipos_atendimento import ControladorTiposAtendimento
from controle.tratamento_erros import executar_com_tratamento
from entidades.repositorio_sistema import RepositorioSistema
from limite.visao_atendimentos import VisaoAtendimentos
from limite.visao_cadastros import VisaoCadastros
from limite.visao_pagamentos import VisaoPagamentos
from limite.visao_principal import VisaoPrincipal
from limite.visao_procedimentos import VisaoProcedimentos


def executar() -> None:
    repositorio = RepositorioSistema()
    visao_principal = VisaoPrincipal()
    visao_cadastros = VisaoCadastros()
    visao_atendimentos = VisaoAtendimentos()

    pessoas = ControladorPessoas(repositorio, visao_cadastros)
    telas = {
        "paciente": lambda: pessoas.abrir_tela("paciente"),
        "profissional": lambda: pessoas.abrir_tela("profissional"),
        "responsavel_legal": lambda: pessoas.abrir_tela("responsavel_legal"),
        "clinica": ControladorClinicas(repositorio, visao_cadastros).abrir_tela,
        "tipo_atendimento": ControladorTiposAtendimento(repositorio, visao_cadastros).abrir_tela,
        "atendimentos": ControladorAtendimentos(repositorio, visao_atendimentos).abrir_tela,
        "procedimentos": ControladorProcedimentos(
            repositorio, VisaoProcedimentos(), visao_atendimentos
        ).abrir_tela,
        "pagamentos": ControladorPagamentos(
            repositorio, VisaoPagamentos(), visao_atendimentos
        ).abrir_tela,
        "relatorios": ControladorRelatorios(repositorio).abrir_tela,
    }

    while True:
        opcao = visao_principal.menu_principal()
        if opcao is None:
            return
        executar_com_tratamento(telas[opcao], visao_principal.exibir_mensagem)
