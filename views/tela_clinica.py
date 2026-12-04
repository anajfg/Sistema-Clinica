from views.tela_abstrata import TelaAbstrata


class TelaClinica(TelaAbstrata):
    def tela_opcoes(self, clinicas: list) -> tuple:
        cabecalhos = ["Nome", "Cidade", "Descrição", "Funcionamento", "Profissionais"]
        linhas = [[c["nome"], c["cidade"], c["descricao"],
                   f"{self.formata_hora(c['hora_abertura'])} às "
                   f"{self.formata_hora(c['hora_fechamento'])}",
                   ", ".join(c["profissionais"]) or "nenhum"] for c in clinicas]
        chaves = [c["nome"] for c in clinicas]
        return self.abre_lista("Clínicas", cabecalhos, linhas, chaves,
                               {1: "Incluir", 2: "Alterar", 3: "Excluir",
                                4: "Vincular profissional", 5: "Desvincular profissional"},
                               precisa_selecao=(2, 3, 4, 5))

    def pega_dados_clinica(self, clinica: dict = None):
        alterando = clinica is not None
        clinica = clinica or {}
        campos = [
            self.campo("Nome:", "nome", clinica.get("nome", ""), desabilitado=alterando),
            self.campo("Cidade:", "cidade", clinica.get("cidade", "")),
            self.campo("Descrição:", "descricao", clinica.get("descricao", "")),
            self.campo("Abertura (hh:mm):", "hora_abertura",
                       self.formata_hora(clinica.get("hora_abertura"))),
            self.campo("Fechamento (hh:mm):", "hora_fechamento",
                       self.formata_hora(clinica.get("hora_fechamento"))),
        ]

        def converte(valores):
            return {
                "nome": self.le_texto(valores["nome"], "Nome"),
                "cidade": self.le_texto(valores["cidade"], "Cidade"),
                "descricao": self.le_texto(valores["descricao"], "Descrição"),
                "hora_abertura": self.le_hora(valores["hora_abertura"],
                                              "Hora de abertura"),
                "hora_fechamento": self.le_hora(valores["hora_fechamento"],
                                                "Hora de fechamento"),
            }

        titulo = "Alterar clínica" if alterando else "Nova clínica"
        return self.abre_formulario(titulo, campos, converte)

    def seleciona_profissional(self, titulo: str, profissionais: list):
        """profissionais = [(cpf, nome)]. Retorna o CPF escolhido ou None."""
        rotulos = {f"{nome} ({self.formata_cpf(cpf)})": cpf for cpf, nome in profissionais}
        campos = [self.campo_combo("Profissional:", "profissional", list(rotulos))]

        def converte(valores):
            return rotulos[self.le_opcao(valores["profissional"], "Profissional")]

        return self.abre_formulario(titulo, campos, converte)