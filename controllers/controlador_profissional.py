from daos.tipo_atendimento_dao import TipoAtendimentoDAO
from exception.objeto_em_uso_exception import ObjetoEmUsoException
from exception.objeto_nao_encontrado_exception import ObjetoNaoEncontradoException
from exception.sistema_exception import SistemaException
from models.tipo_atendimento import TipoAtendimento
from views.tela_tipo_atendimento import TelaTipoAtendimento


class ControladorTipoAtendimento:
    def __init__(self):
        self.__tipo_dao = TipoAtendimentoDAO()
        self.__controlador_atendimento = None
        self.__tela = TelaTipoAtendimento()

    def vincula_atendimento(self, controlador_atendimento):
        self.__controlador_atendimento = controlador_atendimento

    @property
    def tipos(self):
        return self.__tipo_dao.get_all()

    def __proximo_codigo(self) -> int:
        return max((t.codigo for t in self.tipos), default=0) + 1

    def buscar_por_codigo(self, codigo: int) -> TipoAtendimento:
        tipo = self.__tipo_dao.get(codigo)
        if tipo is None:
            raise ObjetoNaoEncontradoException("Tipo de atendimento não encontrado.")
        return tipo

    def incluir(self):
        descricao = self.__tela.pega_descricao()
        if descricao is None:
            return
        tipo = TipoAtendimento(self.__proximo_codigo(), descricao)
        self.__tipo_dao.add(tipo)
        self.__tela.mostra_mensagem(f"Tipo incluído com sucesso. Código: {tipo.codigo}")

    def alterar(self, codigo: int):
        tipo = self.buscar_por_codigo(codigo)
        descricao = self.__tela.pega_descricao(tipo.descricao)
        if descricao is None:
            return
        tipo.descricao = descricao
        self.__tipo_dao.update(tipo)
        self.__tela.mostra_mensagem("Tipo alterado com sucesso.")

    def excluir(self, codigo: int):
        tipo = self.buscar_por_codigo(codigo)
        if self.__controlador_atendimento.tipo_possui_atendimento(tipo):
            raise ObjetoEmUsoException(
                "Não é possível excluir: o tipo está em uso em atendimentos.")
        if not self.__tela.confirma(f"Excluir o tipo \"{tipo.descricao}\"?"):
            return
        self.__tipo_dao.remove(codigo)
        self.__tela.mostra_mensagem("Tipo excluído com sucesso.")

    def abre_tela(self):
        while True:
            opcao, codigo = self.__tela.tela_opcoes(
                [{"codigo": t.codigo, "descricao": t.descricao} for t in self.tipos])
            if opcao == 0:
                return
            try:
                if opcao == 1:
                    self.incluir()
                elif opcao == 2:
                    self.alterar(codigo)
                elif opcao == 3:
                    self.excluir(codigo)
            except SistemaException as e:
                self.__tela.mostra_mensagem(str(e))
