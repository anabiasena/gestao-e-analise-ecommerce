# Notebooks

Esta pasta reúne os notebooks de evidência e desenvolvimento do projeto. Cada arquivo tem uma finalidade específica:

| Notebook | Etapa | Finalidade |
|---|---|---|
| `Exploracao_Inicial_Olist_Etapa1.ipynb` | 1 | Inventário dos CSVs, dicionário de variáveis, qualidade inicial e limitações da base |
| `Possibilidades_Analise_Olist_Etapa1.ipynb` | 1 | Evidências exploratórias para as perguntas analíticas do projeto |
| `Validacao_Relacionamentos_Olist_Etapa2.ipynb` | 2 | Chaves candidatas, FKs, cardinalidades, prefixos de CEP e conflitos geográficos |
| `02_preparacao_dados.ipynb` | 3 | Tratamento dos dados, formação das 12 tabelas do modelo, validação e exportação para carga |

## Orientações

- Execute os notebooks na ordem das etapas, quando necessário.
- Os CSVs originais devem permanecer em `data/raw/` e não devem ser versionados.
- O notebook de preparação gera arquivos derivados em `data/processed/`; essa pasta também é ignorada pelo Git.
- Os notebooks das Etapas 1 e 2 são evidências do trabalho já realizado. O notebook de preparação os complementa e não deve repetir toda a exploração.
- Antes da carga no PostgreSQL, confira as validações de PK, FK e restrições CHECK do notebook de preparação.
- Não altere nem descarte registros sem registrar a justificativa e confirmar compatibilidade com o DDL.
