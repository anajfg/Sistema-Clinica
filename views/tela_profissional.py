from views.tela_abstrata import TelaAbstrata


class TelaProfissional(TelaAbstrata):
    def tela_opcoes(self, profissionais: list) -> tuple:
        cabecalhos = ["CPF", "Nome", "Celular", "Especialidade", "Registro"]
        linhas = [[self.formata_cpf(p["cpf"]), p["nome"], p["celular"],
                   p["especialidade"], p["registro_profissional"]] for p in profissionais]
        chaves = [p["cpf"] for p in profissionais]
        return self.abre_lista("Profissionais de saúde", cabecalhos, linhas, chaves,
                               {1: "Incluir", 2: "Alterar", 3: "Excluir"},
                               precisa_selecao=(2, 3))

    def pega_dados_profissional(self, profissional: dict = None):
        alterando = profissional is not None
        profissional = profissional or {}
        campos = [
            self.campo("CPF:", "cpf", profissional.get("cpf", ""), desabilitado=alterando),
            self.campo("Nome:", "nome", profissional.get("nome", "")),
            self.campo("Celular:", "celular", profissional.get("celular", "")),
            self.campo("Especialidade:", "especialidade",
                       profissional.get("especialidade", "")),
            self.campo("Registro profissional:", "registro_profissional",
                       profissional.get("registro_profissional", "")),
        ]

        def converte(valores):
            return {
                "cpf": self.le_cpf(valores["cpf"]),
                "nome": self.le_texto(valores["nome"], "Nome"),
                "celular": self.le_texto(valores["celular"], "Celular"),
                "especialidade": self.le_texto(valores["especialidade"], "Especialidade"),
                "registro_profissional": self.le_texto(valores["registro_profissional"],
                                                       "Registro profissional"),
            }

        titulo = "Alterar profissional" if alterando else "Novo profissional"
        return self.abre_formulario(titulo, campos, converte)