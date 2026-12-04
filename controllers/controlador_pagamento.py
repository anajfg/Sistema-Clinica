from daos.atendimento_dao import AtendimentoDAO
from exception.fora_do_horario_clinica_exception import ForaDoHorarioClinicaException
from exception.objeto_nao_encontrado_exception import ObjetoNaoEncontradoException
from exception.paciente_menor_de_idade_exception import PacienteMenorDeIdadeException
from exception.sistema_exception import SistemaException
from exception.valor_invalido_exception import ValorInvalidoException
from models.atendimento import Atendimento
from views.tela_atendimento import TelaAtendimento


class ControladorAtendimento:
    def __init__(self, controlador_clinica, controlador_paciente,
                 controlador_profissional, controlador_tipo_atendimento):
        self.__controlador_clinica = controlador_clinica
        self.__controlador_paciente = controlador_paciente
        self.__controlador_profissional = controlador_profissional
        self.__controlador_tipo = controlador_tipo_atendimento
        self.__atendimento_dao = AtendimentoDAO()
        self.__tela = TelaAtendimento()

    @property
    def atendimentos(self):
        return self.__atendimento_dao.get_all()

    def salvar(self, atendimento: Atendimento):
        """Grava no arquivo um atendimento que teve procedimentos ou pagamentos
        alterados (eles são parte do atendimento - composição)."""
        self.__atendimento_dao.update(atendimento)

    def reconecta_referencias(self):
        """Cada arquivo .pkl guarda sua própria cópia dos objetos. Ao abrir o
        sistema, troca as cópias salvas dentro dos atendimentos pelos objetos
        carregados pelos outros DAOs (mesma clínica, mesmo paciente etc.)."""
        for atendimento in self.atendimentos:
            try:
                atendimento.clinica = self.__controlador_clinica.buscar_por_nome(
                    atendimento.clinica.nome)
                atendimento.paciente = self.__controlador_paciente.buscar_por_cpf(
                    atendimento.paciente.cpf)
                atendimento.profissional = self.__controlador_profissional.buscar_por_cpf(
                    atendimento.profissional.cpf)
                atendimento.tipo_atendimento = self.__controlador_tipo.buscar_por_codigo(
                    atendimento.tipo_atendimento.codigo)
                for procedimento in atendimento.procedimentos:
                    procedimento.profissional = self.__controlador_profissional.buscar_por_cpf(
                        procedimento.profissional.cpf)
            except ObjetoNaoEncontradoException:
                pass

    def paciente_possui_atendimento(self, paciente) -> bool:
        return any(a.paciente.cpf == paciente.cpf for a in self.atendimentos)

    def clinica_possui_atendimento(self, clinica) -> bool:
        return any(a.clinica.nome.lower() == clinica.nome.lower() for a in self.atendimentos)

    def tipo_possui_atendimento(self, tipo) -> bool:
        return any(a.tipo_atendimento.codigo == tipo.codigo for a in self.atendimentos)

    def profissional_possui_vinculo(self, profissional) -> bool:
        for atendimento in self.atendimentos:
            if atendimento.profissional.cpf == profissional.cpf:
                return True
            if any(p.profissional.cpf == profissional.cpf for p in atendimento.procedimentos):
                return True
        return False

    def buscar_por_codigo(self, codigo: int) -> Atendimento:
        atendimento = self.__atendimento_dao.get(codigo)
        if atendimento is None:
            raise ObjetoNaoEncontradoException("Atendimento não encontrado.")
        return atendimento

    def opcoes_atendimento(self) -> list:
        """Lista (código, texto) usada nas telas de procedimento e pagamento."""
        return [(a.codigo, f"{a.codigo} - {a.paciente.nome} ({a.data.strftime('%d/%m/%Y')})")
                for a in self.atendimentos]

    def __proximo_codigo(self) -> int:
        return max((a.codigo for a in self.atendimentos), default=0) + 1

    def __valida_maioridade(self, paciente, data_atendimento):
        nasc = paciente.data_nascimento
        idade = (data_atendimento.year - nasc.year
                 - ((data_atendimento.month, data_atendimento.day) < (nasc.month, nasc.day)))
        if idade < 18:
            raise PacienteMenorDeIdadeException()

    def __valida_horario(self, clinica, hora_inicio, hora_fim):
        if hora_inicio >= hora_fim:
            raise ValorInvalidoException("A hora de início deve ser anterior à hora de fim.")
        if hora_inicio < clinica.hora_abertura or hora_fim > clinica.hora_fechamento:
            raise ForaDoHorarioClinicaException()

    def __dados(self, atendimento: Atendimento) -> dict:
        return {"codigo": atendimento.codigo, "data": atendimento.data,
                "hora_inicio": atendimento.hora_inicio, "hora_fim": atendimento.hora_fim,
                "clinica": atendimento.clinica.nome, "paciente": atendimento.paciente.nome,
                "profissional": atendimento.profissional.nome,
                "tipo": atendimento.tipo_atendimento.descricao,
                "valor": atendimento.valor,
                "pago": sum(p.valor_pago for p in atendimento.pagamentos),
                "restante": atendimento.calcular_valor_restante()}

    def incluir(self):
        opcoes = {
            "clinicas": [(c.nome, c.nome) for c in self.__controlador_clinica.clinicas],
            "pacientes": [(p.cpf, f"{p.nome} ({p.cpf})")
                          for p in self.__controlador_paciente.pacientes],
            "profissionais": [(p.cpf, f"{p.nome} ({p.especialidade})")
                              for p in self.__controlador_profissional.profissionais],
            "tipos": [(t.codigo, f"{t.codigo} - {t.descricao}")
                      for t in self.__controlador_tipo.tipos],
        }
        nomes = {"clinicas": "uma clínica", "pacientes": "um paciente",
                 "profissionais": "um profissional", "tipos": "um tipo de atendimento"}
        faltando = [nomes[chave] for chave, lista in opcoes.items() if not lista]
        if faltando:
            raise ObjetoNaoEncontradoException(
                "Antes de registrar um atendimento, cadastre: " + ", ".join(faltando) + ".")
        dados = self.__tela.pega_dados_atendimento(opcoes)
        if dados is None:
            return
        clinica = self.__controlador_clinica.buscar_por_nome(dados["nome_clinica"])
        paciente = self.__controlador_paciente.buscar_por_cpf(dados["cpf_paciente"])
        profissional = self.__controlador_profissional.buscar_por_cpf(dados["cpf_profissional"])
        tipo = self.__controlador_tipo.buscar_por_codigo(dados["codigo_tipo"])
        self.__valida_maioridade(paciente, dados["data"])
        self.__valida_horario(clinica, dados["hora_inicio"], dados["hora_fim"])
        atendimento = Atendimento(self.__proximo_codigo(), clinica, paciente,
                                  profissional, tipo, dados["data"],
                                  dados["hora_inicio"], dados["hora_fim"],
                                  dados["valor"])
        self.__atendimento_dao.add(atendimento)
        self.__tela.mostra_mensagem(
            f"Atendimento incluído com sucesso. Código: {atendimento.codigo}")

    def alterar(self, codigo: int):
        atendimento = self.buscar_por_codigo(codigo)
        dados = self.__tela.pega_dados_alteracao(self.__dados(atendimento))
        if dados is None:
            return
        self.__valida_maioridade(atendimento.paciente, dados["data"])
        self.__valida_horario(atendimento.clinica, dados["hora_inicio"], dados["hora_fim"])
        total_pago = sum(p.valor_pago for p in atendimento.pagamentos)
        if round(dados["valor"], 2) < round(total_pago, 2):
            raise ValorInvalidoException("O novo valor não pode ser menor que o total já pago.")
        if any(p.data > dados["data"] for p in atendimento.pagamentos):
            raise ValorInvalidoException("Existem pagamentos posteriores à nova data.")
        atendimento.data = dados["data"]
        atendimento.hora_inicio = dados["hora_inicio"]
        atendimento.hora_fim = dados["hora_fim"]
        atendimento.valor = dados["valor"]
        self.__atendimento_dao.update(atendimento)
        self.__tela.mostra_mensagem("Atendimento alterado com sucesso.")

    def excluir(self, codigo: int):
        atendimento = self.buscar_por_codigo(codigo)
        if not self.__tela.confirma(
                f"Excluir o atendimento {codigo}? Os procedimentos e pagamentos "
                f"dele também serão excluídos."):
            return
        self.__atendimento_dao.remove(codigo)
        self.__tela.mostra_mensagem("Atendimento excluído com sucesso.")

    def abre_tela(self):
        while True:
            opcao, codigo = self.__tela.tela_opcoes(
                [self.__dados(a) for a in self.atendimentos])
            if opcao == 0:
                return
            try:
                if opcao == 1:
                    self.incluir()
                elif opcao == 2:
                    self.alterar(codigo)
                elif opcao == 3:
                    self.excluir(codigo)
            except SistemaException as e:
                self.__tela.mostra_mensagem(str(e))
