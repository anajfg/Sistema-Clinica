# Sistema de Clínicas (DSO - Trabalho 2)

Sistema orientado a objetos em Python, em camadas MVC, com interface gráfica
(FreeSimpleGUI) e persistência em arquivo usando o padrão DAO.

## Como executar

```
pip install -r requirements.txt
python main.py
```

Os dados ficam na pasta `dados/` (um arquivo `.pkl` por DAO), criada automaticamente
na primeira execução. Para começar do zero, basta apagar essa pasta.

## Organização

- `models/` – entidades (Pessoa, Paciente, ProfissionalSaude, Clinica, TipoAtendimento,
  Atendimento, Procedimento, Pagamento abstrata + Dinheiro, Pix e Cartao)
- `views/` – telas em FreeSimpleGUI (TelaAbstrata tem as janelas genéricas)
- `controllers/` – regras de negócio; o ControladorSistema cria e liga todos os outros
- `daos/` – DAO abstrato (pickle + cache) e um DAO por entidade cadastrada
- `exception/` – exceções do sistema
- `diagramas/` – diagramas de classes (modelo e MVC/DAO), em PNG e draw.io

Procedimentos e pagamentos fazem parte do atendimento (composição), então são
gravados junto com ele pelo AtendimentoDAO.
