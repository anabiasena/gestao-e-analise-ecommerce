# Passo a passo: criar o banco `gestao_ecommerce` (PostgreSQL + DBeaver)

Etapa 3 — implementação do banco. Todas as integrantes seguem este procedimento no próprio computador, com os mesmos arquivos, para que as três implementações sejam equivalentes.

**Resultado esperado:** banco `gestao_ecommerce` com o schema `olist`, 12 tabelas e 6 views, vazias, prontas para a carga. A carga dos CSVs é feita depois, com os scripts Python da Ana (pasta `src/`).

O DDL foi testado em PostgreSQL 16. Use PostgreSQL 10 ou superior (o DDL usa coluna `IDENTITY`).

## 1. Pré-requisitos

- PostgreSQL instalado, com o serviço rodando (anote a porta, normalmente `5432`, e a senha do usuário `postgres`).
- DBeaver instalado.
- Repositório do projeto clonado ou atualizado (`git pull`), com estes arquivos:
  - `sql/ddl_modelo_relacional.sql`
  - `sql/verificacao_estrutura.sql`
  - `sql/reset_schema.sql`

## 2. Criar a conexão no DBeaver

1. **Banco de dados → Nova conexão** (em inglês: **Database → New Database Connection**), escolha **PostgreSQL** e clique em **Next**.
2. Na aba **Principal**, preencha: Host `localhost`, Porta `5432`, Banco de dados `postgres`, Nome de usuário `postgres` e a senha que você definiu na instalação.
3. **Marque a caixa "Exibir todos os bancos de dados"**, ao lado do campo Banco de dados. Sem ela o DBeaver não deixa criar bancos (ver passo 3 e a tabela de problemas).
4. **Test Connection** e depois **Finish**. Se o DBeaver pedir para baixar o driver do PostgreSQL, aceite.

Se a conexão `postgres` já existe e a caixa estava desmarcada: clique com o botão direito na conexão, **Editar Conexão** (F4), aba **Principal**, marque a caixa, clique em **Ok** e depois em **Invalidar/Reconectar**.

## 3. Criar o banco `gestao_ecommerce`

Na conexão que você criou, com a caixa "Exibir todos os bancos de dados" marcada:

1. Expanda a conexão `postgres` e clique com o botão direito na pasta **Bancos de dados** (não no banco `postgres` dentro dela).
2. Escolha **Criar novo(a) Banco de dados**.
3. Nome do banco de dados: `gestao_ecommerce`. Proprietário: `postgres`. Codificação: `UTF8`. Banco de dados modelo: deixe vazio. **Ok**.
4. Confira se o nome não ficou cortado no campo (clique nele e aperte **Home** para ver o começo).
5. Aperte **F5** sobre **Bancos de dados**. O `gestao_ecommerce` deve aparecer ao lado do `postgres`.

Alternativa por SQL (abra um editor SQL na conexão `postgres` e execute):

```sql
CREATE DATABASE gestao_ecommerce ENCODING 'UTF8';
```

Mesmo assim, deixe a caixa "Exibir todos os bancos de dados" marcada, senão o DBeaver pode não listar o banco novo.

O nome deve ser exatamente `gestao_ecommerce`, igual para as três.

## 4. Conectar no banco certo

Este é o erro mais comum: executar o DDL no banco `postgres` em vez de `gestao_ecommerce`.

1. **Recomendado:** clique com o botão direito no banco `gestao_ecommerce` (dentro de **Bancos de dados**) e abra um novo script SQL. O editor já fica ligado a esse banco.
2. Alternativa: clique com o botão direito na conexão, **Editar Conexão** (F4), troque o Banco de dados `postgres` por `gestao_ecommerce` e salve.
3. Antes de rodar qualquer script, confira o banco ativo na barra superior do editor, que deve mostrar `gestao_ecommerce` (por exemplo `public@gestao_ecommerce`). Passando o mouse sobre a aba do script, o tooltip também mostra "Banco de dados: gestao_ecommerce".

## 5. Executar o DDL

