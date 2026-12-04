from daos.clinica_dao import ClinicaDAO
from exception.objeto_em_uso_exception import ObjetoEmUsoException
from exception.objeto_nao_encontrado_exception import ObjetoNaoEncontradoException
from exception.sistema_exception import SistemaException
from exception.valor_invalido_exception import ValorInvalidoException
from models.clinica import Clinica
from views.tela_clinica import TelaClinica


class ControladorClinica:
    def __init__(self, controlador_profissional):
        self.__clinica_dao = ClinicaDAO()
        self.__controlador_profissional = controlador_profissional
        self.__controlador_atendimento = None
        self.__tela = TelaClinica()

    def vincula_atendimento(self, controlador_atendimento):
        self.__controlador_atendimento = controlador_atendimento

    def reconecta_profissionais(self):
        """Cada arquivo .pkl guarda sua própria cópia dos objetos. Ao abrir o
        sistema, troca os profissionais de cada clínica pelos objetos do
        ProfissionalDAO, para que uma alteração no profissional apareça em todo lugar."""
        for clinica in self.clinicas:
            antigos = list(clinica.profissionais)
            for profissional in antigos:
                clinica.remover_profissional(profissional)
            for profissional in antigos:
                try:
                    clinica.adicionar_profissional(
                        self.__controlador_profissional.buscar_por_cpf(profissional.cpf))
                except ObjetoNaoEncontradoException:
                    pass

    def desvincular_de_todas(self, profissional):
        for clinica in self.clinicas:
            if any(p.cpf == profissional.cpf for p in clinica.profissionais):
                clinica.remover_profissional(profissional)
                self.__clinica_dao.update(clinica)

    @property
    def clinicas(self):
        return self.__clinica_dao.get_all()

    def buscar_por_nome(self, nome: str) -> Clinica:
        clinica = self.__clinica_dao.get(nome)
        if clinica is None:
            raise ObjetoNaoEncontradoException("Clínica não encontrada.")
        return clinica

    def __valida_horario(self, abertura, fechamento):
        if abertura >= fechamento:
            raise ValorInvalidoException(
                "O horário de abertura deve ser anterior ao de fechamento.")

    def __dados(self, clinica: Clinica) -> dict:
        return {"nome": clinica.nome, "cidade": clinica.cidade,
                "descricao": clinica.descricao,
                "hora_abertura": clinica.hora_abertura,
                "hora_fechamento": clinica.hora_fechamento,
                "profissionais": [p.nome for p in clinica.profissionais]}

    def incluir(self):
        dados = self.__tela.pega_dados_clinica()
        if dados is None:
            return
        if self.__clinica_dao.get(dados["nome"]) is not None:
            raise ValorInvalidoException("Já existe uma clínica com este nome.")
        self.__valida_horario(dados["hora_abertura"], dados["hora_fechamento"])
        clinica = Clinica(dados["nome"], dados["cidade"], dados["descricao"],
                          dados["hora_abertura"], dados["hora_fechamento"])
        self.__clinica_dao.add(clinica)
        self.__tela.mostra_mensagem("Clínica incluída com sucesso.")

    def alterar(self, nome: str):
        clinica = self.buscar_por_nome(nome)
        dados = self.__tela.pega_dados_clinica(self.__dados(clinica))
        if dados is None:
            return
        self.__valida_horario(dados["hora_abertura"], dados["hora_fechamento"])
        clinica.cidade = dados["cidade"]
        clinica.descricao = dados["descricao"]
        clinica.hora_abertura = dados["hora_abertura"]
        clinica.hora_fechamento = dados["hora_fechamento"]
        self.__clinica_dao.update(clinica)
        self.__tela.mostra_mensagem("Clínica alterada com sucesso.")

    def excluir(self, nome: str):
        clinica = self.buscar_por_nome(nome)
        if self.__controlador_atendimento.clinica_possui_atendimento(clinica):
            raise ObjetoEmUsoException(
                "Não é possível excluir: a clínica possui atendimentos registrados.")
        if not self.__tela.confirma(f"Excluir a clínica {clinica.nome}?"):
            return
        self.__clinica_dao.remove(nome)
        self.__tela.mostra_mensagem("Clínica excluída com sucesso.")

    def vincular_profissional(self, nome: str):
        clinica = self.buscar_por_nome(nome)
        vinculados = [p.cpf for p in clinica.profissionais]
        disponiveis = [(p.cpf, p.nome) for p in self.__controlador_profissional.profissionais
                       if p.cpf not in vinculados]
        if not disponiveis:
            raise ObjetoNaoEncontradoException(
                "Não há profissionais disponíveis para vincular.")
        cpf = self.__tela.seleciona_profissional(
            f"Vincular profissional à {clinica.nome}", disponiveis)
        if cpf is None:
            return
        clinica.adicionar_profissional(self.__controlador_profissional.buscar_por_cpf(cpf))
        self.__clinica_dao.update(clinica)
        self.__tela.mostra_mensagem("Profissional vinculado à clínica.")

    def desvincular_profissional(self, nome: str):
        clinica = self.buscar_por_nome(nome)
        if not clinica.profissionais:
            raise ObjetoNaoEncontradoException("A clínica não tem profissionais vinculados.")
        cpf = self.__tela.seleciona_profissional(
            f"Desvincular profissional da {clinica.nome}",
            [(p.cpf, p.nome) for p in clinica.profissionais])
        if cpf is None:
            return
        clinica.remover_profissional(self.__controlador_profissional.buscar_por_cpf(cpf))
        self.__clinica_dao.update(clinica)
        self.__tela.mostra_mensagem("Profissional desvinculado da clínica.")

    def abre_tela(self):
        opcoes = {2: self.alterar, 3: self.excluir,
                  4: self.vincular_profissional, 5: self.desvincular_profissional}
        while True:
            opcao, nome = self.__tela.tela_opcoes([self.__dados(c) for c in self.clinicas])
            if opcao == 0:
                return
            try:
                if opcao == 1:
                    self.incluir()
                else:
                    opcoes[opcao](nome)
            except SistemaException as e:
                self.__tela.mostra_mensagem(str(e))
