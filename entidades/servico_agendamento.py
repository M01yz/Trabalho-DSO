from datetime import date, datetime, time
from math import isfinite

from exceptions.erro_atendimento_independente import ErroAtendimentoIndependente
from exceptions.erro_cadastro_duplicado import ErroCadastroDuplicado
from exceptions.erro_conflito_agendamento import ErroConflitoAgendamento
from exceptions.erro_horario_invalido import ErroHorarioInvalido
from exceptions.erro_cadastro_invalido import ErroCadastroInvalido
from .atendimento import Atendimento
from .clinica import Clinica
from .pagamento import Pagamento
from .paciente import Paciente
from .profissional import Profissional
from .repositorio_sistema import RepositorioSistema
from .responsavel import ResponsavelLegal
from .tipo_atendimento import TipoAtendimento


class ServicoAgendamento:
    def __init__(self, repositorio_sistema: RepositorioSistema):
        self.__repositorio_sistema = repositorio_sistema

    # ------------------------------------------------------------ buscas
    def buscar_clinica(self, clinica_id: str) -> Clinica:
        clinica = self.__repositorio_sistema.buscar_por_id("clinicas", clinica_id)
        if not isinstance(clinica, Clinica):
            raise ErroCadastroInvalido(f"Clínica com código {clinica_id} não encontrada.")
        return clinica

    def buscar_paciente(self, paciente_cpf: str) -> Paciente:
        if not isinstance(paciente_cpf, str) or not paciente_cpf:
            raise ErroCadastroInvalido("O CPF do paciente deve ser informado.")
        paciente = self.__repositorio_sistema.buscar_por_id("pessoas", paciente_cpf)
        if not isinstance(paciente, Paciente):
            raise ErroCadastroInvalido(f"Paciente com CPF {paciente_cpf} não encontrado.")
        return paciente

    def buscar_profissional(self, profissional_cpf: str) -> Profissional:
        if not isinstance(profissional_cpf, str) or not profissional_cpf:
            raise ErroCadastroInvalido("O CPF do profissional deve ser informado.")
        profissional = self.__repositorio_sistema.buscar_por_id("pessoas", profissional_cpf)
        if not isinstance(profissional, Profissional):
            raise ErroCadastroInvalido(
                f"Profissional com CPF {profissional_cpf} não encontrado."
            )
        return profissional

    def buscar_tipo_atendimento(self, tipo_atendimento_id: str) -> TipoAtendimento:
        tipo = self.__repositorio_sistema.buscar_por_id(
            "tipos_atendimento",
            tipo_atendimento_id,
        )
        if not isinstance(tipo, TipoAtendimento):
            raise ErroCadastroInvalido(
                f"Tipo de atendimento com código {tipo_atendimento_id} não encontrado."
            )
        return tipo

    def buscar_responsavel(self, responsavel_cpf: str | None) -> ResponsavelLegal | None:
        if not responsavel_cpf:
            return None
        responsavel = self.__repositorio_sistema.buscar_por_id("pessoas", responsavel_cpf)
        if not isinstance(responsavel, ResponsavelLegal):
            raise ErroCadastroInvalido(
                f"Acompanhante com CPF {responsavel_cpf} não encontrado."
            )
        return responsavel

    # ------------------------------------------------------------ operações
    def agendar(
        self,
        id: str,
        data: date,
        hora_inicio: time,
        hora_fim: time,
        valor: float,
        clinica_id: str,
        paciente_cpf: str,
        profissional_cpf: str,
        tipo_atendimento_id: str,
        responsavel_legal_cpf: str | None = None,
    ) -> Atendimento:
        if not isinstance(id, str) or not id.strip():
            raise ErroCadastroInvalido("O código do atendimento deve ser informado.")
        id = id.strip()
        if self.__repositorio_sistema.buscar_por_id("atendimentos", id) is not None:
            raise ErroCadastroDuplicado(f"Já existe um atendimento com o código {id}.")

        clinica = self.buscar_clinica(clinica_id)
        atendimento = Atendimento(
            id,
            data,
            hora_inicio,
            hora_fim,
            valor,
            self.buscar_paciente(paciente_cpf),
            self.buscar_tipo_atendimento(tipo_atendimento_id),
            self.buscar_responsavel(responsavel_legal_cpf),
        )
        atendimento.profissional = self.buscar_profissional(profissional_cpf)
        atendimento.clinica = clinica
        self.validar_agendamento(atendimento)
        clinica.vincular_atendimento(atendimento)
        self.__repositorio_sistema.salvar(atendimento)
        return atendimento

    def alterar(self, atendimento: Atendimento) -> None:
        atendimento_existente = self.__repositorio_sistema.buscar_por_id(
            "atendimentos",
            atendimento.id,
        )
        if not isinstance(atendimento_existente, Atendimento):
            raise ErroCadastroInvalido(
                f"Atendimento com código {atendimento.id} não encontrado."
            )
        if atendimento.clinica is None:
            atendimento.clinica = atendimento_existente.clinica
        self.validar_agendamento(atendimento, ignorar_id=atendimento_existente.id)

        clinica_antiga = atendimento_existente.clinica
        atendimento_existente.atualizar_dados(
            data=atendimento.data,
            hora_inicio=atendimento.hora_inicio,
            hora_fim=atendimento.hora_fim,
            valor_inicial=atendimento.valor_inicial,
            paciente=atendimento.paciente,
            tipo_atendimento=atendimento.tipo_atendimento,
            responsavel_legal=atendimento.responsavel_legal,
            profissional=atendimento.profissional,
            clinica=atendimento.clinica,
        )
        if clinica_antiga is not atendimento.clinica:
            if clinica_antiga is not None and atendimento_existente in clinica_antiga.atendimentos:
                clinica_antiga.desvincular_atendimento(atendimento_existente)
            atendimento.clinica.vincular_atendimento(atendimento_existente)
        self.__repositorio_sistema.atualizar(atendimento_existente)

    def cancelar(self, id: str) -> None:
        """Exclui o atendimento junto com os procedimentos e pagamentos dele."""
        atendimento = self.__repositorio_sistema.buscar_por_id("atendimentos", id)
        if not isinstance(atendimento, Atendimento):
            raise ErroCadastroInvalido(f"Atendimento com código {id} não encontrado.")

        for pagamento in self.__repositorio_sistema.listar("pagamentos"):
            if pagamento.atendimento_id == id:
                self.__repositorio_sistema.excluir(pagamento)
        for procedimento in atendimento.procedimentos:
            self.__repositorio_sistema.excluir(procedimento)

        if atendimento.clinica is not None and atendimento in atendimento.clinica.atendimentos:
            atendimento.clinica.desvincular_atendimento(atendimento)
        self.__repositorio_sistema.excluir(atendimento)

    # ------------------------------------------------------------ validação
    def validar_agendamento(
        self,
        atendimento: Atendimento,
        ignorar_id: str | None = None,
    ) -> None:
        if not isinstance(atendimento.data, date) or isinstance(atendimento.data, datetime):
            raise ErroHorarioInvalido("A data do atendimento é inválida.")
        if not isinstance(atendimento.hora_inicio, time) or not isinstance(
            atendimento.hora_fim,
            time,
        ):
            raise ErroHorarioInvalido("Os horários do atendimento são inválidos.")
        if atendimento.hora_inicio >= atendimento.hora_fim:
            raise ErroHorarioInvalido("O horário de início deve ser anterior ao término.")
        if (
            not isinstance(atendimento.valor_inicial, (int, float))
            or not isfinite(atendimento.valor_inicial)
            or atendimento.valor_inicial <= 0
        ):
            raise ErroCadastroInvalido("O valor do atendimento deve ser maior que zero.")

        if not isinstance(atendimento.paciente, Paciente):
            raise ErroCadastroInvalido("O atendimento deve estar associado a um paciente.")
        if not isinstance(atendimento.tipo_atendimento, TipoAtendimento):
            raise ErroCadastroInvalido(
                "O atendimento deve estar associado a um tipo de atendimento."
            )
        if atendimento.paciente.idade_na_data(atendimento.data) < 0:
            raise ErroHorarioInvalido(
                "A data do atendimento não pode ser anterior ao nascimento."
            )
        responsavel = atendimento.responsavel_legal
        if not atendimento.paciente.pode_atender_sozinho(atendimento.data):
            if not isinstance(responsavel, ResponsavelLegal):
                raise ErroAtendimentoIndependente(
                    "O paciente é menor de idade e precisa de um acompanhante maior de idade."
                )
            if not responsavel.maior_de_idade(atendimento.data):
                raise ErroAtendimentoIndependente(
                    "O acompanhante deve ser maior de idade."
                )

        if any(
            isinstance(pagamento, Pagamento)
            and pagamento.atendimento_id == atendimento.id
            and pagamento.data_pagamento > atendimento.data
            for pagamento in self.__repositorio_sistema.listar("pagamentos")
        ):
            raise ErroHorarioInvalido(
                "A data do atendimento não pode ser anterior à data de um pagamento."
            )

        if not isinstance(atendimento.clinica, Clinica):
            raise ErroCadastroInvalido("O atendimento deve estar associado a uma clínica.")
        if not atendimento.clinica.dentro_do_expediente(
            atendimento.data,
            atendimento.hora_inicio,
            atendimento.hora_fim,
        ):
            raise ErroHorarioInvalido(
                "O horário solicitado está fora do expediente da clínica."
            )

        profissional = atendimento.profissional
        if not isinstance(profissional, Profissional):
            raise ErroCadastroInvalido(
                "O atendimento deve estar associado a um profissional."
            )
        if profissional not in atendimento.clinica.profissionais:
            raise ErroCadastroInvalido(
                f"O profissional {profissional.nome} não está vinculado à clínica "
                f"{atendimento.clinica.nome}."
            )
        if not self.profissional_disponivel(atendimento, ignorar_id):
            raise ErroConflitoAgendamento(
                f"O profissional {profissional.nome} já tem um atendimento nesse horário."
            )

    def profissional_disponivel(
        self,
        atendimento: Atendimento,
        ignorar_id: str | None = None,
    ) -> bool:
        return not any(
            outro is not atendimento
            and outro.id != ignorar_id
            and outro.profissional is atendimento.profissional
            and outro.data == atendimento.data
            and atendimento.hora_inicio < outro.hora_fim
            and outro.hora_inicio < atendimento.hora_fim
            for outro in self.__repositorio_sistema.listar("atendimentos")
        )
