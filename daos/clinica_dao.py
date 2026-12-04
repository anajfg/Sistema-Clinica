from daos.dao import DAO
from models.clinica import Clinica


class ClinicaDAO(DAO):
    def __init__(self):
        super().__init__("clinicas.pkl")

    def add(self, clinica: Clinica):
        if isinstance(clinica, Clinica):
            super().add(clinica.nome.lower(), clinica)

    def update(self, clinica: Clinica):
        if isinstance(clinica, Clinica):
            super().update(clinica.nome.lower(), clinica)

    def get(self, key: str):
        if isinstance(key, str):
            return super().get(key.lower())
        return None

    def remove(self, key: str):
        if isinstance(key, str):
            super().remove(key.lower())
