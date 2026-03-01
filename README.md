# Analistas Relatórios MySQL

Projeto em Python com **CrewAI** para orquestrar uma crew de agentes que:

1. consulta dados para responder uma pergunta de negócio;
2. transforma o resultado em relatório Markdown.

A execução gera um arquivo final `report.md`.

## Visão geral

A crew é composta por 3 papéis:

- **Gerente da crew**: supervisiona e delega tarefas;
- **Analista consultor**: realiza a consulta orientada pela pergunta;
- **Analista de relatório**: escreve o relatório final.

Processo utilizado: **hierárquico** (`Process.hierarchical`), com memória habilitada.

## Estrutura do projeto

```text
.
├── pyproject.toml
├── report.md
└── src/
    └── analistas_relatorios_mysql/
        ├── main.py
        ├── crew.py
        └── config/
        |    ├── agents.yaml
        |    └── tasks.yaml
        └── tools
            ├── __init__.py
            ├── db.py
            ├── mysql_tools.py
            └── validation.py
```

## Requisitos

- Python `>=3.10,<3.14`
- Dependências definidas em `pyproject.toml`
- Um provedor de LLM compatível (ex.: Ollama ou Groq)
- Acesso ao banco MySQL conforme suas tools/configurações de ambiente

## Instalação

### 1) Criar e ativar ambiente virtual (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2) Instalar o projeto

```powershell
pip install -e .
```

## Configuração de ambiente

O projeto lê estas variáveis em tempo de execução:

- `LLM_PROVIDER` (ex.: `ollama`, `groq`, `openai`)
- `LLM_MODEL` (nome do modelo; pode ser só o nome, ex.: `qwen2.5:3b`)
- `LLM_BASE_URL` (necessário para provedores locais como Ollama)
- `LLM_API_KEY` (chave do provedor quando aplicável)
- `LLM_TEMPERATURE` (default: `0`)

Compatibilidade legada (opcional):

- `MODEL`
- `BASE_URL`
- `GROQ_API_KEY`
- `OPENAI_API_KEY`

Para as ferramentas de MySQL, configure também:

- `MYSQL_HOST` (obrigatória)
- `MYSQL_PORT` (opcional, padrão: `3306`)
- `MYSQL_USER` (obrigatória)
- `MYSQL_PASSWORD` (obrigatória)
- `MYSQL_DATABASE` (obrigatória)
- `MYSQL_CHARSET` (opcional, padrão: `utf8mb4`)
- `MYSQL_CONNECT_TIMEOUT` (opcional, padrão: `10`)
- `MYSQL_QUERY_TIMEOUT_MS` (opcional, padrão: `30000`)

### Exemplo com Ollama (PowerShell)

```powershell
$env:LLM_PROVIDER="ollama"
$env:LLM_MODEL="qwen2.5:3b"
$env:LLM_BASE_URL="http://localhost:11434"
$env:LLM_TEMPERATURE="0"
```

### Exemplo com Groq (PowerShell)

```powershell
$env:LLM_PROVIDER="groq"
$env:LLM_MODEL="llama-3.1-8b-instant"
$env:LLM_API_KEY="sua_chave"
$env:LLM_TEMPERATURE="0"
```

> Dica: ajuste também as variáveis de conexão MySQL exigidas pela sua configuração/tools no ambiente local.

### Exemplo de MySQL (PowerShell)

```powershell
$env:MYSQL_HOST="localhost"
$env:MYSQL_PORT="3306"
$env:MYSQL_USER="seu_usuario"
$env:MYSQL_PASSWORD="sua_senha"
$env:MYSQL_DATABASE="seu_banco"
```

## Ferramentas MySQL da crew

O agente `analista_consultor` possui as seguintes tools:

- `mysql_listar_tabelas`
- `mysql_listar_colunas_tabela`
- `mysql_listar_views`
- `mysql_consultar_view`
- `mysql_query_sql_validada`

### Política de segurança da query direta

- A tool de SQL direta permite somente leitura (`SELECT`, `SHOW`, `DESCRIBE`, `EXPLAIN`, `WITH`).
- Comandos de escrita/alteração são bloqueados.
- Apenas uma instrução por execução é aceita.
- Queries sem `LIMIT` recebem `LIMIT` padrão de `100`.
- Queries com `LIMIT` continuam permitidas, com limite máximo de saída de `1000` linhas.

## Como executar

Você pode executar por qualquer um dos scripts definidos no `pyproject.toml`:

```powershell
run_crew
```

ou

```powershell
analistas_relatorios_mysql
```

Também é possível executar diretamente o módulo principal:

```powershell
python -m analistas_relatorios_mysql.main
```

## Entrada e saída

- A pergunta inicial (topic) está definida em `src/analistas_relatorios_mysql/main.py`.
- A saída final é escrita em `report.md`.

## Personalização rápida

### Alterar a pergunta de negócio

Edite o campo `topic` em `main.py`.

### Ajustar comportamento dos agentes

- `src/analistas_relatorios_mysql/config/agents.yaml`: roles, goals e backstories.
- `src/analistas_relatorios_mysql/config/tasks.yaml`: descrição e formato esperado das tarefas.

## Fluxo de execução

1. O gerente coordena os agentes.
2. O analista consultor produz um JSON com colunas e linhas.
3. O analista de relatório converte o JSON em relatório Markdown com:
   - título
   - resumo executivo
   - resultados
   - conclusão

## Troubleshooting

- **Erro de modelo/LLM**: valide `MODEL`, `BASE_URL` e se o serviço (ex.: Ollama) está ativo.
- **Erro de autenticação Groq**: confira `GROQ_API_KEY`.
- **Erro de import/script**: confirme que `pip install -e .` foi executado no ambiente virtual ativo.
- **Saída inesperada no relatório**: revise prompts em `tasks.yaml` e `agents.yaml`.

## Autor

- Anderson Matheus — andersonmmelo23@outlook.com
- Linkedin —  [Conecte-se comigo no LinkedIn Clique Aqui 👈](https://www.linkedin.com/in/anderson-matheuzzz/)