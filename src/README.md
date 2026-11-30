# Código-fonte

- `tratamento_dados/`: scripts de leitura, limpeza e importação dos arquivos para o PostgreSQL.
- `app/`: aplicação Streamlit conectada ao banco de dados, incluindo as funcionalidades CRUD.

A organização poderá ser refinada conforme a implementação avançar.

- `inspecionar_dados.py`: apresenta a quantidade de registros, colunas e nomes dos campos dos arquivos CSV.
- `validar_estrutura_tabelas.py`: verifica chaves primárias candidatas, possíveis chaves estrangeiras, valores nulos, duplicações, prefixos de CEP e cardinalidades observadas.

Para executar o script de validação a partir da raiz do repositório, com os nove CSVs em `data/raw/`:

```bash
python3 src/validar_estrutura_tabelas.py
```

O script utiliza pandas e não modifica os arquivos originais.
