from views.tela_abstrata import TelaAbstrata


class TelaPaciente(TelaAbstrata):
    def tela_opcoes(self, pacientes: list) -> tuple:
        cabecalhos = ["CPF", "Nome", "Celular", "Nascimento"]
        linhas = [[self.formata_cpf(p["cpf"]), p["nome"], p["celular"],
                   self.formata_data(p["data_nascimento"])] for p in pacientes]
        chaves = [p["cpf"] for p in pacientes]
        return self.abre_lista("Pacientes", cabecalhos, linhas, chaves,
                               {1: "Incluir", 2: "Alterar", 3: "Excluir"},
                               precisa_selecao=(2, 3))

    def pega_dados_paciente(self, paciente: dict = None):
        """Sem argumento: formulário de inclusão. Com um dict: formulário de alteração."""
        alterando = paciente is not None
        paciente = paciente or {}
        campos = [
            self.campo("CPF:", "cpf", paciente.get("cpf", ""), desabilitado=alterando),
            self.campo("Nome:", "nome", paciente.get("nome", "")),
            self.campo("Celular:", "celular", paciente.get("celular", "")),
            self.campo("Nascimento (dd/mm/aaaa):", "data_nascimento",
                       self.formata_data(paciente.get("data_nascimento"))),
        ]

        def converte(valores):
            return {
                "cpf": self.le_cpf(valores["cpf"]),
                "nome": self.le_texto(valores["nome"], "Nome"),
                "celular": self.le_texto(valores["celular"], "Celular"),
                "data_nascimento": self.le_data(valores["data_nascimento"],
                                                "Data de nascimento"),
            }

        titulo = "Alterar paciente" if alterando else "Novo paciente"
        return self.abre_formulario(titulo, campos, converte)