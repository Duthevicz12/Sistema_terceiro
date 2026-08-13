# AutoFET — Sistema de Geração de Grades Escolares — HTML5 + CSS3 + Python (FastAPI) + SQLite

> **Projeto Acadêmico Full Stack:** Sistema automatizado de geração de grades escolares com frontend estático em **HTML5 + CSS3** com estética **Dark Glassmorphism** e API RESTful em **Python 3 (FastAPI + Uvicorn)** com banco de dados **SQLite** e motor de alocação em **backtracking**.

---

## 1. Visão Geral da Arquitetura

O projeto consiste em um **Sistema de Geração de Grades Escolares** composto por duas camadas bem definidas:

1. **Frontend (HTML5 + CSS3)**: Interface estática moderna com estilo **Dark Glassmorphism**, baseada em marcação semântica de HTML5 e estilização avançada com CSS3 (Flexbox, Grid, variáveis, gradientes e `backdrop-filter`), sem frameworks ou dependências. Utiliza fontes Google Fonts (*Plus Jakarta Sans* e *Fira Code*), formulário de upload de CSVs por categoria e modal interativo para visualização da grade gerada por **Turma** ou **Professor**.
2. **Backend (Python 3 + FastAPI + SQLite)**: API RESTful encarregada do roteamento assíncrono, sanitização de inputs contra scripts maliciosos (XSS), tratamento de cabeçalhos de segurança (CORS), persistência relacional no banco de dados SQLite via módulo nativo `sqlite3` com modo WAL ativo e o **motor de geração de grades** baseado em *backtracking*, com compatibilidade de exportação ao formato **FET (Free Timetable)**.

---

## 2. Estrutura Completa de Diretórios

```text
terceiro_Sistema/
├── api/                          # Backend Python
│   ├── .env                      # Variáveis de ambiente (PORT=3000, ORIGEM_PERMITIDA=*)
│   ├── requirements.txt          # Dependências do servidor Python (fastapi, uvicorn, etc.)
│   ├── iniciar_banco.py          # Script DDL de criação das tabelas no SQLite (autofet.db)
│   ├── main.py                   # Ponto de entrada do servidor Uvicorn (Porta 3000)
│   ├── src/
│   │   ├── app.py                # Configuração do FastAPI, CORS, rotas e estáticos
│   │   ├── server.py             # Script auxiliar de execução
│   │   ├── config/
│   │   │   └── conexao_banco.py  # Conexão SQLite com row_factory dict e modo WAL
│   │   ├── controladores/
│   │   │   └── grade_controlador.py # Regras de negócio da geração de grades
│   │   ├── rotas/
│   │   │   └── grade_rotas.py    # Rotas da API (/api/grades/*)
│   │   └── servicos/
│   │       ├── parser_csv.py     # Leitura e validação dos arquivos CSV
│   │       ├── validacao.py      # Sanitização e validação dos inputs (XSS)
│   │       ├── motor_grade.py    # Motor de alocação em backtracking
│   │       └── xml_fet.py        # Geração de XML e execução do FET
│   │
│   └── db/                       # Diretório do banco SQLite (runtime)
│       └── autofet.db            # Arquivo da base de dados local
│
├── frontend/                     # Frontend Estático (HTML5 + CSS3)
│   ├── index.html                # Página principal com marcação semântica HTML5
│   ├── css/
│   │   ├── estilos.css           # Estilos globais, variáveis e dark glassmorphism
│   │   ├── componentes.css       # Estilos de header, cards, formulário, modal e toast
│   │   └── responsivo.css        # Media queries para responsividade mobile/tablet
│   ├── js/
│   │   ├── app.js                # Interações da página (menu, modal, toast)
│   │   └── validacao_form.js     # Validação e envio do formulário de upload de CSVs
│   └── assets/
│       ├── fontes/               # Fontes do projeto (Plus Jakarta Sans, Fira Code)
│       └── imagens/              # Logo e imagens institucionais
│
├── doc/                          # Documentação técnica do projeto
│   ├── plano_landingpage_python.md   # ← Especificação oficial da arquitetura Python
│   ├── plano_landingpage_nodejs.md   # Histórico da versão legada em Node.js
│   └── escopo_do_projeto.md          # Escopo e visão geral do sistema
│
├── .gitignore                    # Especificação de arquivos ignorados pelo Git (.venv, etc.)
└── README.md                     # Guia de instalação e documentação oficial
```

---

## 3. Instruções de Ativação e Execução do Servidor Python e Frontend

### 3.1 Instalação das Dependências

Instalar pacotes do servidor backend Python:
```bash
cd api
python -m venv .venv
# No Windows:
.venv\Scripts\pip install -r requirements.txt
# No Linux/Mac:
# source .venv/bin/activate && pip install -r requirements.txt
```

O frontend em **HTML5 + CSS3** é 100% estático e não requer instalação de dependências nem compilação. Ele é servido diretamente pelo FastAPI a partir da pasta `frontend/`.

---

### 3.2 Executar o Projeto (Backend + Frontend Estático)

Como o frontend é estático e servido pelo próprio FastAPI, basta iniciar apenas o servidor Python, que disponibiliza a interface na porta **3000** e a API.

#### Passo 1: Iniciar o Servidor Backend (Python + FastAPI)
```bash
cd api
# Windows:
.venv\Scripts\python main.py
# Linux/Mac:
# .venv/bin/python main.py
```
> O servidor iniciará na porta **3000** (`http://localhost:3000`) servindo tanto a interface **HTML5 + CSS3** quanto a API.

