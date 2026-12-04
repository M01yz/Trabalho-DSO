from pathlib import Path

from exceptions.erro_cadastro_duplicado import ErroCadastroDuplicado

from .atendimento import Atendimento
from .clinica import Clinica
from .dao import (
    DAO,
    AtendimentoDAO,
    ClinicaDAO,
    PagamentoDAO,
    PessoaDAO,
    ProcedimentoDAO,
    TipoAtendimentoDAO,
)
from .pagamento import Pagamento
from .pessoa import Pessoa
from .procedimento import Procedimento
from .tipo_atendimento import TipoAtendimento

Entidade = Atendimento | Clinica | Pagamento | Pessoa | Procedimento | TipoAtendimento

# nome usado pelos serviços (singular ou plural) -> coleção
_COLECOES = {
    "pessoa": "pessoas", "pessoas": "pessoas",
    "clinica": "clinicas", "clinicas": "clinicas",
    "tipo_atendimento": "tipos_atendimento", "tipos_atendimento": "tipos_atendimento",
    "atendimento": "atendimentos", "atendimentos": "atendimentos",
    "procedimento": "procedimentos", "procedimentos": "procedimentos",
    "pagamento": "pagamentos", "pagamentos": "pagamentos",
}
_NOMES = {
    "pessoas": "pessoa", "clinicas": "clínica", "tipos_atendimento": "tipo de atendimento",
    "atendimentos": "atendimento", "procedimentos": "procedimento", "pagamentos": "pagamento",
}


class RepositorioSistema:
    """Ponto único de acesso aos dados para os serviços e controladores.

    Cada coleção é gravada pelo seu DAO, num arquivo próprio dentro de `pasta_dados`
    (pessoas.pkl, clinicas.pkl, atendimentos.pkl...). Como cada arquivo guarda cópias
    dos objetos ligados a ele (ex.: o paciente dentro do atendimento), ao carregar o
    repositório religa essas ligações aos objetos vindos do DAO correspondente."""

    def __init__(self, pasta_dados: str | Path = "dados"):
        pasta = Path(pasta_dados)
        self.__daos: dict[str, DAO] = {
            "pessoas": PessoaDAO(pasta / "pessoas.pkl"),
            "clinicas": ClinicaDAO(pasta / "clinicas.pkl"),
            "tipos_atendimento": TipoAtendimentoDAO(pasta / "tipos_atendimento.pkl"),
            "atendimentos": AtendimentoDAO(pasta / "atendimentos.pkl"),
            "procedimentos": ProcedimentoDAO(pasta / "procedimentos.pkl"),
            "pagamentos": PagamentoDAO(pasta / "pagamentos.pkl"),
        }
        self.__religar_referencias()

    # ------------------------------------------------------------ consultas
    def buscar_por_id(self, tipo: str, chave: object) -> Entidade | None:
        return self.__dao(tipo).get(chave)

    def listar(self, tipo: str) -> list:
        return self.__dao(tipo).get_all()

    # ------------------------------------------------------------ alterações
    def salvar(self, entidade: Entidade) -> None:
        colecao = self.__colecao_de(entidade)
        dao = self.__daos[colecao]
        chave = dao.chave(entidade)
        if dao.get(chave) is not None:
            raise ErroCadastroDuplicado(
                f"Já existe um cadastro de {_NOMES[colecao]} com o identificador {chave}."
            )
        dao.add(entidade)
        self.__persistir_ligados(colecao)

    def atualizar(self, entidade: Entidade) -> None:
        colecao = self.__colecao_de(entidade)
        try:
            self.__daos[colecao].update(entidade)
        except KeyError as erro:
            raise ValueError(
                f"{type(entidade).__name__} com identificador "
                f"{self.__daos[colecao].chave(entidade)} não encontrado."
            ) from erro
        self.__persistir_ligados(colecao)

    def excluir(self, entidade: Entidade) -> None:
        colecao = self.__colecao_de(entidade)
        dao = self.__daos[colecao]
        dao.remove(dao.chave(entidade))
        self.__persistir_ligados(colecao)

    # ------------------------------------------------------------ apoio
    def __dao(self, tipo: str) -> DAO:
        colecao = _COLECOES.get(tipo.strip().lower())
        if colecao is None:
            raise ValueError(f"Tipo de entidade não suportado: {tipo}")
        return self.__daos[colecao]

    def __colecao_de(self, entidade: object) -> str:
        for colecao, dao in self.__daos.items():
            if isinstance(entidade, dao.tipo_aceito()):
                return colecao
        raise TypeError(f"Tipo de entidade não suportado: {type(entidade).__name__}")

    def __persistir_ligados(self, alterada: str) -> None:
        """Uma operação costuma mudar também objetos de outras coleções (ex.: incluir um
        pagamento altera a lista de pagamentos do atendimento). Por isso, depois de
        gravar a coleção alterada, os outros arquivos também são regravados."""
        for colecao, dao in self.__daos.items():
            if colecao != alterada:
                dao.persistir()

    def __religar_referencias(self) -> None:
        pessoas = self.__daos["pessoas"]
        clinicas = self.__daos["clinicas"]
        tipos = self.__daos["tipos_atendimento"]
        atendimentos = self.__daos["atendimentos"]
        procedimentos = self.__daos["procedimentos"]
        pagamentos = self.__daos["pagamentos"]

        def unico(dao: DAO, objeto):
            """O objeto carregado pelo DAO dono dele (ou o próprio, se não existir)."""
            if objeto is None:
                return None
            return dao.get(dao.chave(objeto)) or objeto

        def existentes(dao: DAO, objetos: list) -> list:
            """Só os objetos que ainda existem no DAO dono deles."""
            return [dao.get(dao.chave(o)) for o in objetos if dao.get(dao.chave(o)) is not None]

        for procedimento in procedimentos.get_all():
            procedimento.profissional_responsavel = unico(
                pessoas, procedimento.profissional_responsavel
            )
            procedimento.tipo_atendimento = unico(tipos, procedimento.tipo_atendimento)

        for atendimento in atendimentos.get_all():
            atendimento.religar(
                paciente=unico(pessoas, atendimento.paciente),
                tipo_atendimento=unico(tipos, atendimento.tipo_atendimento),
                responsavel_legal=unico(pessoas, atendimento.responsavel_legal),
                profissional=unico(pessoas, atendimento.profissional),
                clinica=unico(clinicas, atendimento.clinica),
                procedimentos=existentes(procedimentos, atendimento.procedimentos),
                pagamentos=existentes(pagamentos, atendimento.pagamentos),
            )

        for clinica in clinicas.get_all():
            clinica.religar(
                profissionais=existentes(pessoas, clinica.profissionais),
                atendimentos=existentes(atendimentos, clinica.atendimentos),
            )
