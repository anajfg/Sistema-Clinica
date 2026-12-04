from daos.paciente_dao import PacienteDAO
from exception.cpf_duplicado_exception import CpfDuplicadoException
from exception.objeto_em_uso_exception import ObjetoEmUsoException
from exception.objeto_nao_encontrado_exception import ObjetoNaoEncontradoException
from exception.sistema_exception import SistemaException
from models.paciente import Paciente
from views.tela_paciente import TelaPaciente


class ControladorPaciente:
    def __init__(self):
        self.__paciente_dao = PacienteDAO()
        self.__controlador_atendimento = None
        self.__tela = TelaPaciente()

    def vincula_atendimento(self, controlador_atendimento):
        self.__controlador_atendimento = controlador_atendimento

    @property
    def pacientes(self):
        return self.__paciente_dao.get_all()

    def buscar_por_cpf(self, cpf: str) -> Paciente:
        paciente = self.__paciente_dao.get(cpf)
        if paciente is None:
            raise ObjetoNaoEncontradoException("Paciente não encontrado.")
        return paciente

    def __dados(self, paciente: Paciente) -> dict:
        return {"cpf": paciente.cpf, "nome": paciente.nome,
                "celular": paciente.celular,
                "data_nascimento": paciente.data_nascimento}

    def incluir(self):
        dados = self.__tela.pega_dados_paciente()
        if dados is None:
            return
        if self.__paciente_dao.get(dados["cpf"]) is not None:
            raise CpfDuplicadoException()
        paciente = Paciente(dados["nome"], dados["celular"], dados["cpf"],
                            dados["data_nascimento"])
        self.__paciente_dao.add(paciente)
        self.__tela.mostra_mensagem("Paciente incluído com sucesso.")

    def alterar(self, cpf: str):
        paciente = self.buscar_por_cpf(cpf)
        dados = self.__tela.pega_dados_paciente(self.__dados(paciente))
        if dados is None:
            return
        paciente.nome = dados["nome"]
        paciente.celular = dados["celular"]
        paciente.data_nascimento = dados["data_nascimento"]
        self.__paciente_dao.update(paciente)
        self.__tela.mostra_mensagem("Paciente alterado com sucesso.")

    def excluir(self, cpf: str):
        paciente = self.buscar_por_cpf(cpf)
        if self.__controlador_atendimento.paciente_possui_atendimento(paciente):
            raise ObjetoEmUsoException(
                "Não é possível excluir: o paciente possui atendimentos registrados.")
        if not self.__tela.confirma(f"Excluir o paciente {paciente.nome}?"):
            return
        self.__paciente_dao.remove(cpf)
        self.__tela.mostra_mensagem("Paciente excluído com sucesso.")

    def abre_tela(self):
        while True:
            opcao, cpf = self.__tela.tela_opcoes(
                [self.__dados(p) for p in self.pacientes])
            if opcao == 0:
                return
            try:
                if opcao == 1:
                    self.incluir()
                elif opcao == 2:
                    self.alterar(cpf)
                elif opcao == 3:
                    self.excluir(cpf)
            except SistemaException as e:
                self.__tela.mostra_mensagem(str(e))
