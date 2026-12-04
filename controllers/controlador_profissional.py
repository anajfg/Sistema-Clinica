from daos.profissional_dao import ProfissionalDAO
from exception.cpf_duplicado_exception import CpfDuplicadoException
from exception.objeto_em_uso_exception import ObjetoEmUsoException
from exception.objeto_nao_encontrado_exception import ObjetoNaoEncontradoException
from exception.sistema_exception import SistemaException
from models.profissional_saude import ProfissionalSaude
from views.tela_profissional import TelaProfissional


class ControladorProfissional:
    def __init__(self):
        self.__profissional_dao = ProfissionalDAO()
        self.__controlador_atendimento = None
        self.__controlador_clinica = None
        self.__tela = TelaProfissional()

    def vincula_controladores(self, controlador_atendimento, controlador_clinica):
        self.__controlador_atendimento = controlador_atendimento
        self.__controlador_clinica = controlador_clinica

    @property
    def profissionais(self):
        return self.__profissional_dao.get_all()

    def buscar_por_cpf(self, cpf: str) -> ProfissionalSaude:
        profissional = self.__profissional_dao.get(cpf)
        if profissional is None:
            raise ObjetoNaoEncontradoException("Profissional não encontrado.")
        return profissional

    def __dados(self, profissional: ProfissionalSaude) -> dict:
        return {"cpf": profissional.cpf, "nome": profissional.nome,
                "celular": profissional.celular,
                "especialidade": profissional.especialidade,
                "registro_profissional": profissional.registro_profissional}

    def incluir(self):
        dados = self.__tela.pega_dados_profissional()
        if dados is None:
            return
        if self.__profissional_dao.get(dados["cpf"]) is not None:
            raise CpfDuplicadoException()
        profissional = ProfissionalSaude(dados["nome"], dados["celular"], dados["cpf"],
                                         dados["especialidade"],
                                         dados["registro_profissional"])
        self.__profissional_dao.add(profissional)
        self.__tela.mostra_mensagem("Profissional incluído com sucesso.")

    def alterar(self, cpf: str):
        profissional = self.buscar_por_cpf(cpf)
        dados = self.__tela.pega_dados_profissional(self.__dados(profissional))
        if dados is None:
            return
        profissional.nome = dados["nome"]
        profissional.celular = dados["celular"]
        profissional.especialidade = dados["especialidade"]
        profissional.registro_profissional = dados["registro_profissional"]
        self.__profissional_dao.update(profissional)
        self.__tela.mostra_mensagem("Profissional alterado com sucesso.")

    def excluir(self, cpf: str):
        profissional = self.buscar_por_cpf(cpf)
        if self.__controlador_atendimento.profissional_possui_vinculo(profissional):
            raise ObjetoEmUsoException(
                "Não é possível excluir: o profissional possui atendimentos "
                "ou procedimentos registrados.")
        if not self.__tela.confirma(f"Excluir o profissional {profissional.nome}?"):
            return
        self.__controlador_clinica.desvincular_de_todas(profissional)
        self.__profissional_dao.remove(cpf)
        self.__tela.mostra_mensagem("Profissional excluído com sucesso.")

    def abre_tela(self):
        while True:
            opcao, cpf = self.__tela.tela_opcoes(
                [self.__dados(p) for p in self.profissionais])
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
