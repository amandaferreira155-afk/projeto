# Sistema de Gestão Hospitalar

**Hospital Regional Santa Catarina**

Aplicação web para gerenciamento do fluxo de atendimento hospitalar, com triagem por classificação de risco, controle de fila de espera, disponibilidade médica e acompanhamento do atendimento pelo paciente.

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Framework-000000?logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?logo=sqlite&logoColor=white)

---

## Sumário

1. [Visão Geral](#1-visão-geral)
2. [Funcionalidades](#2-funcionalidades)
3. [Regras de Negócio](#3-regras-de-negócio)
4. [Tecnologias](#4-tecnologias)
5. [Estrutura do Projeto](#5-estrutura-do-projeto)
6. [Instalação e Execução](#6-instalação-e-execução)
7. [Modelo de Dados](#7-modelo-de-dados)
8. [Testes](#8-testes)
9. [Segurança e Implantação](#9-segurança-e-implantação)
10. [Melhorias Futuras](#10-melhorias-futuras)

---

## 1. Visão Geral

O sistema organiza o atendimento em três etapas: **entrada e triagem**, **fila priorizada** e **atendimento com alta médica**. A prioridade segue o Protocolo de Manchester, e a chamada de pacientes é feita automaticamente conforme a gravidade e o tempo de espera, direcionando cada paciente a um médico disponível.

O sistema possui dois ambientes de acesso:

| Ambiente | Público | Finalidade |
|---|---|---|
| **Área da Equipe** | Médicos e enfermeiros | Triagem, chamada de pacientes, atendimento e alta |
| **Área do Paciente** | Pacientes | Check-in e acompanhamento do próprio status |

---

## 2. Funcionalidades

### 2.1 Área da Equipe

- **Autenticação por perfil:** login diferenciado para médicos e enfermeiros, utilizando CRM/registro ou nome e CPF.
- **Primeiro acesso:** cadastro de novos profissionais diretamente pela interface.
- **Triagem e registro de pacientes:** cadastro com classificação de risco (ver [Classificação de Risco](#31-classificação-de-risco)).
- **Chamada inteligente:** encaminha o próximo paciente prioritário a um médico disponível.
- **Finalização e alta médica:** registro de diagnóstico, histórico de altas e liberação automática do médico.
- **Suíte de testes integrada:** rota `/testes` para validar as regras de priorização e disponibilidade.

### 2.2 Área do Paciente

- **Auto check-in:** o paciente realiza sua própria entrada, recebendo classificação inicial **Verde** e um código único (ex.: `PAC-0001`).
- **Acompanhamento de status:** consulta por código de atendimento, ID ou nome, exibindo a situação atual e o diagnóstico, quando houver.

---

## 3. Regras de Negócio

### 3.1 Classificação de Risco

| Nível | Cor | Classificação | Prioridade |
|:---:|---|---|:---:|
| 1 | Vermelho | Emergência | Mais alta |
| 2 | Amarelo | Urgente | Intermediária |
| 3 | Verde | Pouco urgente | Mais baixa |

### 3.2 Critério de Chamada

1. Pacientes de **maior gravidade** são chamados primeiro.
2. Em caso de **empate** na prioridade, é chamado o paciente com **maior tempo de espera**.
3. O paciente é encaminhado somente a um médico com status **disponível**.
4. Ao registrar a alta, o médico é **liberado automaticamente** para um novo atendimento.

### 3.3 Status do Atendimento

| Status | Descrição |
|---|---|
| `Aguardando` | Paciente na fila de espera |
| `Em Atendimento` | Paciente sob atendimento médico |
| `Alta Médica` | Atendimento concluído, com diagnóstico registrado |

---

## 4. Tecnologias

| Camada | Tecnologia |
|---|---|
| Backend | Python 3, Flask |
| Banco de dados | SQLite 3 (criação automática de tabelas e suporte a chaves estrangeiras) |
| Frontend | HTML5 e templates Jinja2 (`templates/index.html`) |

---

## 5. Estrutura do Projeto

```text
projeto_hospital/
├── app.py              # Aplicação Flask e regras de negócio
├── hospital.db         # Banco SQLite (gerado na primeira execução)
├── README.md           # Documentação
└── templates/
    └── index.html      # Interface web
```

> **Nota:** se o `app.py` estiver em uma subpasta chamada `codigo/`, o banco de dados será localizado ou criado automaticamente em `../banco_de_dados/hospital.db`.

---

## 6. Instalação e Execução

### Pré-requisitos

- Python 3.8 ou superior
- `pip`

### Passo a passo

```bash
# 1. (Recomendado) Criar e ativar um ambiente virtual
python -m venv venv
source venv/bin/activate        # Linux/macOS
venv\Scripts\activate           # Windows

# 2. Instalar as dependências
pip install flask

# 3. Iniciar a aplicação
python app.py
```

Após a inicialização, acesse: **http://127.0.0.1:5000**

---

## 7. Modelo de Dados

As tabelas são criadas automaticamente na primeira execução.

### `profissionais`

| Campo | Descrição |
|---|---|
| `crm` | Chave primária (CRM/registro) |
| `nome` | Nome do profissional |
| `especialidade` | Especialidade |
| `cpf` | CPF do profissional |
| `perfil` | `MEDICO` ou `ENFERMEIRA` |
| `disponivel` | `1` (disponível) ou `0` (ocupado) |

### `pacientes`

| Campo | Descrição |
|---|---|
| `id` | Chave primária |
| `codigo` | Código de atendimento (ex.: `PAC-0001`) |
| `nome` | Nome do paciente |
| `idade` | Idade |
| `sintomas` | Sintomas relatados |
| `prioridade` | Classificação de risco (1, 2 ou 3) |
| `status` | `Aguardando`, `Em Atendimento` ou `Alta Médica` |
| `hora_entrada` | Data e hora de entrada |
| `medico_crm` | CRM do médico responsável (chave estrangeira) |
| `diagnostico` | Diagnóstico registrado na alta |

---

## 8. Testes

A rota `/testes` executa a validação das principais regras de negócio:

- ordem de priorização por gravidade e tempo de espera;
- controle de disponibilidade dos médicos.

---

## 9. Segurança e Implantação

**Chave secreta.** Em desenvolvimento, é utilizada uma `SECRET_KEY` padrão. Em produção, defina uma chave própria antes de iniciar o servidor:

```bash
export SECRET_KEY="sua-chave-secreta-segura"
```

**Recomendações para produção:**

- desativar o modo `debug=True`;
- utilizar um servidor WSGI, como Gunicorn ou Waitress;
- servir a aplicação por HTTPS;
- por tratar dados de saúde e CPF, adequar o tratamento de dados à **LGPD** (Lei nº 13.709/2018).

---

## 10. Melhorias Futuras

Sugestões de evolução do projeto:

- armazenamento de senhas com hash em vez de autenticação apenas por CPF;
- painel de chamada em tempo real para a sala de espera;
- relatórios de tempo médio de espera e volume de atendimentos;
- inclusão da classificação Laranja (Muito Urgente) e Azul (Não Urgente) do Protocolo de Manchester;
- contêinerização com Docker.

---

**Hospital Regional Santa Catarina** — Sistema de Gestão Hospitalar'