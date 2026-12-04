from abc import ABC
from datetime import date, datetime, time

import FreeSimpleGUI as sg

from exception.valor_invalido_exception import ValorInvalidoException

sg.theme("LightGrey1")
sg.set_options(font=("Helvetica", 11))
FONTE_TITULO = ("Helvetica", 15, "bold")
TITULO_JANELA = "Sistema de Clínicas"


class TelaAbstrata(ABC):
    # ------------------------------------------------------------ mensagens
    def mostra_mensagem(self, mensagem: str):
        sg.popup(mensagem, title=TITULO_JANELA)

    def confirma(self, mensagem: str) -> bool:
        return sg.popup_yes_no(mensagem, title="Confirmar") == "Yes"

    # ------------------------------------------------------------ menus
    def abre_menu(self, titulo: str, opcoes: dict, texto_voltar: str = "Voltar") -> int:
        """Mostra um botão para cada opção. Retorna o número da opção (0 = voltar)."""
        layout = [[sg.Text(titulo, font=FONTE_TITULO, pad=(10, 15))]]
        for numero, texto in opcoes.items():
            layout.append([sg.Button(texto, key=numero, size=(38, 1))])
        layout.append([sg.Button(texto_voltar, key=0, size=(38, 1), pad=(5, (15, 10)))])
        janela = sg.Window(TITULO_JANELA, layout, element_justification="c")
        evento, _ = janela.read()
        janela.close()
        return 0 if evento in (None, sg.WIN_CLOSED) else evento

    # ------------------------------------------------------------ listagem
    def abre_lista(self, titulo: str, cabecalhos: list, linhas: list, chaves: list,
                   botoes: dict, precisa_selecao: tuple = ()) -> tuple:
        """Mostra os registros em uma tabela com botões de ação.

        Retorna (opcao, chave do registro selecionado ou None). Opção 0 = voltar.
        """
        tabela = sg.Table(values=linhas, headings=cabecalhos, key="-TABELA-",
                          auto_size_columns=False,
                          col_widths=self.__larguras(cabecalhos, linhas),
                          justification="left",
                          num_rows=min(max(len(linhas), 8), 15),
                          select_mode=sg.TABLE_SELECT_MODE_BROWSE,
                          expand_x=True, expand_y=True)
        if not linhas:
            tabela = sg.Text("Nenhum registro cadastrado.", pad=(10, 30))
        layout = [[sg.Text(titulo, font=FONTE_TITULO, pad=(5, 10))],
                  [tabela],
                  [sg.Button(texto, key=numero) for numero, texto in botoes.items()]
                  + [sg.Push(), sg.Button("Voltar", key=0)]]
        janela = sg.Window(TITULO_JANELA, layout, resizable=True, finalize=True)
        while True:
            evento, valores = janela.read()
            if evento in (None, sg.WIN_CLOSED, 0):
                janela.close()
                return 0, None
            selecionadas = valores.get("-TABELA-") or []
            chave = chaves[selecionadas[0]] if selecionadas else None
            if evento in precisa_selecao and chave is None:
                sg.popup("Selecione um registro na tabela primeiro.", title=TITULO_JANELA)
                continue
            janela.close()
            return evento, chave

    def mostra_tabela(self, titulo: str, secoes: list):
        """Janela só de leitura. secoes = [(subtitulo, cabecalhos, linhas), ...]"""
        layout = [[sg.Text(titulo, font=FONTE_TITULO, pad=(5, 10))]]
        for subtitulo, cabecalhos, linhas in secoes:
            if subtitulo:
                layout.append([sg.Text(subtitulo, font=("Helvetica", 12, "bold"))])
            layout.append([sg.Table(values=linhas, headings=cabecalhos,
                                    auto_size_columns=False,
                                    col_widths=self.__larguras(cabecalhos, linhas),
                                    justification="left",
                                    num_rows=min(max(len(linhas), 3), 12),
                                    expand_x=True)])
        layout.append([sg.Push(), sg.Button("Fechar")])
        janela = sg.Window(TITULO_JANELA, layout, resizable=True)
        janela.read()
        janela.close()

    def __larguras(self, cabecalhos: list, linhas: list) -> list:
        """Largura de cada coluna = maior texto da coluna (cabeçalho ou dado)."""
        return [max([len(str(cabecalho))] + [len(str(linha[i])) for linha in linhas]) + 2
                for i, cabecalho in enumerate(cabecalhos)]

    # ------------------------------------------------------------ formulários
    def campo(self, rotulo: str, chave: str, valor="", desabilitado: bool = False) -> list:
        return [sg.Text(rotulo, size=(24, 1)),
                sg.Input(valor, key=chave, size=(32, 1), disabled=desabilitado)]

    def campo_combo(self, rotulo: str, chave: str, opcoes: list, valor="",
                    desabilitado: bool = False) -> list:
        return [sg.Text(rotulo, size=(24, 1)),
                sg.Combo(opcoes, default_value=valor, key=chave, size=(30, 1),
                         readonly=True, disabled=desabilitado)]

    def abre_formulario(self, titulo: str, campos: list, converte, ao_evento=None):
        """Abre um formulário e só fecha quando os dados forem válidos.

        converte: função que recebe os valores da janela e devolve um dict,
        lançando ValorInvalidoException se algum campo estiver errado.
        Retorna o dict convertido, ou None se o usuário cancelar.
        """
        layout = [[sg.Text(titulo, font=FONTE_TITULO, pad=(5, 10))]] + campos
        layout.append([sg.Push(), sg.Button("Confirmar", bind_return_key=True),
                       sg.Button("Cancelar")])
        janela = sg.Window(TITULO_JANELA, layout, finalize=True)
        while True:
            evento, valores = janela.read()
            if evento in (None, sg.WIN_CLOSED, "Cancelar"):
                janela.close()
                return None
            if evento != "Confirmar":
                if ao_evento:
                    ao_evento(janela, evento, valores)
                continue
            try:
                dados = converte(valores)
            except ValorInvalidoException as e:
                sg.popup(str(e), title="Dados inválidos")
                continue
            janela.close()
            return dados

    # ------------------------------------------------------------ conversões
    # Cada método recebe o texto digitado e devolve o valor já convertido,
    # ou lança ValorInvalidoException com uma mensagem para o usuário.
    def le_texto(self, valor: str, campo: str) -> str:
        texto = (valor or "").strip()
        if not texto:
            raise ValorInvalidoException(f"O campo \"{campo}\" não pode ficar vazio.")
        return texto

    def le_opcao(self, valor: str, campo: str) -> str:
        if not valor:
            raise ValorInvalidoException(f"Escolha uma opção em \"{campo}\".")
        return valor

    def le_inteiro(self, valor: str, campo: str) -> int:
        try:
            return int(valor)
        except (TypeError, ValueError):
            raise ValorInvalidoException(f"\"{campo}\" deve ser um número inteiro.")

    def le_decimal_positivo(self, valor: str, campo: str) -> float:
        try:
            numero = float((valor or "").replace(",", "."))
        except ValueError:
            raise ValorInvalidoException(f"\"{campo}\" deve ser um número (ex.: 150,50).")
        if numero <= 0:
            raise ValorInvalidoException(f"\"{campo}\" deve ser maior que zero.")
        return numero

    def le_data(self, valor: str, campo: str) -> date:
        try:
            return datetime.strptime((valor or "").strip(), "%d/%m/%Y").date()
        except ValueError:
            raise ValorInvalidoException(f"\"{campo}\" inválida. Use o formato dd/mm/aaaa.")

    def le_hora(self, valor: str, campo: str) -> time:
        try:
            return datetime.strptime((valor or "").strip(), "%H:%M").time()
        except ValueError:
            raise ValorInvalidoException(f"\"{campo}\" inválida. Use o formato hh:mm.")

    def le_cpf(self, valor: str, campo: str = "CPF") -> str:
        cpf = (valor or "").replace(".", "").replace("-", "").strip()
        if not (cpf.isdigit() and len(cpf) == 11):
            raise ValorInvalidoException(f"\"{campo}\" inválido. Digite os 11 números.")
        return cpf

    # ------------------------------------------------------------ formatação
    def formata_data(self, data: date) -> str:
        return data.strftime("%d/%m/%Y") if data else ""

    def formata_hora(self, hora: time) -> str:
        return hora.strftime("%H:%M") if hora else ""

    def formata_valor(self, valor: float) -> str:
        return f"R$ {valor:.2f}".replace(".", ",")

    def formata_cpf(self, cpf: str) -> str:
        return f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]}" if len(cpf) == 11 else cpf