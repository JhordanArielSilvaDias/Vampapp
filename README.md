# 💰 Finanças | Controle Financeiro e Business Intelligence

![Python](https://img.shields.io/badge/Python-Desktop-3776AB?logo=python&logoColor=white) ![MySQL](https://img.shields.io/badge/MySQL-Banco%20de%20dados-4479A1?logo=mysql&logoColor=white) ![Power BI](https://img.shields.io/badge/Power%20BI-Relat%C3%B3rios-F2C811?logo=powerbi&logoColor=black)

Aplicação desktop de **controle financeiro pessoal**, desenvolvida com **Python e CustomTkinter**, com persistência em **MySQL** e utilização dos dados no **Power BI** para criação de relatórios. O projeto reúne cadastro e consulta de movimentações, organização por categorias, acompanhamento de saldo e análise visual das finanças.

> **Objetivo do projeto:** praticar o desenvolvimento de uma solução que conecta interface gráfica, regras de negócio, banco de dados relacional e análise de dados.

## 📑 Índice

- [Visão geral e arquitetura](#-visão-geral-e-arquitetura)
- [Interface e funcionalidades](#-interface-e-funcionalidades)
- [Banco de dados MySQL](#-banco-de-dados-mysql)
- [Relatórios no Power BI](#-relatórios-no-power-bi)
- [Tecnologias e habilidades praticadas](#-tecnologias-e-habilidades-praticadas)
- [Estrutura do projeto](#-estrutura-do-projeto)
- [Execução e configuração](#-execução-e-configuração)
- [Próximas melhorias](#-próximas-melhorias)
- [Autor](#-autor)

## 🔄 Visão geral e arquitetura

O fluxo principal é: **usuário → interface Python/CustomTkinter → operações e validações → MySQL → relatórios no Power BI**.

- A **interface** permite registrar, consultar e excluir movimentações.
- O **módulo de comandos** valida os dados e realiza consultas e operações financeiras.
- O **MySQL** mantém as tabelas de categorias e movimentações, relacionadas por chave estrangeira.
- O **Power BI** utiliza os dados financeiros para produzir indicadores e visualizações analíticas.

## 🖥️ Interface e funcionalidades

### 1. Dashboard: visão geral

![Dashboard do aplicativo, com saldo, entradas, saídas e últimas movimentações](Vampapp_imagens/dashboard.png)

A tela inicial reúne **saldo atual**, **total de entradas**, **total de saídas** e uma lista das **12 movimentações mais recentes**, com atalho para o extrato completo. Entradas e saídas recebem cores distintas para facilitar a leitura.

### 2. Extrato financeiro

![Tela do extrato financeiro com busca, filtro por tipo e exclusão](Vampapp_imagens/extrato.png)

O extrato apresenta descrição, data, categoria, forma de pagamento e valor de cada registro. É possível:

- Pesquisar por **descrição ou categoria**;
- Filtrar por **todas**, **entradas** ou **saídas**;
- Identificar visualmente valores positivos e negativos;
- **Excluir movimentações**, após confirmação, com atualização da lista.

### 3. Nova movimentação

![Formulário de registro de movimentações financeiras](Vampapp_imagens/registro.png)

O formulário permite informar **valor**, **tipo** (`ENTRADA` ou `SAIDA`), **categoria**, **forma de pagamento**, **descrição** e **data**. As formas de pagamento disponíveis na interface são **Pix, Débito, Crédito, Dinheiro e Transferência**.

Antes do registro, o código verifica o formato do valor e da data, a existência da categoria, o tipo de movimentação, os limites de tamanho dos campos e a precisão monetária. Os valores são tratados com `Decimal`, com até duas casas decimais.

### 4. Categorias

O aplicativo também permite **listar e cadastrar categorias**. O cadastro remove espaços extras, exige nome não vazio e limita o tamanho a 50 caracteres.

### 5. Configurações

A tela de configurações permite alternar a aparência entre os temas **Escuro**, **Claro** e **Sistema**.

## 🗄️ Banco de dados MySQL

O banco relacional armazena as informações em duas tabelas principais: `categoria` e `extrato`. As imagens abaixo foram capturadas no MySQL Workbench com o comando `SHOW CREATE TABLE`, que apresenta a definição SQL das tabelas.

### Tabela `categoria`

![Definição SQL da tabela categoria no MySQL Workbench](Vampapp_imagens/create_categoria.png)

| Campo | Tipo | Papel |
|---|---|---|
| `id` | `INT` | Chave primária, `AUTO_INCREMENT` |
| `nome` | `VARCHAR(50)` | Nome obrigatório e único da categoria |

A restrição `UNIQUE` impede a repetição de nomes de categorias.

### Tabela `extrato`

![Definição SQL da tabela extrato no MySQL Workbench](Vampapp_imagens/create_extrato.png)

| Campo | Tipo | Papel |
|---|---|---|
| `id` | `INT` | Chave primária, `AUTO_INCREMENT` |
| `valor` | `DECIMAL(9,2)` | Valor da movimentação |
| `tipo` | `ENUM('ENTRADA','SAIDA')` | Classificação do movimento |
| `categoria_id` | `INT` | Chave estrangeira para `categoria.id` |
| `data_movimentacao` | `DATE` | Data do lançamento |
| `descricao` | `VARCHAR(255)` | Descrição opcional |
| `forma_pagamento` | `VARCHAR(30)` | Forma de pagamento opcional no banco |

**Relacionamento:** uma categoria pode estar associada a várias movimentações; cada movimentação referencia uma categoria por `categoria_id`. A chave estrangeira ajuda a preservar a integridade referencial.

### Consultas e operações praticadas

O código utiliza `SELECT`, `INSERT`, `DELETE`, `JOIN`, `WHERE`, `LIKE`, `ORDER BY`, `SUM`, `CASE` e `COALESCE`. Por exemplo, a consulta de extrato relaciona movimentações às categorias:

```sql
SELECT e.id, e.data_movimentacao, e.descricao,
       e.tipo, e.valor, e.forma_pagamento,
       c.nome AS categoria
FROM extrato AS e
JOIN categoria AS c ON c.id = e.categoria_id
ORDER BY e.data_movimentacao DESC, e.id DESC;
```

O resumo calcula os totais de entradas e saídas, enquanto o saldo considera entradas como positivas e saídas como negativas. O cadastro de categorias utiliza parâmetros SQL e transação com `commit`/`rollback`.

## 📊 Relatórios no Power BI

![Relatório financeiro desenvolvido no Power BI](Vampapp_imagens/relatorio.png)

Os dados financeiros registrados na aplicação e armazenados no MySQL são utilizados para construir relatórios no **Power BI**, conectando o registro operacional à análise visual.

O relatório apresentado reúne:

- **Saldo**, **entradas**, **saídas** e **valor investido**;
- Indicador de **saldo somado aos investimentos**;
- **Distribuição de despesas** por categoria;
- **Distribuição de receitas** por categoria;
- **Comparação visual entre saldo e investimentos**;
- **Evolução das movimentações** ao longo do tempo.

Essa etapa permite praticar a construção de **KPIs**, a escolha de visuais, a organização de um painel analítico e a interpretação de indicadores financeiros. O relatório complementa a aplicação: o Python registra os dados, o MySQL os armazena e o Power BI os apresenta para análise.

## 🧠 Tecnologias e habilidades praticadas

| Área | Tecnologias e conhecimentos demonstrados |
|---|---|
| **Python** | Classes, métodos, funções, módulos, listas, dicionários, condicionais, callbacks e tratamento de exceções |
| **Interface desktop** | CustomTkinter, componentes de formulário, `grid`, `pack`, navegação entre telas, temas e listas com rolagem |
| **Regras de negócio** | Validação de valores com `Decimal`, datas com `date`, limites de campos e mensagens de erro |
| **MySQL / SQL** | Modelagem relacional, chave primária e estrangeira, `JOIN`, filtros, ordenação, agregações, inserção e exclusão |
| **Integração** | Comunicação Python–MySQL com `mysql-connector-python` e uso do banco como fonte de dados para relatórios |
| **Power BI** | Indicadores financeiros, gráficos, distribuição por categoria e visualização temporal |
| **Organização de código** | Separação entre interface, comandos da aplicação e acesso ao banco de dados |

> **Nota sobre escopo:** o projeto demonstra os recursos acima. DAX, Power Query, modelagem dimensional e atualização automática não são afirmados aqui porque seu uso não foi documentado nos arquivos apresentados.

## 📁 Estrutura do projeto

```text
Vampapp/
├── app_command/          # Consultas e operações financeiras
├── data_base/            # Conexão e operações com MySQL
├── dist/                 # Artefatos de distribuição
├── interact/             # Outros arquivos do projeto
├── Vampapp_imagens/
│   ├── dashboard.png
│   ├── extrato.png
│   ├── registro.png
│   ├── create_categoria.png
│   ├── create_extrato.png
│   └── relatorio.png
├── visual.py             # Interface gráfica e navegação
├── Financas.spec         # Configuração de empacotamento
├── LICENSE
└── README.md
```

## ⚙️ Execução e configuração

**Pré-requisitos:** Python, MySQL em execução e as bibliotecas `customtkinter` e `mysql-connector-python`.

1. Prepare um ambiente virtual e instale as dependências:

   ```bash
   pip install customtkinter mysql-connector-python
   ```

2. Configure a conexão com o MySQL no módulo de banco de dados, utilizando seu ambiente local. **Não publique senhas no repositório**; prefira variáveis de ambiente.
3. Crie o banco `financa` e as tabelas `categoria` e `extrato` conforme a estrutura documentada acima, caso ainda não existam.
4. Na pasta que contém `visual.py`, execute:

   ```bash
   python visual.py
   ```

> A aplicação depende do esquema MySQL e dos módulos locais. Os arquivos `dist/` e `Financas.spec` aparecem na estrutura do projeto, mas o procedimento de instalação de um executável não foi verificado aqui.

## 🔮 Próximas melhorias

- Editar movimentações existentes;
- Adicionar filtros por intervalo de datas;
- Exportar dados para CSV ou Excel;
- Documentar a configuração e a atualização dos relatórios Power BI;
- Centralizar credenciais em variáveis de ambiente e parametrizar todas as operações SQL;
- Incluir testes automatizados e um arquivo de dependências;
- Documentar o processo de empacotamento e distribuição.

## 👨‍💻 Autor

**Jhordan Dias**

Projeto de estudo e portfólio que reúne **desenvolvimento Python, banco de dados SQL e Business Intelligence**.
