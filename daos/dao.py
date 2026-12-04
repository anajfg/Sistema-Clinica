import os
import pickle
from abc import ABC, abstractmethod

# Pasta onde ficam os arquivos .pkl (ao lado da pasta do projeto, em "dados/")
PASTA_DADOS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dados")


class DAO(ABC):
    @abstractmethod
    def __init__(self, datasource: str = ""):
        os.makedirs(PASTA_DADOS, exist_ok=True)
        self.__datasource = os.path.join(PASTA_DADOS, datasource)
        self.__cache = {}
        try:
            self.__load()
        except FileNotFoundError:
            self.__dump()

    def __dump(self):
        with open(self.__datasource, "wb") as arquivo:
            pickle.dump(self.__cache, arquivo)

    def __load(self):
        with open(self.__datasource, "rb") as arquivo:
            self.__cache = pickle.load(arquivo)

    # Os métodos abaixo são usados pelas subclasses, que conferem o tipo do objeto
    # e escolhem a chave antes de chamar o super().
    def add(self, key, obj):
        self.__cache[key] = obj
        self.__dump()

    def update(self, key, obj):
        if key in self.__cache:
            self.__cache[key] = obj
            self.__dump()

    def get(self, key):
        return self.__cache.get(key)

    def remove(self, key):
        if key in self.__cache:
            self.__cache.pop(key)
            self.__dump()

    def get_all(self):
        return list(self.__cache.values())
