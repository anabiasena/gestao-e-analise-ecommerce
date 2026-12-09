# Olist | Sistema de Gestão e Análise de E-commerce

<p align="center">
  <img src="assets/olist_logo_branco_2024%201.png" alt="Olist" width="170">
</p>

<p align="center">
  <strong>Projeto acadêmico de banco de dados e análise de e-commerce</strong><br>
  Universidade Federal da Paraíba · Ciência de Dados para Negócios
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql&logoColor=white" alt="PostgreSQL">
  <img src="https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/Pandas-Data%20Analysis-150458?logo=pandas&logoColor=white" alt="Pandas">
  <img src="https://img.shields.io/badge/Plotly-Visualization-3F4F75?logo=plotly&logoColor=white" alt="Plotly">
  <img src="https://img.shields.io/badge/Status-Implementado-2E8B57" alt="Status">
</p>

---

## Sobre o projeto

O **Olist | Sistema de Gestão e Análise de E-commerce** é uma solução acadêmica desenvolvida para transformar os dados públicos do comércio eletrônico brasileiro em uma estrutura relacional organizada e em uma aplicação interativa de consulta e gerenciamento.

O projeto utiliza o *Brazilian E-Commerce Public Dataset by Olist*. A partir dos arquivos disponibilizados, foram realizadas atividades de exploração e preparação dos dados, modelagem entidade-relacionamento, normalização, implementação do banco no PostgreSQL, validação de integridade e qualidade e desenvolvimento de uma aplicação web com Streamlit.

A aplicação consulta o PostgreSQL e reúne indicadores e módulos para explorar pedidos, produtos, clientes, vendedores e categorias. Também oferece operações de gerenciamento de produtos.

## Objetivos

- Explorar a estrutura e a qualidade dos dados do dataset Olist.
- Identificar entidades, atributos, chaves e relacionamentos.
- Construir e normalizar o modelo relacional.
- Implementar o banco de dados no PostgreSQL com restrições de integridade.
- Preparar e carregar os dados nas tabelas relacionais.
- Desenvolver consultas e indicadores para análise do e-commerce.
- Disponibilizar uma interface interativa para consulta e gerenciamento de informações.

## Funcionalidades

### Painel e indicadores

- Visão geral da operação de e-commerce.
- Indicadores de pedidos, faturamento de produtos, clientes, produtos, vendedores, itens vendidos e ticket médio.
- Gráfico de evolução mensal da quantidade de pedidos.

### Módulos de consulta

| Módulo | O que permite acompanhar |
|---|---|
| **Dashboard** | Indicadores e visão analítica do e-commerce. |
| **Pedidos** | Consulta de pedidos, status e informações associadas às compras. |
| **Produtos** | Consulta do catálogo, categorias e atributos dos produtos. |
| **Clientes** | Consulta de cadastros, localização e histórico de compras. |
| **Vendedores** | Consulta de vendedores, localização e resultados associados aos pedidos. |
| **Categorias** | Exploração das categorias e sua participação nas vendas. |

### Gerenciamento de produtos

A aplicação disponibiliza operações de CRUD (*Create, Read, Update e Delete*) para o catálogo:

- **Create:** cadastro de novos produtos.
- **Read:** consulta e visualização dos registros.
- **Update:** edição dos atributos dos produtos.
- **Delete:** remoção ou inativação conforme os vínculos existentes.

**Importante sobre a exclusão:** quando um produto possui itens de pedidos vinculados, a aplicação realiza a **inativação lógica** do produto, em vez de apagar fisicamente o registro do PostgreSQL. Assim, ele deixa de aparecer na listagem ativa, mas permanece no banco para preservar a integridade referencial e o histórico das transações.

## Tecnologias utilizadas

