from datetime import date

from models.pagamento import Pagamento


class Pix(Pagamento):
    def __init__(self, codigo: int, data: date, valor_pago: float, cpf_pagador: str):
        super().__init__(codigo, data, valor_pago)
        self.__cpf_pagador = cpf_pagador

    @property
    def cpf_pagador(self):
        return self.__cpf_pagador

    @cpf_pagador.setter
    def cpf_pagador(self, cpf_pagador: str):
        self.__cpf_pagador = cpf_pagador

    def modalidade(self) -> str:
        return "PIX"

    def detalhes(self) -> str:
        return f"CPF do pagador: {self.cpf_pagador}"