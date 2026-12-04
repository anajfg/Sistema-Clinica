from daos.dao import DAO
from models.paciente import Paciente


class PacienteDAO(DAO):
    def __init__(self):
        super().__init__("pacientes.pkl")

    def add(self, paciente: Paciente):
        if isinstance(paciente, Paciente):
            super().add(paciente.cpf, paciente)

    def update(self, paciente: Paciente):
        if isinstance(paciente, Paciente):
            super().update(paciente.cpf, paciente)

    def get(self, key: str):
        if isinstance(key, str):
            return super().get(key)
        return None

    def remove(self, key: str):
        if isinstance(key, str):
            super().remove(key)
