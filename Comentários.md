# Devolutiva formativa — B4 da SA

**Estudante:** Amanda  
**Turma:** Rio Negrinho — Tarde  
**Unidade Curricular:** Programação de Aplicativos  
**Projeto:** Sistema de Gestão e Triagem Hospitalar  
**Atividade:** Banco de dados e operações CRUD  
**Referência da revisão:** 02/12/2026  
**Arquivos analisados:** `app.py`, `banco_de_dados/crud.sql` e `banco_de_dados/estrutura.sql`

## O que você já conseguiu desenvolver

Amanda, na devolutiva anterior, foi identificado que o código Python e a interface funcionavam de maneira independente.

Nesta etapa, o projeto apresenta Flask e SQLite integrados ao fluxo de cadastro e atendimento hospitalar.

O banco passou a representar não apenas os pacientes cadastrados, mas também a organização da fila e a disponibilidade dos profissionais.

Pontos positivos identificados:

- Criação de tabelas destinadas a pacientes e profissionais.
- Organização dos comandos SQL em arquivos específicos.
- Identificação das consultas por nomes, facilitando sua reutilização.
- Seleção de pacientes de acordo com a prioridade.
- Consulta de profissionais disponíveis.
- Atualização da situação dos atendimentos.
- Registro de alta médica.
- Existência de funções destinadas à realização de testes.

## Comparação com a devolutiva anterior

### 1. Integração com o banco de dados — ATENDIDO

O SQLite está incorporado ao código Python.

### 2. Integração da lógica hospitalar — EVOLUÇÃO IDENTIFICADA

As operações SQL passaram a representar diferentes etapas do atendimento.

### 3. Implementação completa do CRUD — PARCIALMENTE ATENDIDO

Existem operações de cadastro, consulta e atualização.

Não foi identificada uma operação DELETE no arquivo CRUD analisado.

### 4. Testes automatizados — A DEMONSTRAR

O projeto possui funções de teste. É necessário executar essas funções e apresentar os resultados.

## O que precisa ser corrigido

### 5. Garantir a consistência das operações de atendimento

Quando um paciente inicia um atendimento, duas informações precisam ser modificadas:

- A situação do paciente.
- A disponibilidade do profissional.

Caso apenas uma dessas alterações seja realizada, o sistema poderá apresentar informações inconsistentes.

**Como melhorar:** realizar as duas operações dentro da mesma transação.

Se uma operação falhar, a outra deverá ser desfeita por meio de rollback.

### 6. Completar o CRUD sem comprometer o histórico

Em um sistema hospitalar, não é adequado excluir indiscriminadamente registros que possuem atendimentos associados.

**Como melhorar:** implementar a exclusão de registros fictícios que ainda não possuem atendimento ou utilizar uma regra documentada de inativação.

### 7. Proteger as informações utilizadas nos testes

Utilize exclusivamente dados fictícios para demonstrar o funcionamento da aplicação.

O projeto possui finalidade educacional e não deve ser utilizado como ferramenta real de triagem clínica.

## Testes recomendados

| Teste | Resultado esperado |
|---|---|
| Cadastrar pacientes com prioridades diferentes | A fila respeita a ordem definida |
| Iniciar um atendimento | O paciente muda de situação e o profissional fica indisponível |
| Finalizar um atendimento | A alta é registrada e o profissional fica disponível |
| Simular falha durante uma atualização | O banco não fica parcialmente atualizado |
| Reiniciar a aplicação | A fila e os registros permanecem disponíveis |

## Prioridades para a próxima versão

- [ ] Demonstrar a transação de atendimento.
- [ ] Completar uma operação segura de exclusão.
- [ ] Executar os testes existentes.
- [ ] Documentar as regras de prioridade.
- [ ] Atualizar as instruções de instalação.

## Mensagem final

Amanda, o avanço mais importante desta entrega foi conectar o armazenamento ao próprio processo de atendimento hospitalar.

Na apresentação final, procure explicar por que a disponibilidade de um profissional e a situação de um paciente não devem ser atualizadas independentemente.

Essa compreensão demonstra que você está utilizando o banco de dados para representar regras de negócio, e não apenas para armazenar informações.
