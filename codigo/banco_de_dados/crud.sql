-- Consultas e comandos utilizados pelo Flask.
-- Cada bloco começa com -- name: identificador

-- name: listar_profissionais
SELECT * FROM profissionais ORDER BY nome;

-- name: buscar_profissional_registro_ou_nome
SELECT * FROM profissionais
WHERE upper(registro) = upper(?) OR lower(nome) = lower(?)
LIMIT 1;

-- name: inserir_profissional
INSERT INTO profissionais (registro, nome, cpf, especialidade, perfil)
VALUES (?, ?, ?, ?, ?);

-- name: listar_pacientes
SELECT p.*, pr.registro AS profissional_registro,
       pr.nome AS profissional_nome,
       pr.especialidade AS profissional_especialidade
FROM pacientes p
LEFT JOIN profissionais pr ON pr.id = p.profissional_id
ORDER BY p.id;

-- name: buscar_paciente_login
SELECT * FROM pacientes
WHERE lower(codigo) = lower(?) OR CAST(id AS TEXT) = ? OR lower(nome) = lower(?)
LIMIT 1;

-- name: inserir_paciente
INSERT INTO pacientes (nome, idade, sintomas, prioridade, hora_entrada)
VALUES (?, ?, ?, ?, ?);

-- name: atualizar_codigo_paciente
UPDATE pacientes SET codigo = ? WHERE id = ?;

-- name: proximo_paciente
SELECT * FROM pacientes
WHERE status = 'Aguardando'
ORDER BY prioridade ASC, id ASC
LIMIT 1;

-- name: profissional_disponivel
SELECT * FROM profissionais
WHERE perfil = 'MEDICO' AND disponivel = 1
ORDER BY id
LIMIT 1;

-- name: iniciar_atendimento
UPDATE pacientes
SET status = 'Em Atendimento', profissional_id = ?
WHERE id = ? AND status = 'Aguardando';

-- name: ocupar_profissional
UPDATE profissionais SET disponivel = 0 WHERE id = ?;

-- name: finalizar_paciente
UPDATE pacientes
SET status = 'Alta Médica', diagnostico = ?
WHERE id = ? AND status = 'Em Atendimento';

-- name: liberar_profissional
UPDATE profissionais SET disponivel = 1 WHERE id = ?;

-- name: contar_altas
SELECT COUNT(*) AS total FROM pacientes WHERE status = 'Alta Médica';