1. Abra `sql/ddl_modelo_relacional.sql` pelo menu **Arquivo → Abrir arquivo**. Use sempre a versão atualizada do repositório (`git pull`), nunca uma cópia antiga.
2. Selecione tudo (Ctrl + A), copie (Ctrl + C) e cole no editor aberto a partir do `gestao_ecommerce` (passo 4). Assim o script roda com certeza no banco certo.
3. Confirme que o banco ativo é `gestao_ecommerce` e que o modo de transação na barra superior está em **Auto**.
4. Execute como **script** com **Alt + X** (ou o botão "Executar script SQL"). Não use Ctrl + Enter, que executa só um comando.
5. O script cria o schema `olist`, as 12 tabelas, os índices e as 6 views, e não deve dar erro. O painel **Estatísticas** mostra a quantidade de queries executadas (nos testes, 29) e o DBeaver exibe a notificação "DDL statement(s) were executed".
6. Atualize o navegador de objetos (F5 sobre `gestao_ecommerce`) e confira em **Esquemas → olist → Tabelas**. Devem aparecer as 12 tabelas (ainda vazias). A pasta **Views** deve ter as 6 views.

## 6. Verificar a implementação

1. Abra um novo script SQL a partir do `gestao_ecommerce`, cole o conteúdo de `sql/verificacao_estrutura.sql` e execute com **Ctrl + Enter**. (Não rode o DDL de novo nesse editor.)
2. O resultado tem 15 linhas, e **todas** devem estar com `status = OK`:

| Verificação | Esperado |
|---|---|
| Schema olist existe | 1 |
| Tabelas no schema olist | 12 |
| Tabelas esperadas que estão faltando | 0 |
| Tabelas sem chave primária | 0 |
| Chaves estrangeiras | 12 |
| Restrições CHECK | 10 |
| Restrições UNIQUE | 1 |
| Índices no schema (PKs + UNIQUE + ix_*) | 21 |
| FKs sem índice de apoio | 0 |
| Coluna identity | 1 |
| Views | 6 |
| Views vw_dq_* | 4 |
| `pedidos.customer_id` sem UNIQUE | 0 |
| `categorias.product_category_name_english` NOT NULL | 1 |
| `produtos.product_category_name` anulável | 1 |

3. Se alguma linha der `FALHOU`, tire print do resultado e envie no grupo antes de continuar.

## 7. Consultas depois da carga

O DDL define o `search_path` só na sessão em que roda. Em consultas posteriores, use o nome do schema (`olist.pedidos`) ou execute antes:

```sql
SET search_path TO olist;
```

Também é possível definir o schema padrão no DBeaver: clique com o botão direito em `olist` e escolha **Set as Default Schema** (nome do menu pode variar conforme a versão).

## 8. Refazer do zero

Se precisar recomeçar (script executado pela metade, erro "already exists", ou ajuste no DDL):

1. Confirme que o banco ativo é `gestao_ecommerce`.
2. Execute `sql/reset_schema.sql` (apaga o schema `olist` inteiro, incluindo os dados carregados).
3. Execute de novo o DDL (passo 5) e a verificação (passo 6).

## 9. Problemas comuns

| Mensagem ou sintoma | Causa provável | O que fazer |
|---|---|---|
| `schema "olist" already exists` ou `relation ... already exists` | O DDL já foi executado neste banco | Passo 8 |
| `Cannot create a database when multi-database mode is disabled` | Caixa "Exibir todos os bancos de dados" desmarcada na conexão | Passo 2: marque a caixa na aba Principal da conexão, **Invalidar/Reconectar** e crie o banco de novo |
| Banco criado, mas não aparece na lista | Mesma causa, ou lista desatualizada | Marque a caixa, **Invalidar/Reconectar** e aperte F5 sobre **Bancos de dados** |
| `CREATE DATABASE cannot run inside a transaction block` | Criando o banco por SQL com a conexão em commit manual | Mude o modo de transação para **Auto** na barra superior |
| `permission denied for database` | Usuário sem permissão para criar schema | Use o usuário `postgres` |
| Tabelas não aparecem no navegador | Banco errado ou navegador desatualizado | Confira o banco ativo (passo 4) e atualize com F5 |
| `relation "pedidos" does not exist` | `search_path` não aponta para `olist` | Passo 7 |
| `could not connect to server` | Serviço do PostgreSQL parado ou porta diferente | Inicie o serviço e confira a porta |
| Acentos quebrados nos comentários | Arquivo aberto com encoding errado | Abra como UTF-8 |
| `FALHOU` na verificação, ou contagens diferentes de 12 tabelas, 12 FKs, 10 CHECKs, 21 índices e 6 views | DDL antigo, executado pela metade, ou rodado no banco errado | Confira o banco ativo, rode `sql/reset_schema.sql` e execute o DDL atualizado de novo (passo 8) |

## 10. Próximos passos

1. Avise no grupo quando a verificação do passo 6 estiver 100% OK.
2. Ana compartilha os scripts Python de carga (`src/`) e a ordem de carregamento.
3. Cada integrante carrega os dados e a Maria valida (contagens, integridade e views `vw_dq_*`).
