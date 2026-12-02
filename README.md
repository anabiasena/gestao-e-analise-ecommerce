# Gestão e Análise de um E-commerce

Projeto acadêmico desenvolvido na disciplina **Sistemas de Banco de Dados**, do curso de **Ciência de Dados para Negócios da Universidade Federal da Paraíba (UFPB)**. O trabalho utiliza a base Brazilian E-Commerce Public Dataset by Olist para estudar, modelar e implementar um banco de dados relacional voltado à gestão e à análise de operações de e-commerce.

**Equipe:** Ana Beatriz, Maria Clara e Ayra  
**SGBD previsto:** PostgreSQL  
**Tecnologias de apoio:** Python, Pandas, SQL e Streamlit (para a aplicação CRUD prevista no projeto).

---

## Objetivos

- Explorar e compreender a estrutura dos dados disponibilizados pela Olist.
- Identificar entidades, atributos, chaves primárias e relacionamentos.
- Construir o modelo entidade-relacionamento e o modelo relacional.
- Aplicar os princípios de normalização e definir restrições de integridade.
- Preparar a implementação do banco de dados em PostgreSQL.
- Desenvolver consultas para análise dos dados e uma aplicação CRUD como parte do projeto.

## Base de dados

O projeto utiliza o **Brazilian E-Commerce Public Dataset by Olist**, composto por arquivos CSV com informações de clientes, pedidos, itens, produtos, vendedores, pagamentos, avaliações, geolocalização e categorias de produtos.

A base pode ser obtida no [Kaggle — Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).

Após baixar e descompactar os arquivos, coloque os nove CSVs originais na pasta `data/raw/`. Os arquivos brutos não são versionados no GitHub; consulte `data/README.md` para as orientações de organização dos dados.

### Arquivos utilizados

| Arquivo | Conteúdo |
|---|---|
| `olist_customers_dataset.csv` | Cadastros de clientes |
| `olist_orders_dataset.csv` | Pedidos e datas do processo de compra |
| `olist_order_items_dataset.csv` | Itens associados aos pedidos |
| `olist_products_dataset.csv` | Produtos e atributos |
| `olist_sellers_dataset.csv` | Vendedores |
| `olist_order_payments_dataset.csv` | Pagamentos |
| `olist_order_reviews_dataset.csv` | Avaliações dos pedidos |
| `olist_geolocation_dataset.csv` | Informações geográficas por prefixo de CEP |
| `product_category_name_translation.csv` | Tradução dos nomes das categorias |

## Organização do repositório

```text
gestao-e-analise-ecommerce/
├── data/
│   ├── raw/                 # CSVs originais (não versionados)
│   └── README.md            # Orientações para disponibilizar os dados
├── docs/
│   ├── analise_estrutura_tabelas.md
│   ├── analise_relacionamentos.md
│   ├── modelo_er_relacional_normalizacao.md
│   └── resultados_etapa2/  # Evidências das validações da etapa 2
├── notebooks/
│   └── Validacao_Relacionamentos_Olist_Etapa2.ipynb
├── sql/
│   └── ddl_modelo_relacional.sql
├── src/
│   ├── analisar_estrutura_tabelas.py
│   ├── inspecionar_dados.py
│   └── README.md
└── README.md
```

A estrutura poderá receber novos arquivos e pastas conforme avançarem a implementação do banco, as consultas e a aplicação.

## Como preparar o ambiente

### 1. Pré-requisitos

- Python 3 instalado.
- Git instalado.
- Os nove arquivos CSV da base Olist em `data/raw/`.
- PostgreSQL para a etapa de implementação do banco de dados.

### 2. Clonar o repositório

```bash
git clone https://github.com/anabiasena/gestao-e-analise-ecommerce.git
cd gestao-e-analise-ecommerce
```

### 3. Criar um ambiente virtual e instalar a dependência da análise

No macOS ou Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pandas
```

No Windows:

```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install pandas
```

## Executar a análise dos dados

Com os CSVs disponíveis em `data/raw/`, execute o script a partir da raiz do projeto:

```bash
python3 src/analisar_estrutura_tabelas.py
```

O script realiza verificações exploratórias, incluindo:

- quantidade de registros, colunas e atributos;
- candidatos a chaves primárias e possíveis chaves estrangeiras;
- valores nulos e duplicações;
- identificadores de clientes;
- prefixos de CEP e informações geográficas;
- categorias de produtos;
- integridade referencial e cardinalidades observadas.

Para informar outro diretório que contenha os CSVs:

```bash
python3 src/analisar_estrutura_tabelas.py caminho/para/os/csvs
```

O script lê os arquivos de origem e não altera nem sobrescreve os CSVs. Mais detalhes estão em [src/README.md](src/README.md).

## Modelo relacional e PostgreSQL

O modelo conceitual, os relacionamentos e as decisões de normalização estão documentados em:

- [Análise da estrutura das tabelas](docs/analise_estrutura_tabelas.md)
- [Análise de relacionamentos e cardinalidades](docs/analise_relacionamentos.md)
- [Modelo ER, modelo relacional e normalização](docs/modelo_er_relacional_normalizacao.md)

O script [sql/ddl_modelo_relacional.sql](sql/ddl_modelo_relacional.sql) contém os comandos DDL para criação do esquema, tabelas, chaves, restrições, índices e views no PostgreSQL.

**Importante:** o arquivo DDL descreve a estrutura proposta para o banco. A presença do script no repositório, por si só, não significa que o banco já tenha sido criado ou que os dados CSV já tenham sido carregados. A carga e a validação da implementação devem ser realizadas e registradas nas etapas correspondentes.

## Decisões importantes de modelagem

O modelo documentado pelo grupo contempla, entre outras decisões:

- Separação entre **Pessoas** e **Clientes**, distinguindo a identificação da pessoa consumidora dos cadastros de clientes.
- Separação entre **Prefixos de CEP** e **Pontos Geográficos**, pois um mesmo prefixo pode estar associado a diferentes pontos.
- Decomposição de avaliações em **Avaliações** e **Avaliação_Pedido**, preservando a associação entre avaliações e pedidos.
- Uso de chaves primárias compostas em entidades de detalhe, como **Itens** e **Pagamentos**.
- Preservação de valores ausentes quando eles são permitidos pela estrutura e pelos dados de origem, como a categoria de produtos.

As justificativas, validações e demais regras estão descritas nos documentos técnicos da pasta `docs/`.

## Status do projeto

O repositório reúne os materiais de exploração da base, validação de dados, análise dos relacionamentos, modelagem ER/relacional, normalização e o DDL proposto para PostgreSQL. As próximas atividades devem acompanhar o cronograma e os requisitos definidos para a disciplina, incluindo a implementação e a carga do banco, consultas SQL e aplicação CRUD.

---

## Autoria e finalidade

Trabalho acadêmico desenvolvido para fins educacionais na Universidade Federal da Paraíba (UFPB), utilizando dados públicos disponibilizados pela Olist.