| Tecnologia | Aplicação no projeto |
|---|---|
| **Python** | Linguagem principal para preparação, integração e aplicação. |
| **Pandas** | Leitura, preparação e manipulação dos dados. |
| **PostgreSQL** | Sistema gerenciador do banco de dados relacional. |
| **SQL** | Criação de tabelas, relacionamentos, restrições, views e consultas. |
| **Streamlit** | Construção da interface web interativa. |
| **Plotly** | Construção de gráficos e visualizações. |
| **Psycopg2** | Conexão entre Python e PostgreSQL. |
| **Jupyter Notebook** | Exploração e preparação dos dados. |
| **DBeaver** | Administração, execução de scripts e validação do banco. |
| **Git e GitHub** | Versionamento e colaboração da equipe. |

## Base de dados

A fonte utilizada é o **[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)**, disponibilizado no Kaggle.

O conjunto original contém nove arquivos CSV:

| Arquivo | Conteúdo |
|---|---|
| `olist_customers_dataset.csv` | Cadastros e localização dos clientes. |
| `olist_orders_dataset.csv` | Pedidos, status e datas do processo de compra. |
| `olist_order_items_dataset.csv` | Produtos e vendedores associados aos pedidos. |
| `olist_products_dataset.csv` | Produtos e seus atributos. |
| `olist_sellers_dataset.csv` | Cadastros e localização dos vendedores. |
| `olist_order_payments_dataset.csv` | Formas, parcelas e valores dos pagamentos. |
| `olist_order_reviews_dataset.csv` | Avaliações e comentários dos pedidos. |
| `olist_geolocation_dataset.csv` | Coordenadas geográficas associadas aos prefixos de CEP. |
| `product_category_name_translation.csv` | Tradução dos nomes das categorias. |

Os arquivos CSV originais e os dados processados não são versionados no GitHub. Cada pessoa que clonar o projeto deverá baixar a base no Kaggle e preparar os arquivos localmente.

### Organização local dos dados

Após baixar e extrair os arquivos do Kaggle, organize os dados brutos em:

```text
data/
├── raw/          # Nove CSVs originais do Kaggle
└── processed/    # CSVs preparados para a carga no PostgreSQL
```

O notebook `notebooks/02_preparacao_dados.ipynb` contém a etapa de preparação dos dados. A carga no banco utiliza os arquivos processados esperados pelo script `src/carregar_postgresql.py`.

Consulte também [data/README.md](data/README.md) para as orientações de download e organização dos arquivos.

## Modelagem e estrutura do banco

O banco utilizado pela aplicação é:

- **Banco:** `gestao_ecommerce`
- **Schema:** `olist`
- **SGBD:** PostgreSQL

A implementação contempla **12 tabelas relacionais**, **12 chaves estrangeiras** e **6 views** — duas analíticas e quatro destinadas à verificação da qualidade dos dados.

### Tabelas do schema `olist`

| Tabela | Responsabilidade |
|---|---|
| `pessoas` | Identificação única das pessoas consumidoras. |
| `clientes` | Cadastro dos clientes e informações de localização. |
| `vendedores` | Cadastro e localização dos vendedores. |
| `pedidos` | Informações e status dos pedidos. |
| `itens` | Itens que compõem cada pedido. |
| `produtos` | Catálogo e atributos dos produtos. |
| `pagamentos` | Informações de pagamento dos pedidos. |
| `avaliacoes` | Dados das avaliações. |
| `avaliacao_pedido` | Associação entre avaliações e pedidos. |
| `categorias` | Categorias de produtos e suas traduções. |
| `prefixos_cep` | Cadastro dos prefixos de CEP. |
| `pontos_geograficos` | Pontos geográficos associados aos prefixos de CEP. |

As decisões de modelagem incluem a separação entre pessoas e clientes, a decomposição de avaliações e associações com pedidos e a separação entre prefixos de CEP e pontos geográficos. As justificativas estão detalhadas em [docs/modelo_er_relacional_normalizacao.md](docs/modelo_er_relacional_normalizacao.md).

### Scripts SQL

