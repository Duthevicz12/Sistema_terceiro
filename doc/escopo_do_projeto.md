#  Escopo do Projeto: Sistema Automatizado de Grades Escolares (FET Wrapper)

## 1. Visão Geral do Projeto
- **Nome Provisório:** AutoFET / Gerenciador Inteligente de Grades
- **Objetivo:** Permitir que gestores escolares façam o upload de dados via arquivos CSV (professores, turmas, disciplinas, salas e restrições) para gerar automaticamente a grade de horários utilizando o algoritmo de código aberto do FET, exportando o resultado de forma limpa e visual.
- **Público-Alvo:** Coordenadores pedagógicos, diretores e secretarias de escolas de pequeno e médio porte.

---

## 2. Requisitos Funcionais (O que o sistema fará)

### 2.1. Módulo de Importação (CSV)
Upload de arquivos CSV separados por categorias:
- **Professores:** Nome, carga horária máxima/mínima, indisponibilidades.
- **Turmas/Séries:** Nome da turma, anos, turnos.
- **Disciplinas:** Nome da matéria, quantidade de aulas semanais.
- **Salas de Aula:** Capacidade, restrições de laboratório/espaço.

### 2.2. Módulo de Validação de Dados
- Verificação de erros comuns antes de enviar para o FET (ex: professor alocado em duas turmas no mesmo horário, soma de aulas incorreta).
- Mensagens de alerta claras para o usuário corrigir o CSV.

### 2.3. Módulo de Integração com o FET (Core)
- Conversão automática dos dados validados para o formato XML exigido pelo FET.
- Execução do FET via linha de comando (`CLI`) em segundo plano.
- Monitoramento do status de processamento (sucesso, falha ou timeout do algoritmo).

### 2.4. Módulo de Exportação e Visualização
- Leitura do arquivo XML gerado pelo FET e conversão para formatos amigáveis.
- Visualização da grade por **Turma** e por **Professor** em formato de tabela interativa.
- Exportação final em PDF (pronto para impressão) e planilhas (Excel/CSV).

---

## 3. Arquitetura e Fluxo de Dados

1. **Entrada:** O usuário envia os CSVs pela interface web.
2. **Processamento (Backend):** O sistema lê os arquivos, valida as chaves estrangeiras (ex: a disciplina pertence a um professor válido) e monta o arquivo XML estruturado do FET.
3. **Execução:** O backend aciona o executável do FET no servidor para processar a grade.
4. **Saída:** O FET devolve o XML com a grade pronta. O backend lê esse XML e renderiza na tela para o usuário.

---

## 4. Sugestão de Pilha Tecnológica (Tech Stack)

- **Backend:** **Python** (com **FastAPI** ou **Django**). Ideal por possuir excelentes bibliotecas para manipulação de dados (*Pandas*) e facilidade para interagir com arquivos XML e processos de linha de comando.
- **Motor de Cálculo:** **FET (Free Timetable)** rodando em modo CLI (Command Line Interface) no servidor.
- **Banco de Dados:** **PostgreSQL** ou **SQLite** (para salvar o histórico de grades geradas, usuários e dados temporários).
- **Frontend:** **HTML5 + CSS3** (puro e sem frameworks, para uma interface leve, rápida e de fácil manutenção, podendo evoluir para React/Next.js ou Vue.js conforme a complexidade crescer).

---

## 5. Fases de Desenvolvimento (Roadmap)

- **Fase 1 (MVP - Produto Mínimo Viável):** Foco no "core". Um script em Python que lê um CSV simples, gera o XML básico do FET, roda no terminal e exporta o resultado.
- **Fase 2 (Interface Web):** Criação de telas para upload de arquivos e visualização do status de processamento.
- **Fase 3 (Visualização e Relatórios):** Desenvolvimento das tabelas dinâmicas de horários e exportação em PDF.
- **Fase 4 (Regras Avançadas):** Inclusão de restrições complexas do FET (como preferência de janelas, dias livres de professores, etc.) através de parâmetros opcionais no CSV.