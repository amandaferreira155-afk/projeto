
# Devolutiva formativa — Atividades 01 e 02 da SA

**Estudante:** Amanda  
**Turma:** Rio Negrinho — Tarde  
**UC:** Programação de Aplicativos  
**Projeto:** Sistema de Gestão e Triagem Hospitalar  
**Referência da avaliação:** 26/11/2026  

---

## Atividade 01 — Desenvolvimento do código Python

### Pontos positivos

- Aplicação de programação orientada a objetos.
- Utilização das classes `Paciente`, `Medico` e `Hospital`.
- Organização do código em funções e métodos.
- Cadastro de médicos e pacientes.
- Implementação de fila de atendimento por prioridade.
- Registro de atendimento e alta médica.
- Validação de dados e tratamento de exceções.
- Utilização de comentários e docstrings.
- Implementação de cinco blocos de testes automatizados.

### Oportunidades de melhoria

1. Executar os testes automatizados e registrar os resultados.
2. Demonstrar o funcionamento das principais regras de negócio.
3. Compreender a relação entre as classes, seus atributos e métodos.
4. Documentar as funcionalidades disponíveis no programa.
5. Explicar como executar o código Python a partir de um ambiente limpo.

---

## Atividade 02 — Interface do aplicativo

### Pontos positivos

- Criação de uma interface web organizada.
- Separação dos arquivos HTML, CSS e JavaScript.
- Implementação de formulários e telas de login.
- Desenvolvimento de diferentes perfis de acesso.
- Cadastro e visualização de pacientes.
- Utilização de tabelas e elementos visuais.
- Validação de informações.
- Documentação dos principais blocos de código.

### Correções e oportunidades de melhoria

#### 1. Integração entre a interface e o Python

Atualmente, o código Python funciona pelo terminal, enquanto a interface utiliza regras de negócio implementadas em JavaScript.

As duas aplicações ainda funcionam de forma independente.

**Sugestão de melhoria:**

Utilizar Flask para conectar a interface HTML às funções e classes desenvolvidas em Python.

O Python deverá processar as regras de negócio, enquanto o HTML deverá apresentar os resultados ao usuário.

Evite manter duas implementações diferentes da mesma funcionalidade.

#### 2. Segurança e autenticação

A autenticação atual é simulada no navegador.

Em uma aplicação real, as permissões precisam ser verificadas pelo servidor.

Recomendações:

- Não utilizar CPF como senha.
- Não armazenar senhas em texto simples.
- Validar os dados recebidos pelo Python.
- Utilizar exclusivamente informações fictícias nos testes.
- Evitar inserir dados fornecidos pelo usuário diretamente em `innerHTML`.

O sistema é uma simulação educacional e não deve ser utilizado para atendimento clínico real.

#### 3. Integração com o banco de dados

Utilizar SQLite para armazenar os registros do sistema.

Implementar, em pelo menos uma entidade, as operações:

- INSERT — Cadastro.
- SELECT — Consulta.
- UPDATE — Alteração.
- DELETE — Exclusão.

Os registros devem permanecer disponíveis após reiniciar o sistema.

#### 4. Atualização da documentação

O arquivo `README.md` deve apresentar:

- Nome e objetivo do projeto.
- Autor.
- Tecnologias utilizadas.
- Requisitos e dependências.
- Instruções de instalação.
- Instruções de execução.
- Funcionalidades disponíveis.
- Organização das pastas.
- Limitações conhecidas.

A documentação deve permitir que outro desenvolvedor execute o projeto sem depender de explicações verbais.

## Testes recomendados

| Teste | Resultado esperado |
|---|---|
| Cadastrar médico com CRM duplicado | Impedir duplicidade |
| Cadastrar paciente com idade negativa | Rejeitar entrada inválida |
| Registrar pacientes com prioridades diferentes | Ordenar corretamente a fila |
| Finalizar atendimento | Liberar o médico responsável |
| Cadastrar dados pela interface após integração | Processar os dados pelo Python |
| Reiniciar após integração com SQLite | Manter os registros cadastrados |

## Checklist para a entrega final

- [ ] Integrar a interface ao Python.
- [ ] Implementar a persistência no banco de dados.
- [ ] Validar as informações recebidas.
- [ ] Organizar e documentar o código.
- [ ] Atualizar o README.
- [ ] Executar os testes.
- [ ] Corrigir os problemas identificados.
- [ ] Publicar as alterações no GitHub.

## Mensagem final

Amanda, seu projeto apresenta uma estrutura organizada, com aplicação de programação orientada a objetos, validações e testes automatizados.

A interface demonstra uma evolução importante na construção do sistema.

O principal objetivo agora é integrar essas funcionalidades em uma única aplicação, garantindo a comunicação entre Python, HTML, CSS e banco de dados.

É fundamental compreender e conseguir explicar as funcionalidades implementadas, além de demonstrar seu funcionamento.

---
