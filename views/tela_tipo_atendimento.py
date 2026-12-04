from views.tela_abstrata import TelaAbstrata


class TelaTipoAtendimento(TelaAbstrata):
    def tela_opcoes(self, tipos: list) -> tuple:
        linhas = [[t["codigo"], t["descricao"]] for t in tipos]
        chaves = [t["codigo"] for t in tipos]
        return self.abre_lista("Tipos de atendimento", ["Código", "Descrição"],
                               linhas, chaves,
                               {1: "Incluir", 2: "Alterar", 3: "Excluir"},
                               precisa_selecao=(2, 3))

    def pega_descricao(self, descricao: str = ""):
        campos = [self.campo("Descrição (ex.: consulta):", "descricao", descricao)]

        def converte(valores):
            return self.le_texto(valores["descricao"], "Descrição")

        titulo = "Alterar tipo de atendimento" if descricao else "Novo tipo de atendimento"
        return self.abre_formulario(titulo, campos, converte)