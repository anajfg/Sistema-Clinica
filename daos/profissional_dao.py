from daos.dao import DAO
from models.tipo_atendimento import TipoAtendimento


class TipoAtendimentoDAO(DAO):
    def __init__(self):
        super().__init__("tipos_atendimento.pkl")

    def add(self, tipo: TipoAtendimento):
        if isinstance(tipo, TipoAtendimento):
            super().add(tipo.codigo, tipo)

    def update(self, tipo: TipoAtendimento):
        if isinstance(tipo, TipoAtendimento):
            super().update(tipo.codigo, tipo)

    def get(self, key: int):
        if isinstance(key, int):
            return super().get(key)
        return None

    def remove(self, key: int):
        if isinstance(key, int):
            super().remove(key)
