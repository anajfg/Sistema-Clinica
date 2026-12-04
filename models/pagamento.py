from abc import ABC, abstractmethod
from datetime import date


class Pagamento(ABC):
    def __init__(self, codigo: int, data: date, valor_pago: float):
        self.__codigo = codigo
        self.__data = data
        self.__valor_pago = valor_pago

    @property
    def codigo(self):
        return self.__codigo

    @codigo.setter
    def codigo(self, codigo: int):
        self.__codigo = codigo

    @property
    def data(self):
        return self.__data

    @data.setter
    def data(self, data: date):
        self.__data = data

    @property
    def valor_pago(self):
        return self.__valor_pago

    @valor_pago.setter
    def valor_pago(self, valor_pago: float):
        self.__valor_pago = valor_pago

    @abstractmethod
    def modalidade(self) -> str:
        pass

    @abstractmethod
    def detalhes(self) -> str:
        pass