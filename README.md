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
            ├── agents.yaml
            └── tasks.yaml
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

- `MODEL` (default: `ollama/qwen2.5:3b`)
- `BASE_URL` (default: `http://localhost:11434`, usado para modelos `ollama/...`)
- `GROQ_API_KEY` (usado para modelos `groq/...`)

### Exemplo com Ollama (PowerShell)

```powershell
$env:MODEL="ollama/qwen2.5:3b"
$env:BASE_URL="http://localhost:11434"
```

### Exemplo com Groq (PowerShell)

```powershell
$env:MODEL="groq/seu-modelo"
$env:GROQ_API_KEY="sua_chave"
```

> Dica: ajuste também as variáveis de conexão MySQL exigidas pela sua configuração/tools no ambiente local.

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