| Arquivo | Finalidade |
|---|---|
| `sql/ddl_modelo_relacional.sql` | Criação do schema, tabelas, chaves, restrições, índices e views. |
| `sql/verificacao_estrutura.sql` | Verificação da estrutura implementada. |
| `sql/validacao_integridade.sql` | Consultas de validação de integridade e qualidade dos dados. |
| `sql/reset_schema.sql` | Reinicialização do schema durante o desenvolvimento. |

## Validação da implementação

A validação registrada para a Etapa 3 foi realizada no PostgreSQL e está documentada em [docs/validacao_banco_etapa3.md](docs/validacao_banco_etapa3.md).

| Verificação | Resultado registrado |
|---|---:|
| Verificações estruturais | **15 de 15 aprovadas** |
| Tabelas conferidas | **12 de 12** |
| Chaves estrangeiras validadas | **12 de 12** |
| Views de qualidade executadas | **4** |

As views de qualidade identificaram ocorrências na base de origem:

| Ocorrência | Quantidade |
|---|---:|
| Inconsistências entre status e datas dos pedidos | 14 |
| Pedidos sem itens em situações consideradas inesperadas | 8 |
| Pedidos entregues sem pagamento registrado | 1 |
| Avaliações sem associação a pedido | 0 |

Esses resultados são registros da validação realizada pela equipe, não regras de correção automática. As ocorrências foram documentadas para análise, preservando os dados de origem.

## Estrutura do repositório

```text
gestao-e-analise-ecommerce/
├── app/
│   ├── components/          # Componentes reutilizáveis da interface
│   ├── pages/               # Páginas do Streamlit
│   │   ├── 1_Dashboard.py
│   │   ├── 2_Pedidos.py
│   │   ├── 3_Produtos.py
│   │   ├── 4_Clientes.py
│   │   ├── 5_Vendedores.py
│   │   └── 6_Categorias.py
│   ├── queries/              # Consultas SQL utilizadas pela aplicação
│   ├── repositories/         # Camada de acesso aos dados
│   ├── services/             # Regras e serviços da aplicação
│   ├── utils/                # Funções auxiliares
│   ├── Home.py               # Página inicial e painel principal
│   ├── database.py           # Conexão e operações com PostgreSQL
│   └── data_loader.py        # Carregamento dos dados para o Streamlit
├── assets/                   # Identidade visual e logotipos
├── data/
│   ├── raw/                  # CSVs originais (não versionados)
│   ├── processed/            # Dados preparados (não versionados)
│   └── README.md
├── docs/                     # Documentação, modelagem e validações
├── notebooks/                # Exploração e preparação dos dados
├── sql/                      # DDL, validações e scripts SQL
├── src/                      # Scripts de análise e carga
├── .env.example              # Exemplo de variáveis de ambiente
├── requirements.txt          # Dependências Python
└── README.md
```

## Como executar o projeto

### 1. Pré-requisitos

- Python 3 instalado.
- PostgreSQL instalado e em execução.
- Git instalado.
- DBeaver (recomendado para executar e conferir os scripts SQL).
- Os nove arquivos CSV do dataset Olist.

### 2. Clonar o repositório

```bash
git clone https://github.com/anabiasena/gestao-e-analise-ecommerce.git
cd gestao-e-analise-ecommerce
```

### 3. Criar e ativar o ambiente virtual

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows (PowerShell)**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 4. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 5. Baixar e preparar os dados

1. Baixe o [dataset Olist no Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).
2. Extraia os nove CSVs originais para `data/raw/`.
3. Abra e execute o notebook `notebooks/02_preparacao_dados.ipynb` para preparar os arquivos.
4. Confira se os CSVs processados foram gerados em `data/processed/`.

> Os arquivos processados precisam corresponder aos nomes e cabeçalhos esperados pelo script de carga. Não coloque os CSVs originais ou processados no GitHub.

### 6. Criar o banco e implementar a estrutura

