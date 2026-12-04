from views.tela_abstrata import TelaAbstrata


class TelaAtendimento(TelaAbstrata):
    def tela_opcoes(self, atendimentos: list) -> tuple:
        cabecalhos = ["Código", "Data", "Horário", "Clínica", "Paciente", "Profissional",
                      "Tipo", "Valor", "Pago", "Restante"]
        linhas = [[a["codigo"], self.formata_data(a["data"]),
                   f"{self.formata_hora(a['hora_inicio'])}-{self.formata_hora(a['hora_fim'])}",
                   a["clinica"], a["paciente"], a["profissional"], a["tipo"],
                   self.formata_valor(a["valor"]), self.formata_valor(a["pago"]),
                   self.formata_valor(a["restante"])] for a in atendimentos]
        chaves = [a["codigo"] for a in atendimentos]
        return self.abre_lista("Atendimentos", cabecalhos, linhas, chaves,
                               {1: "Incluir", 2: "Alterar", 3: "Excluir"},
                               precisa_selecao=(2, 3))

    def pega_dados_atendimento(self, opcoes: dict):
        """opcoes = {"clinicas": [(chave, texto)], "pacientes": [...],
                     "profissionais": [...], "tipos": [...]}"""
        mapas = {nome: {texto: chave for chave, texto in lista}
                 for nome, lista in opcoes.items()}
        campos = [
            self.campo_combo("Clínica:", "clinica", list(mapas["clinicas"])),
            self.campo_combo("Paciente:", "paciente", list(mapas["pacientes"])),
            self.campo_combo("Profissional:", "profissional", list(mapas["profissionais"])),
            self.campo_combo("Tipo de atendimento:", "tipo", list(mapas["tipos"])),
        ] + self.__campos_horario({})

        def converte(valores):
            dados = {
                "nome_clinica": mapas["clinicas"][self.le_opcao(valores["clinica"], "Clínica")],
                "cpf_paciente": mapas["pacientes"][self.le_opcao(valores["paciente"], "Paciente")],
                "cpf_profissional": mapas["profissionais"][
                    self.le_opcao(valores["profissional"], "Profissional")],
                "codigo_tipo": mapas["tipos"][self.le_opcao(valores["tipo"], "Tipo")],
            }
            dados.update(self.__converte_horario(valores))
            return dados

        return self.abre_formulario("Novo atendimento", campos, converte)

    def pega_dados_alteracao(self, atendimento: dict):
        """Na alteração só data, horário e valor podem mudar."""
        campos = [
            self.campo("Clínica:", "clinica", atendimento["clinica"], desabilitado=True),
            self.campo("Paciente:", "paciente", atendimento["paciente"], desabilitado=True),
            self.campo("Profissional:", "profissional", atendimento["profissional"],
                       desabilitado=True),
            self.campo("Tipo:", "tipo", atendimento["tipo"], desabilitado=True),
        ] + self.__campos_horario(atendimento)
        return self.abre_formulario(f"Alterar atendimento {atendimento['codigo']}",
                                    campos, self.__converte_horario)

    def __campos_horario(self, atendimento: dict) -> list:
        valor = atendimento.get("valor")
        return [
            self.campo("Data (dd/mm/aaaa):", "data", self.formata_data(atendimento.get("data"))),
            self.campo("Hora de início (hh:mm):", "hora_inicio",
                       self.formata_hora(atendimento.get("hora_inicio"))),
            self.campo("Hora de fim (hh:mm):", "hora_fim",
                       self.formata_hora(atendimento.get("hora_fim"))),
            self.campo("Valor (R$):", "valor", f"{valor:.2f}".replace(".", ",") if valor else ""),
        ]

    def __converte_horario(self, valores) -> dict:
        return {
            "data": self.le_data(valores["data"], "Data"),
            "hora_inicio": self.le_hora(valores["hora_inicio"], "Hora de início"),
            "hora_fim": self.le_hora(valores["hora_fim"], "Hora de fim"),
            "valor": self.le_decimal_positivo(valores["valor"], "Valor"),
        }