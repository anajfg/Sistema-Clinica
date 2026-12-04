from exception.objeto_nao_encontrado_exception import ObjetoNaoEncontradoException
from exception.pagamento_apos_data_exception import PagamentoAposDataException
from exception.sistema_exception import SistemaException
from exception.valor_invalido_exception import ValorInvalidoException
from models.cartao import Cartao
from models.dinheiro import Dinheiro
from models.pix import Pix
from views.tela_pagamento import TelaPagamento


class ControladorPagamento:
    """Pagamentos fazem parte do Atendimento (composição), então são gravados
    no arquivo junto com ele, pelo AtendimentoDAO (via controlador_atendimento.salvar)."""

    def __init__(self, controlador_atendimento):
        self.__controlador_atendimento = controlador_atendimento
        self.__tela = TelaPagamento()

    def __todos(self) -> list:
        return [(atendimento, pagamento)
                for atendimento in self.__controlador_atendimento.atendimentos
                for pagamento in atendimento.pagamentos]

    def __proximo_codigo(self) -> int:
        return max((p.codigo for _, p in self.__todos()), default=0) + 1

    def __buscar(self, codigo: int):
        for atendimento, pagamento in self.__todos():
            if pagamento.codigo == codigo:
                return atendimento, pagamento
        raise ObjetoNaoEncontradoException("Pagamento não encontrado.")

    def __valida(self, atendimento, data, valor_pago, limite):
        if data > atendimento.data:
            raise PagamentoAposDataException()
        if round(valor_pago, 2) > round(limite, 2):
            raise ValorInvalidoException(
                f"O valor excede o restante do atendimento (R$ {limite:.2f}).")

    def __cria_pagamento(self, dados: dict):
        codigo = self.__proximo_codigo()
        if dados["tipo"] == "pix":
            return Pix(codigo, dados["data"], dados["valor_pago"], dados["cpf_pagador"])
        if dados["tipo"] == "cartao":
            return Cartao(codigo, dados["data"], dados["valor_pago"],
                          dados["numero_cartao"], dados["bandeira"])
        return Dinheiro(codigo, dados["data"], dados["valor_pago"])

    def __dados(self, atendimento, pagamento) -> dict:
        # modalidade() e detalhes() são polimórficos: cada subclasse responde do seu jeito
        return {"codigo": pagamento.codigo, "atendimento": atendimento.codigo,
                "paciente": atendimento.paciente.nome, "data": pagamento.data,
                "valor_pago": pagamento.valor_pago,
                "modalidade": pagamento.modalidade(), "detalhes": pagamento.detalhes(),
                "restante": atendimento.calcular_valor_restante()}

    def incluir(self):
        atendimentos = self.__controlador_atendimento.opcoes_atendimento()
        if not atendimentos:
            raise ObjetoNaoEncontradoException("Registre um atendimento primeiro.")
        dados = self.__tela.pega_dados_pagamento(atendimentos)
        if dados is None:
            return
        atendimento = self.__controlador_atendimento.buscar_por_codigo(
            dados["codigo_atendimento"])
        self.__valida(atendimento, dados["data"], dados["valor_pago"],
                      atendimento.calcular_valor_restante())
        pagamento = self.__cria_pagamento(dados)
        atendimento.adicionar_pagamento(pagamento)
        self.__controlador_atendimento.salvar(atendimento)
        self.__tela.mostra_mensagem(
            f"Pagamento registrado. Código: {pagamento.codigo} | "
            f"Restante: R$ {atendimento.calcular_valor_restante():.2f}")

    def alterar(self, codigo: int):
        atendimento, pagamento = self.__buscar(codigo)
        dados = self.__tela.pega_dados_alteracao(self.__dados(atendimento, pagamento))
        if dados is None:
            return
        limite = atendimento.calcular_valor_restante() + pagamento.valor_pago
        self.__valida(atendimento, dados["data"], dados["valor_pago"], limite)
        pagamento.data = dados["data"]
        pagamento.valor_pago = dados["valor_pago"]
        self.__controlador_atendimento.salvar(atendimento)
        self.__tela.mostra_mensagem("Pagamento alterado com sucesso.")

    def excluir(self, codigo: int):
        atendimento, pagamento = self.__buscar(codigo)
        if not self.__tela.confirma(f"Excluir o pagamento {codigo}?"):
            return
        atendimento.remover_pagamento(pagamento)
        self.__controlador_atendimento.salvar(atendimento)
        self.__tela.mostra_mensagem("Pagamento excluído com sucesso.")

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
