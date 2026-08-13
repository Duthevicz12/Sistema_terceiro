import os
import sqlite3

def inicializar_banco():
    caminho_base = os.path.dirname(os.path.abspath(__file__))
    pasta_db = os.path.join(caminho_base, 'db')
    os.makedirs(pasta_db, exist_ok=True)
    caminho_banco = os.path.join(pasta_db, 'autofet.db')

    conexao = sqlite3.connect(caminho_banco)
    cursor = conexao.cursor()

    cursor.executescript('''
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
    ''')

    conexao.commit()
    conexao.close()
    print("Tabelas AutoFET criadas/verificadas com sucesso.")

if __name__ == "__main__":
    inicializar_banco()
