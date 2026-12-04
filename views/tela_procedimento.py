from views.tela_abstrata import TelaAbstrata


class TelaProcedimento(TelaAbstrata):
    def tela_opcoes(self, procedimentos: list) -> tuple:
        cabecalhos = ["Código", "Atendimento", "Paciente", "Descrição", "Custo",
                      "Responsável"]
        linhas = [[p["codigo"], p["atendimento"], p["paciente"], p["descricao"],
                   self.formata_valor(p["custo"]), p["profissional"]] for p in procedimentos]
        chaves = [p["codigo"] for p in procedimentos]
        return self.abre_lista("Procedimentos", cabecalhos, linhas, chaves,
                               {1: "Incluir", 2: "Alterar", 3: "Excluir"},
                               precisa_selecao=(2, 3))

    def pega_dados_procedimento(self, atendimentos: list, profissionais: list,
                                procedimento: dict = None):
        """atendimentos e profissionais = [(chave, texto)].
        procedimento = dict com os dados atuais (só na alteração)."""
        alterando = procedimento is not None
        procedimento = procedimento or {}
        mapa_atendimentos = {texto: chave for chave, texto in atendimentos}
        mapa_profissionais = {texto: chave for chave, texto in profissionais}
        texto_atendimento = next((t for c, t in atendimentos
                                  if c == procedimento.get("codigo_atendimento")), "")
        texto_profissional = next((t for c, t in profissionais
                                   if c == procedimento.get("cpf_profissional")), "")
        custo = procedimento.get("custo")
        campos = [
            self.campo_combo("Atendimento:", "atendimento", list(mapa_atendimentos),
                             texto_atendimento, desabilitado=alterando),
            self.campo("Descrição:", "descricao", procedimento.get("descricao", "")),
            self.campo("Custo (R$):", "custo",
                       f"{custo:.2f}".replace(".", ",") if custo else ""),
            self.campo_combo("Profissional responsável:", "profissional",
                             list(mapa_profissionais), texto_profissional),
        ]

        def converte(valores):
            return {
                "codigo_atendimento": mapa_atendimentos[
                    self.le_opcao(valores["atendimento"], "Atendimento")],
                "descricao": self.le_texto(valores["descricao"], "Descrição"),
                "custo": self.le_decimal_positivo(valores["custo"], "Custo"),
                "cpf_profissional": mapa_profissionais[
                    self.le_opcao(valores["profissional"], "Profissional responsável")],
            }

        titulo = "Alterar procedimento" if alterando else "Novo procedimento"
        return self.abre_formulario(titulo, campos, converte)