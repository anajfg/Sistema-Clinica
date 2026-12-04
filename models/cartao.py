from datetime import date

from models.pagamento import Pagamento


class Cartao(Pagamento):
    def __init__(self, codigo: int, data: date, valor_pago: float,
                 numero_cartao: str, bandeira: str):
        super().__init__(codigo, data, valor_pago)
        self.__numero_cartao = numero_cartao
        self.__bandeira = bandeira

    @property
    def numero_cartao(self):
        return self.__numero_cartao

    @numero_cartao.setter
    def numero_cartao(self, numero_cartao: str):
        self.__numero_cartao = numero_cartao

    @property
    def bandeira(self):
        return self.__bandeira

    @bandeira.setter
    def bandeira(self, bandeira: str):
        self.__bandeira = bandeira

    def modalidade(self) -> str:
        return "Cartão de crédito"

    def detalhes(self) -> str:
        return f"Cartão final {self.numero_cartao[-4:]} ({self.bandeira})"