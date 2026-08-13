# Plano de Arquitetura — Sistema Acadêmico em HTML5 + CSS3 + Python (FastAPI)

> **Idioma obrigatório:** 100% do código (variáveis, funções, tabelas, colunas, chaves JSON, rotas **e comentários**) em **português brasileiro**. Comentários devem descrever a lógica em PT-BR em toda função e bloco relevante.

---

## 1. Visão Geral da Arquitetura

O projeto consiste em um **Sistema Acadêmico Full Stack** composto por duas camadas bem definidas:

1. **Frontend (HTML5 + CSS3)**: Interface estática moderna com estilo **Dark Glassmorphism**, baseada em marcação semântica pura de HTML5 e estilização avançada com CSS3 (Flexbox, Grid, variáveis, gradientes e `backdrop-filter`), sem frameworks ou bibliotecas JavaScript. Utiliza fontes Google Fonts (*Plus Jakarta Sans* e *Fira Code*), visualizador de snippets de código e modal interativo para inspeção dos dados salvos no SQLite.
2. **Backend (Python 3 + FastAPI + SQLite)**: API RESTful encarregada do roteamento assíncrono, sanitização de inputs contra scripts maliciosos (XSS), tratamento de cabeçalhos de segurança (CORS) e persistência relacional no banco de dados SQLite via módulo nativo `sqlite3` com modo WAL ativo.

---

## 2. Estrutura Completa de Diretórios

```text
testereact/
├── api/                          # Backend Python
│   ├── .env                      # Variáveis de ambiente (PORT, ORIGEM_PERMITIDA)
│   ├── requirements.txt          # Dependências do servidor Python (fastapi, uvicorn, etc.)
│   ├── iniciar_banco.py          # Script DDL de criação da tabela de leads no SQLite
│   ├── main.py                   # Ponto de entrada do servidor Uvicorn (Porta 3000)
│   ├── src/
│   │   ├── app.py                # Configuração do FastAPI, CORS, rotas e estáticos
│   │   ├── server.py             # Script auxiliar de execução
│   │   ├── config/
│   │   │   └── conexao_banco.py  # Conexão SQLite com row_factory dict
│   │   ├── controladores/
│   │   │   └── lead_controlador.py# Regras de negócio da API
│   │   ├── rotas/
│   │   │   └── lead_rotas.py     # Rotas da API (/api/leads)
│   │   └── utilitarios/
│   │       └── validadores.py    # Sanitização e validação dos inputs
│   │
│   └── db/                       # Diretório do banco SQLite (runtime)
│       └── landing.db            # Arquivo da base de dados local
│
├── frontend/                     # Frontend Estático (HTML5 + CSS3)
│   ├── index.html                # Página principal com marcação semântica HTML5
│   ├── css/
│   │   ├── estilos.css           # Estilos globais, variáveis e dark glassmorphism
│   │   ├── componentes.css       # Estilos de header, cards, formulário, modal e toast
│   │   └── responsivo.css        # Media queries para responsividade mobile/tablet
│   ├── js/
│   │   ├── app.js                # Interações da página (menu, modal, toast)
│   │   └── validacao_form.js     # Máscara de telefone e validação do formulário
│   └── assets/
│       ├── fontes/               # Fontes do projeto (Plus Jakarta Sans, Fira Code)
│       └── imagens/              # Logo e imagens institucionais
│
├── doc/
│   ├── plano_landingpage_python.md   # ← Este documento
│   └── plano_landingpage_nodejs.md   # Histórico da versão legada em Node.js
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
.venv\Scripts\pip install -r requirements.txt
```

### 3.2 Execução do Frontend

O frontend em **HTML5 + CSS3** é 100% estático e não requer instalação de dependências nem build. Ele é servido diretamente pelo FastAPI a partir da pasta `frontend/` (estáticos), bastando iniciar o servidor:
```bash
cd api
python main.py
```

---

## 4. Modelagem do Banco de Dados (SQLite)

O banco de dados SQLite (`api/db/landing.db`) é instanciado automaticamente pelo script `iniciar_banco.py`.

### Tabela `leads`

```sql
CREATE TABLE IF NOT EXISTS leads (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    nome_completo       TEXT    NOT NULL,
    email               TEXT    NOT NULL,
    telefone_whatsapp   TEXT    NOT NULL,
    mensagem            TEXT    DEFAULT NULL,
    data_cadastro       TEXT    DEFAULT (datetime('now','localtime')),
    status_atendimento  TEXT    DEFAULT 'novo'
                                CHECK(status_atendimento IN ('novo','contatado','convertido','perdido'))
);

CREATE INDEX IF NOT EXISTS idx_leads_email ON leads(email);
CREATE INDEX IF NOT EXISTS idx_leads_status ON leads(status_atendimento);
```

---

## 5. Endpoints da API RESTful

| Método | Rota | Descrição |
|---|---|---|
| `GET` | `/` | Servidor estático do frontend em HTML5 + CSS3 (`frontend/`) |
| `GET` | `/api/health` | Health Check do servidor Python (`{"sucesso": true, "mensagem": "API funcionando!"}`) |
| `POST` | `/api/leads` | Cadastrar novo lead com validação e sanitização |
| `GET` | `/api/leads` | Listar leads cadastrados no SQLite com paginação (`pagina`, `limite`) |