Crie o banco `gestao_ecommerce` no PostgreSQL. Em seguida, conecte-se a ele pelo DBeaver e execute, nesta ordem:

1. `sql/ddl_modelo_relacional.sql` — cria o schema `olist`, as tabelas, as restrições e as views.
2. `sql/verificacao_estrutura.sql` — verifica a estrutura criada.

O roteiro detalhado está em [docs/passo_a_passo_banco_postgresql_dbeaver.md](docs/passo_a_passo_banco_postgresql_dbeaver.md).

### 7. Configurar a conexão com o PostgreSQL

A aplicação lê as configurações por variáveis de ambiente ou por `.streamlit/secrets.toml`.

**Opção A — arquivo de secrets do Streamlit**

Crie a pasta e o arquivo:

```bash
mkdir -p .streamlit
```

Conteúdo de `.streamlit/secrets.toml`:

```toml
[postgresql]
host = "localhost"
port = 5432
dbname = "gestao_ecommerce"
user = "postgres"
password = "SUA_SENHA_LOCAL"
```

**Opção B — variáveis de ambiente**

Copie `.env.example` para um arquivo `.env` e configure os valores localmente. O projeto não carrega automaticamente o arquivo `.env`; exporte as variáveis no terminal ou configure-as no ambiente em que a aplicação será executada:

```bash
export PGHOST=localhost
export PGPORT=5432
export PGDATABASE=gestao_ecommerce
export PGUSER=postgres
export PGPASSWORD='SUA_SENHA_LOCAL'
```

No Windows PowerShell:

```powershell
$env:PGHOST="localhost"
$env:PGPORT="5432"
$env:PGDATABASE="gestao_ecommerce"
$env:PGUSER="postgres"
$env:PGPASSWORD="SUA_SENHA_LOCAL"
```

**Segurança:** nunca faça commit do arquivo `.streamlit/secrets.toml`, de arquivos `.env` ou de senhas. O repositório já ignora esses arquivos locais.

### 8. Carregar os dados no PostgreSQL

Depois de executar o notebook de preparação e criar a estrutura do banco, rode o script de carga:

```bash
python src/carregar_postgresql.py
```

O script valida os arquivos processados em `data/processed/`, verifica se as tabelas estão vazias para evitar uma segunda carga acidental e importa os dados para as tabelas do schema `olist`. Se `PGPASSWORD` não estiver definida, a senha será solicitada no terminal.

### 9. Executar a aplicação

Com o banco criado, os dados carregados e a conexão configurada:

```bash
streamlit run app/Home.py
```

O Streamlit disponibilizará o endereço local no terminal, normalmente `http://localhost:8501`.

## Documentação complementar

- [Análise da estrutura das tabelas](docs/analise_estrutura_tabelas.md)
- [Análise dos relacionamentos](docs/analise_relacionamentos.md)
- [Modelo ER, modelo relacional e normalização](docs/modelo_er_relacional_normalizacao.md)
- [Validação do banco — Etapa 3](docs/validacao_banco_etapa3.md)
- [Passo a passo PostgreSQL + DBeaver](docs/passo_a_passo_banco_postgresql_dbeaver.md)
- [Preparação dos dados](notebooks/02_preparacao_dados.ipynb)
- [Scripts SQL](sql/)
- [Código-fonte](src/)

## Equipe

Projeto desenvolvido por:

- **Ana Beatriz**
- **Ayra**
- **Maria Clara**

Curso de Ciência de Dados para Negócios · Universidade Federal da Paraíba (UFPB)  
Disciplina: Sistemas de Banco de Dados

## Fonte dos dados e créditos

OLIST. **Brazilian E-Commerce Public Dataset by Olist**. Kaggle. Disponível em: [kaggle.com/datasets/olistbr/brazilian-ecommerce](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).

Este repositório tem finalidade acadêmica e educacional. Os dados utilizados são disponibilizados publicamente pela Olist por meio do Kaggle.
