import FreeSimpleGUI as sg

from exception.valor_invalido_exception import ValorInvalidoException
from views.tela_abstrata import TelaAbstrata


class TelaPagamento(TelaAbstrata):
    BANDEIRAS = ["Visa", "Mastercard", "Elo", "American Express", "Hipercard"]

    def tela_opcoes(self, pagamentos: list) -> tuple:
        cabecalhos = ["Código", "Atendimento", "Paciente", "Data", "Valor pago",
                      "Modalidade", "Detalhes", "Restante"]
        linhas = [[p["codigo"], p["atendimento"], p["paciente"], self.formata_data(p["data"]),
                   self.formata_valor(p["valor_pago"]), p["modalidade"], p["detalhes"],
                   self.formata_valor(p["restante"])] for p in pagamentos]
        chaves = [p["codigo"] for p in pagamentos]
        return self.abre_lista("Pagamentos", cabecalhos, linhas, chaves,
                               {1: "Incluir", 2: "Alterar (data e valor)", 3: "Excluir"},
                               precisa_selecao=(2, 3))

    def le_numero_cartao(self, valor: str) -> str:
        numero = (valor or "").replace(" ", "")
        if not (numero.isdigit() and 13 <= len(numero) <= 19):
            raise ValorInvalidoException("Número do cartão inválido (13 a 19 dígitos).")
        return numero

    def pega_dados_pagamento(self, atendimentos: list):
        """atendimentos = [(codigo, texto)]. O campo "tipo" do dict devolvido diz
        qual subclasse de Pagamento o controlador deve criar."""
        mapa = {texto: codigo for codigo, texto in atendimentos}
        campos = [
            self.campo_combo("Atendimento:", "atendimento", list(mapa)),
            self.campo("Data (dd/mm/aaaa):", "data"),
            self.campo("Valor pago (R$):", "valor_pago"),
            [sg.Text("Modalidade:", size=(24, 1)),
             sg.Radio("Dinheiro", "modalidade", key="dinheiro", default=True,
                      enable_events=True),
             sg.Radio("PIX", "modalidade", key="pix", enable_events=True),
             sg.Radio("Cartão de crédito", "modalidade", key="cartao", enable_events=True)],
            self.campo("CPF do pagador (PIX):", "cpf_pagador", desabilitado=True),
            self.campo("Número do cartão:", "numero_cartao", desabilitado=True),
            self.campo_combo("Bandeira:", "bandeira", self.BANDEIRAS, desabilitado=True),
        ]

        def ao_evento(janela, evento, valores):
            # habilita só os campos da modalidade escolhida
            janela["cpf_pagador"].update(disabled=not valores["pix"])
            janela["numero_cartao"].update(disabled=not valores["cartao"])
            janela["bandeira"].update(disabled=not valores["cartao"])

        def converte(valores):
            dados = {
                "codigo_atendimento": mapa[self.le_opcao(valores["atendimento"],
                                                         "Atendimento")],
                "data": self.le_data(valores["data"], "Data do pagamento"),
                "valor_pago": self.le_decimal_positivo(valores["valor_pago"], "Valor pago"),
                "tipo": "dinheiro",
            }
            if valores["pix"]:
                dados["tipo"] = "pix"
                dados["cpf_pagador"] = self.le_cpf(valores["cpf_pagador"], "CPF do pagador")
            elif valores["cartao"]:
                dados["tipo"] = "cartao"
                dados["numero_cartao"] = self.le_numero_cartao(valores["numero_cartao"])
                dados["bandeira"] = self.le_opcao(valores["bandeira"], "Bandeira")
            return dados

        return self.abre_formulario("Novo pagamento", campos, converte, ao_evento)

    def pega_dados_alteracao(self, pagamento: dict):
        campos = [
            self.campo("Atendimento:", "atendimento", pagamento["atendimento"],
                       desabilitado=True),
            self.campo("Modalidade:", "modalidade", pagamento["modalidade"],
                       desabilitado=True),
            self.campo("Data (dd/mm/aaaa):", "data", self.formata_data(pagamento["data"])),
            self.campo("Valor pago (R$):", "valor_pago",
                       f"{pagamento['valor_pago']:.2f}".replace(".", ",")),
        ]

        def converte(valores):
            return {
                "data": self.le_data(valores["data"], "Data do pagamento"),
                "valor_pago": self.le_decimal_positivo(valores["valor_pago"], "Valor pago"),
            }

        return self.abre_formulario(f"Alterar pagamento {pagamento['codigo']}",
                                    campos, converte)