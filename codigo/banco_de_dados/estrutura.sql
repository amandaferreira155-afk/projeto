PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS profissionais (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    registro TEXT NOT NULL UNIQUE,
    nome TEXT NOT NULL,
    cpf TEXT NOT NULL,
    especialidade TEXT NOT NULL DEFAULT 'Clínica Geral',
    perfil TEXT NOT NULL CHECK (perfil IN ('MEDICO', 'ENFERMEIRA')),
    disponivel INTEGER NOT NULL DEFAULT 1 CHECK (disponivel IN (0, 1)),
    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS pacientes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo TEXT UNIQUE,
    nome TEXT NOT NULL,
    idade INTEGER NOT NULL CHECK (idade BETWEEN 0 AND 130),
    sintomas TEXT NOT NULL,
    prioridade INTEGER NOT NULL CHECK (prioridade IN (1, 2, 3)),
    status TEXT NOT NULL DEFAULT 'Aguardando'
        CHECK (status IN ('Aguardando', 'Em Atendimento', 'Alta Médica')),
    profissional_id INTEGER,
    diagnostico TEXT,
    hora_entrada TEXT NOT NULL,
    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (profissional_id) REFERENCES profissionais(id)
);

CREATE INDEX IF NOT EXISTS idx_pacientes_fila
ON pacientes(status, prioridade, id);

CREATE INDEX IF NOT EXISTS idx_pacientes_profissional
ON pacientes(profissional_id);
