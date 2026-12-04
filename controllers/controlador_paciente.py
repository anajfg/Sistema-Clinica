from exception.objeto_nao_encontrado_exception import ObjetoNaoEncontradoException
from exception.sistema_exception import SistemaException
from models.procedimento import Procedimento
from views.tela_procedimento import TelaProcedimento


class ControladorProcedimento:
    """Procedimentos fazem parte do Atendimento (composição), então são gravados
    no arquivo junto com ele, pelo AtendimentoDAO (via controlador_atendimento.salvar)."""

    def __init__(self, controlador_atendimento, controlador_profissional):
        self.__controlador_atendimento = controlador_atendimento
        self.__controlador_profissional = controlador_profissional
        self.__tela = TelaProcedimento()

    def __todos(self) -> list:
        return [(atendimento, procedimento)
                for atendimento in self.__controlador_atendimento.atendimentos
                for procedimento in atendimento.procedimentos]

    def __proximo_codigo(self) -> int:
        return max((p.codigo for _, p in self.__todos()), default=0) + 1

    def __buscar(self, codigo: int):
        for atendimento, procedimento in self.__todos():
            if procedimento.codigo == codigo:
                return atendimento, procedimento
        raise ObjetoNaoEncontradoException("Procedimento não encontrado.")

    def __opcoes_profissionais(self) -> list:
        profissionais = [(p.cpf, f"{p.nome} ({p.especialidade})")
                         for p in self.__controlador_profissional.profissionais]
        if not profissionais:
            raise ObjetoNaoEncontradoException("Cadastre um profissional primeiro.")
        return profissionais

    def __dados(self, atendimento, procedimento) -> dict:
        return {"codigo": procedimento.codigo, "atendimento": atendimento.codigo,
                "codigo_atendimento": atendimento.codigo,
                "paciente": atendimento.paciente.nome,
                "descricao": procedimento.descricao, "custo": procedimento.custo,
                "profissional": procedimento.profissional.nome,
                "cpf_profissional": procedimento.profissional.cpf}

    def incluir(self):
        atendimentos = self.__controlador_atendimento.opcoes_atendimento()
        if not atendimentos:
            raise ObjetoNaoEncontradoException("Registre um atendimento primeiro.")
        dados = self.__tela.pega_dados_procedimento(atendimentos,
                                                    self.__opcoes_profissionais())
        if dados is None:
            return
        atendimento = self.__controlador_atendimento.buscar_por_codigo(
            dados["codigo_atendimento"])
        profissional = self.__controlador_profissional.buscar_por_cpf(
            dados["cpf_profissional"])
        procedimento = Procedimento(self.__proximo_codigo(), dados["descricao"],
                                    dados["custo"], profissional)
        atendimento.adicionar_procedimento(procedimento)
        self.__controlador_atendimento.salvar(atendimento)
        self.__tela.mostra_mensagem(
            f"Procedimento incluído com sucesso. Código: {procedimento.codigo}")

    def alterar(self, codigo: int):
        atendimento, procedimento = self.__buscar(codigo)
        dados = self.__tela.pega_dados_procedimento(
            self.__controlador_atendimento.opcoes_atendimento(),
            self.__opcoes_profissionais(), self.__dados(atendimento, procedimento))
        if dados is None:
            return
        procedimento.descricao = dados["descricao"]
        procedimento.custo = dados["custo"]
        procedimento.profissional = self.__controlador_profissional.buscar_por_cpf(
            dados["cpf_profissional"])
        self.__controlador_atendimento.salvar(atendimento)
        self.__tela.mostra_mensagem("Procedimento alterado com sucesso.")

    def excluir(self, codigo: int):
        atendimento, procedimento = self.__buscar(codigo)
        if not self.__tela.confirma(f"Excluir o procedimento \"{procedimento.descricao}\"?"):
            return
        atendimento.remover_procedimento(procedimento)
        self.__controlador_atendimento.salvar(atendimento)
        self.__tela.mostra_mensagem("Procedimento excluído com sucesso.")

    def abre_tela(self):
        while True:
            opcao, codigo = self.__tela.tela_opcoes(
                [self.__dados(a, p) for a, p in self.__todos()])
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