#### Passo 2: Acessar no Navegador
- **Interface Frontend (HTML5 + CSS3):** [http://localhost:3000](http://localhost:3000)
- **API Python (Health Check):** [http://localhost:3000/api/health](http://localhost:3000/api/health)

---

### 3.3 Como Parar o Servidor e Liberar a Porta

Para encerrar o servidor no terminal, pressione **`Ctrl` + `C`**. Caso ocorra erro de porta ocupada (3000):

- **Windows (PowerShell):**
  ```powershell
  npx kill-port 3000
  ```
- **Linux / Mac (Terminal):**
  ```bash
  npx kill-port 3000
  ```

---

## 4. Modelagem do Banco de Dados (SQLite)

O banco de dados SQLite (`api/db/autofet.db`) é instanciado automaticamente pelo script `iniciar_banco.py` ao iniciar o servidor.

```sql
CREATE TABLE IF NOT EXISTS professores (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    nome                TEXT    NOT NULL UNIQUE,
    carga_minima        INTEGER DEFAULT 20,
    carga_maxima        INTEGER DEFAULT 40
);

CREATE TABLE IF NOT EXISTS turmas (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    nome                TEXT    NOT NULL UNIQUE,
    ano                 TEXT    NOT NULL,
    turno               TEXT    NOT NULL DEFAULT 'manha'
                                CHECK(turno IN ('manha','tarde','noite')),
    qtd_alunos          INTEGER DEFAULT 40
);

CREATE TABLE IF NOT EXISTS salas (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    nome                TEXT    NOT NULL UNIQUE,
    capacidade          INTEGER DEFAULT 40
);

CREATE TABLE IF NOT EXISTS disciplinas (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    nome                TEXT    NOT NULL,
    professor_id        INTEGER NOT NULL,
    turma_id            INTEGER NOT NULL,
    aulas_semanais      INTEGER NOT NULL DEFAULT 4,
    FOREIGN KEY (professor_id) REFERENCES professores(id),
    FOREIGN KEY (turma_id)     REFERENCES turmas(id)
);

CREATE TABLE IF NOT EXISTS restricoes (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    tipo                TEXT    NOT NULL
                                CHECK(tipo IN ('professor_dia','sala_fixa')),
    professor_id        INTEGER,
    turma_id            INTEGER,
    sala_id             INTEGER,
    dia_semana          TEXT,
    FOREIGN KEY (professor_id) REFERENCES professores(id),
    FOREIGN KEY (turma_id)     REFERENCES turmas(id),
    FOREIGN KEY (sala_id)      REFERENCES salas(id)
);

CREATE TABLE IF NOT EXISTS execucoes (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    criada_em           TEXT    DEFAULT (datetime('now','localtime')),
    status              TEXT    DEFAULT 'pendente'
                                CHECK(status IN ('pendente','processando','sucesso','erro')),
    resumo              TEXT,
    resultado_json      TEXT
);

CREATE INDEX IF NOT EXISTS idx_disc_prof ON disciplinas(professor_id);
CREATE INDEX IF NOT EXISTS idx_disc_turma ON disciplinas(turma_id);
```

> A conexão é feita em modo **WAL (Write-Ahead Logging)** com `row_factory` do tipo *dict* para retorno dos dados em formato de objetos (arquivo `conexao_banco.py`).

---

## 5. Endpoints da API RESTful

| Método | Rota | Descrição |
|---|---|---|
| `GET` | `/` | Servidor estático do frontend em HTML5 + CSS3 (`frontend/`) |
| `GET` | `/api/health` | Health Check do servidor Python (`{"sucesso": true, "mensagem": "API AutoFET funcionando!"}`) |
| `POST` | `/api/grades/upload` | Envio dos CSVs (professores, turmas, disciplinas, salas, restrições) com validação e sanitização |
| `GET` | `/api/grades/dados` | Listar os dados cadastrados no SQLite (professores, turmas, disciplinas, salas e restrições) |
| `POST` | `/api/grades/gerar` | Gerar uma nova grade escolar via motor de backtracking e salvar a execução |
| `GET` | `/api/grades/execucoes` | Listar o histórico de execuções da geração de grades |
| `GET` | `/api/grades/execucoes/{execucao_id}` | Obter os detalhes de uma execução (grade gerada em JSON) |
| `GET` | `/api/grades/exportar/{execucao_id}` | Exportar a grade gerada em arquivo CSV (download) |

---

## 6. Fluxo de Trabalho da Aplicação

1. **Importação via CSV** — Envio de arquivos CSV separados por categoria (professores, turmas, disciplinas, salas e restrições).
2. **Validação e Sanitização** — Verificação de integridade referencial, duplicatas e formatos, com sanitização contra XSS (`html.escape`).
3. **Motor de Cálculo** — Algoritmo de **backtracking** em Python que resolve conflitos de horários, respeita restrições de professores e aloca salas automaticamente.
4. **Exportação e Visualização** — Visualização da grade em tabela interativa por turma/professor e exportação em **CSV**, com compatibilidade ao formato **XML do FET** (`xml_fet.py`).

---

## 📜 Licença e Créditos

Projeto desenvolvido com fins acadêmicos e educacionais. Repositório oficial no GitHub:
🔗 [https://github.com/carlosdavidr-eng/testepython.git](https://github.com/carlosdavidr-eng/testepython.git)