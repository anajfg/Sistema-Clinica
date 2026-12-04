from daos.dao import DAO
from models.profissional_saude import ProfissionalSaude


class ProfissionalDAO(DAO):
    def __init__(self):
        super().__init__("profissionais.pkl")

    def add(self, profissional: ProfissionalSaude):
        if isinstance(profissional, ProfissionalSaude):
            super().add(profissional.cpf, profissional)

    def update(self, profissional: ProfissionalSaude):
        if isinstance(profissional, ProfissionalSaude):
            super().update(profissional.cpf, profissional)

    def get(self, key: str):
        if isinstance(key, str):
            return super().get(key)
        return None

    def remove(self, key: str):
        if isinstance(key, str):
            super().remove(key)
