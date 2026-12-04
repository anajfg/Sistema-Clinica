from daos.dao import DAO
from models.atendimento import Atendimento


class AtendimentoDAO(DAO):
    def __init__(self):
        super().__init__("atendimentos.pkl")

    def add(self, atendimento: Atendimento):
        if isinstance(atendimento, Atendimento):
            super().add(atendimento.codigo, atendimento)

    def update(self, atendimento: Atendimento):
        if isinstance(atendimento, Atendimento):
            super().update(atendimento.codigo, atendimento)

    def get(self, key: int):
        if isinstance(key, int):
            return super().get(key)
        return None

    def remove(self, key: int):
        if isinstance(key, int):
            super().remove(key)
