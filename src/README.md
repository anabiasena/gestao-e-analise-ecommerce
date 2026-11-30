# Código-fonte

- `tratamento_dados/`: scripts de leitura, limpeza e importação dos arquivos para o PostgreSQL.
- `app/`: aplicação Streamlit conectada ao banco de dados, incluindo as funcionalidades CRUD.

A organização poderá ser refinada conforme a implementação avançar.

- `inspecionar_dados.py`: apresenta a quantidade de registros, colunas e nomes dos campos dos arquivos CSV.
- `analisar_estrutura_tabelas.py`: analisa as chaves primárias candidatas, possíveis chaves estrangeiras, valores nulos, duplicações, prefixos de CEP, categorias e cardinalidades observadas.

## Execução da análise estrutural

Com os nove arquivos CSV na pasta `data/raw/`, execute a partir da raiz do repositório:

```bash
python3 src/analisar_estrutura_tabelas.py
```

Também é possível informar outro diretório que contenha os CSVs:

```bash
python3 src/analisar_estrutura_tabelas.py caminho/para/os/csvs
```

O script utiliza pandas (`pip install pandas`) e apenas lê os arquivos originais; não altera nem sobrescreve os CSVs.
