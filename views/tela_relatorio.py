from views.tela_abstrata import TelaAbstrata


class TelaRelatorio(TelaAbstrata):
    def tela_opcoes(self) -> int:
        return self.abre_menu("Relatórios", {
            1: "Clínicas com mais atendimentos",
            2: "Atendimentos mais caros e mais baratos",
            3: "Procedimentos mais realizados",
            4: "Procedimentos mais caros e mais baratos",
        })

    def mostra_clinicas_por_atendimentos(self, ranking: list):
        """ranking = [{"nome", "cidade", "quantidade"}] já ordenado."""
        linhas = [[f"{posicao}º", c["nome"], c["cidade"], c["quantidade"]]
                  for posicao, c in enumerate(ranking, start=1)]
        self.mostra_tabela("Clínicas com maior número de atendimentos",
                           [("", ["Posição", "Clínica", "Cidade", "Atendimentos"], linhas)])

    def mostra_atendimentos_extremos(self, mais_caros: list, mais_baratos: list):
        cabecalhos = ["Código", "Clínica", "Paciente", "Data", "Valor"]

        def linhas(atendimentos):
            return [[a["codigo"], a["clinica"], a["paciente"], self.formata_data(a["data"]),
                     self.formata_valor(a["valor"])] for a in atendimentos]

        self.mostra_tabela("Atendimentos mais caros e mais baratos", [
            ("Mais caro(s)", cabecalhos, linhas(mais_caros)),
            ("Mais barato(s)", cabecalhos, linhas(mais_baratos)),
        ])

    def mostra_procedimentos_populares(self, ranking: list):
        """ranking = [(descricao, quantidade)] já ordenado."""
        linhas = [[f"{posicao}º", descricao, quantidade]
                  for posicao, (descricao, quantidade) in enumerate(ranking, start=1)]
        self.mostra_tabela("Procedimentos mais realizados",
                           [("", ["Posição", "Procedimento", "Vezes"], linhas)])

    def mostra_procedimentos_extremos(self, mais_caros: list, mais_baratos: list):
        cabecalhos = ["Procedimento", "Atendimento", "Responsável", "Custo"]

        def linhas(procedimentos):
            return [[p["descricao"], p["atendimento"], p["profissional"],
                     self.formata_valor(p["custo"])] for p in procedimentos]

        self.mostra_tabela("Procedimentos mais caros e mais baratos", [
            ("Mais caro(s)", cabecalhos, linhas(mais_caros)),
            ("Mais barato(s)", cabecalhos, linhas(mais_baratos)),
        ])