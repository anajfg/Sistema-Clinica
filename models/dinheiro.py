from models.pagamento import Pagamento


class Dinheiro(Pagamento):
    def modalidade(self) -> str:
        return "Dinheiro"

    def detalhes(self) -> str:
        return ""