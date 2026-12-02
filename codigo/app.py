from datetime import datetime
from urllib.parse import quote
from flask import Flask, redirect, render_template_string, request, url_for

# ==========================================================================
# Regras de Negócio e Domínio
# ==========================================================================

PRIORIDADES: dict[int, str] = {
    1: "Vermelho - Emergência",
    2: "Amarelo - Urgente",
    3: "Verde - Pouco Urgente",
}


class ErroHospitalar(Exception):
    """Exceção personalizada para regras de negócio do hospital."""


class Paciente:
    """Representa um paciente atendido na unidade hospitalar."""

    def __init__(self, id_paciente: int, nome: str, idade: int, sintomas: str, prioridade: int):
        if not nome or not nome.strip():
            raise ErroHospitalar("O nome do paciente não pode estar vazio.")
        if not isinstance(idade, int) or isinstance(idade, bool) or idade < 0 or idade > 130:
            raise ErroHospitalar("Idade inválida. Informe um valor entre 0 e 130 anos.")
        if not sintomas or not sintomas.strip():
            raise ErroHospitalar("A descrição dos sintomas é obrigatória.")
        if prioridade not in PRIORIDADES:
            raise ErroHospitalar(
                "Prioridade inválida. Escolha 1 (Vermelho), 2 (Amarelo) ou 3 (Verde)."
            )

        self.id = id_paciente
        self.codigo = f"PAC-{id_paciente:04d}"
        self.nome = nome.strip()
        self.idade = idade
        self.sintomas = sintomas.strip()
        self.prioridade = prioridade
        self.status = "Aguardando"
        self.hora_entrada = datetime.now().strftime("%H:%M:%S")
        self.medico_responsavel: Medico | None = None
        self.diagnostico: str | None = None

    @property
    def risco_label(self) -> str:
        return PRIORIDADES[self.prioridade]

    def __str__(self) -> str:
        return (
            f"[ID {self.id}] {self.nome} ({self.idade} anos) | "
            f"Risco: {self.risco_label} | Status: {self.status}"
        )


class Medico:
    """Representa um profissional médico disponível para atendimento."""

    def __init__(
        self,
        crm: str,
        nome: str,
        especialidade: str,
        cpf: str = "000.000.000-00",
        perfil: str = "MEDICO",
    ):
        if not crm or not crm.strip():
            raise ErroHospitalar("O CRM do médico é obrigatório.")
        if not nome or not nome.strip():
            raise ErroHospitalar("O nome do médico não pode estar vazio.")

        self.crm = crm.strip().upper()
        self.nome = nome.strip()
        self.especialidade = (
            especialidade.strip() if especialidade and especialidade.strip() else "Clínica Geral"
        )
        self.cpf = cpf.strip()
        self.perfil = perfil.strip().upper() if perfil else "MEDICO"
        self.disponivel = True

    @property
    def estado(self) -> str:
        return "Disponível" if self.disponivel else "Em atendimento"

    def __str__(self) -> str:
        return f"Dr(a). {self.nome} (CRM: {self.crm} - {self.especialidade}) [{self.estado}]"


class Hospital:
    """Gerencia o fluxo de pacientes, médicos e atendimentos."""

    def __init__(self, nome: str):
        self.nome = nome
        self.pacientes: list[Paciente] = []
        self.medicos: list[Medico] = []
        self.historico_altas: list[str] = []
        self._contador_pacientes = 1

    def cadastrar_medico(
        self,
        crm: str,
        nome: str,
        especialidade: str = "Clínica Geral",
        cpf: str = "000.000.000-00",
        perfil: str = "MEDICO",
    ) -> Medico:
        crm_limpo = crm.strip().upper()
        for medico in self.medicos:
            if medico.crm == crm_limpo:
                raise ErroHospitalar(f"Já existe um médico cadastrado com o CRM {crm_limpo}.")

        novo_medico = Medico(crm_limpo, nome, especialidade, cpf, perfil)
        self.medicos.append(novo_medico)
        return novo_medico

    def registrar_paciente(
        self, nome: str, idade: int, sintomas: str, prioridade: int
    ) -> Paciente:
        paciente = Paciente(self._contador_pacientes, nome, idade, sintomas, prioridade)
        self.pacientes.append(paciente)
        self._contador_pacientes += 1
        return paciente

    def obter_fila_espera(self) -> list[Paciente]:
        aguardando = [p for p in self.pacientes if p.status == "Aguardando"]
        return sorted(aguardando, key=lambda p: (p.prioridade, p.id))

    def chamar_proximo_paciente(self) -> tuple[Paciente, Medico]:
        fila = self.obter_fila_espera()
        if not fila:
            raise ErroHospitalar("Não há pacientes aguardando na fila de triagem.")

        medico_livre = next((m for m in self.medicos if m.disponivel), None)
        if not medico_livre:
            raise ErroHospitalar(
                "Nenhum médico disponível no momento. Aguarde a liberação de um consultório."
            )

        paciente = fila[0]
        paciente.status = "Em Atendimento"
        paciente.medico_responsavel = medico_livre
        medico_livre.disponivel = False
        return paciente, medico_livre

    def finalizar_atendimento(self, id_paciente: int, diagnostico: str) -> Paciente:
        paciente = next((p for p in self.pacientes if p.id == id_paciente), None)
        if not paciente:
            raise ErroHospitalar(f"Paciente com ID {id_paciente} não encontrado.")
        if paciente.status != "Em Atendimento":
            raise ErroHospitalar(f"O paciente {paciente.nome} não está em atendimento ativo.")

        medico = paciente.medico_responsavel
        if medico:
            medico.disponivel = True

        paciente.status = "Alta Médica"
        nota = diagnostico.strip() if diagnostico and diagnostico.strip() else (
            "Atendimento concluído sem observações."
        )
        paciente.diagnostico = nota
        registro = (
            f"Paciente: {paciente.nome} (ID {paciente.id}) | "
            f"Médico: Dr(a). {medico.nome} | Diagnóstico: {nota}"
        )
        self.historico_altas.append(registro)
        return paciente


def executar_testes_suite() -> str:
    """Executa os 5 blocos de teste do sistema hospitalar."""
    hosp_teste = Hospital("Hospital Teste")

    hosp_teste.cadastrar_medico("12345-SC", "Ana Silva", "Emergencista")
    try:
        hosp_teste.cadastrar_medico("12345-SC", "Outro Nome", "Pediatria")
        raise AssertionError("Deveria bloquear CRM duplicado.")
    except ErroHospitalar:
        pass

    p_verde = hosp_teste.registrar_paciente("Carlos", 30, "Dor leve no braço", 3)
    p_vermelho = hosp_teste.registrar_paciente("Mariana", 55, "Dor torácica intensa", 1)

    paciente_chamado, medico_alocado = hosp_teste.chamar_proximo_paciente()
    assert paciente_chamado.id == p_vermelho.id
    assert not medico_alocado.disponivel

    try:
        hosp_teste.chamar_proximo_paciente()
        raise AssertionError("Deveria impedir chamada sem médicos disponíveis.")
    except ErroHospitalar:
        pass

    hosp_teste.finalizar_atendimento(p_vermelho.id, "Medicação administrada, quadro estável.")
    assert medico_alocado.disponivel
    assert p_verde.status == "Aguardando"

    entradas_invalidas = [
        ("", 25, "Febre", 2),
        ("João", -5, "Febre", 2),
        ("João", 25, "Febre", 9),
    ]
    for nome, idade, sintoma, prio in entradas_invalidas:
        try:
            hosp_teste.registrar_paciente(nome, idade, sintoma, prio)
            raise AssertionError("Deveria rejeitar entrada inválida.")
        except ErroHospitalar:
            pass

    return "Todos os 5 blocos de teste passaram com sucesso!"


# ==========================================================================
# Template HTML + CSS (Sem JavaScript)
# ==========================================================================

TEMPLATE_HTML = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Sistema Hospitalar - Flask</title>
  <style>
    :root {
      --bg: #f1f5f9;
      --card: #ffffff;
      --primary: #1e3a8a;
      --accent: #2563eb;
      --danger: #dc2626;
      --success: #16a34a;
      --dark: #334155;
      --text: #1e293b;
      --muted: #64748b;
      --border: #cbd5e1;
    }

    * {
      box-sizing: border-box;
      font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    }

    body {
      margin: 0;
      background-color: var(--bg);
      color: var(--text);
    }

    .login-wrapper {
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 16px;
      background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 100%);
    }

    .login-card {
      background-color: var(--card);
      width: 100%;
      max-width: 440px;
      padding: 28px;
      border-radius: 10px;
      box-shadow: 0 10px 25px rgba(0, 0, 0, 0.2);
    }

    .login-card h1 {
      margin: 0 0 6px;
      font-size: 1.4rem;
      color: var(--primary);
      text-align: center;
    }

    .login-sub {
      margin: 0 0 18px;
      font-size: 0.88rem;
      color: var(--muted);
      text-align: center;
    }

    .divisor {
      border: 0;
      border-top: 1px solid var(--border);
      margin: 16px 0;
    }

    details summary {
      cursor: pointer;
      font-weight: 700;
      background-color: var(--dark);
      color: #ffffff;
      padding: 9px 14px;
      border-radius: 6px;
      text-align: center;
      list-style: none;
    }

    details[open] summary {
      margin-bottom: 12px;
    }

    header {
      background-color: var(--primary);
      color: #ffffff;
      padding: 14px 24px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
    }

    header h1 {
      margin: 0;
      font-size: 1.2rem;
    }

    header small {
      color: #cbd5e1;
      font-size: 0.84rem;
    }

    .header-actions {
      display: flex;
      gap: 8px;
      align-items: center;
      flex-wrap: wrap;
    }

    button, .btn-link {
      border: none;
      border-radius: 6px;
      padding: 8px 14px;
      font-weight: 600;
      cursor: pointer;
      color: #ffffff;
      text-decoration: none;
      display: inline-block;
      font-size: 0.9rem;
    }

    .btn-primary { background-color: var(--accent); width: 100%; }
    .btn-danger { background-color: var(--danger); }
    .btn-success { background-color: var(--success); }
    .btn-dark { background-color: var(--dark); }
    .full { width: 100%; }
    .btn-outline {
      background-color: transparent;
      border: 1px solid #ffffff;
    }

    .container {
      max-width: 1220px;
      margin: 20px auto;
      padding: 0 16px;
      display: grid;
      grid-template-columns: 320px 1fr;
      gap: 20px;
    }

    .container.modo-paciente {
      grid-template-columns: 1fr;
      max-width: 680px;
    }

    @media (max-width: 860px) {
      .container {
        grid-template-columns: 1fr;
      }
    }

    .card {
      background-color: var(--card);
      border-radius: 8px;
      padding: 16px;
      box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
      margin-bottom: 16px;
      overflow-x: auto;
    }

    .card h2 {
      margin: 0 0 12px;
      font-size: 1rem;
      color: var(--primary);
      border-bottom: 1px solid var(--border);
      padding-bottom: 6px;
    }

    label {
      display: block;
      font-size: 0.85rem;
      font-weight: 600;
      margin-bottom: 4px;
    }

    input,
    select {
      width: 100%;
      padding: 8px;
      margin-bottom: 10px;
      border: 1px solid var(--border);
      border-radius: 5px;
      font-size: 0.9rem;
    }

    .ficha-individual {
      background-color: #f8fafc;
      border: 1px solid var(--border);
      border-left: 4px solid var(--accent);
      border-radius: 6px;
      padding: 16px;
      line-height: 1.8;
      font-size: 0.95rem;
    }

    .codigo-destaque {
      background-color: #e0e7ff;
      color: var(--primary);
      padding: 2px 8px;
      border-radius: 4px;
      font-family: monospace;
      font-weight: 700;
      font-size: 1rem;
    }

    .stats {
      background-color: #e0e7ff;
      padding: 10px;
      border-radius: 6px;
      font-weight: 600;
      font-size: 0.85rem;
      color: var(--primary);
      text-align: center;
    }

    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 0.88rem;
    }

    th,
    td {
      text-align: left;
      padding: 9px 8px;
      border-bottom: 1px solid var(--border);
    }

    th {
      background-color: #f8fafc;
      color: var(--muted);
      font-weight: 700;
    }

    .badge {
      padding: 3px 8px;
      border-radius: 12px;
      font-size: 0.78rem;
      font-weight: 700;
      color: #ffffff;
      display: inline-block;
    }

    .p-1 { background-color: #dc2626; }
    .p-2 { background-color: #d97706; }
    .p-3 { background-color: #16a34a; }

    .sigilo {
      color: var(--muted);
      font-style: italic;
      font-size: 0.83rem;
    }

    .sintoma-medico {
      color: #0f172a;
      font-weight: 600;
    }

    .alerta {
      padding: 10px 14px;
      border-radius: 6px;
      margin-bottom: 14px;
      font-size: 0.9rem;
      font-weight: 500;
    }

    .alerta.erro {
      background-color: #fee2e2;
      color: #991b1b;
      border: 1px solid #fca5a5;
    }

    .alerta.ok {
      background-color: #dcfce7;
      color: #166534;
      border: 1px solid #86efac;
    }

    .alta-form {
      display: flex;
      gap: 6px;
      align-items: center;
    }

    .alta-form input {
      margin-bottom: 0;
      padding: 6px 8px;
      min-width: 140px;
    }
  </style>
</head>
<body>

{% if not sessao %}
  <!-- TELA DE LOGIN -->
  <section class="login-wrapper">
    <div class="login-card">
      <h1>Hospital Regional</h1>
      <p class="login-sub">Identificação individual por perfil (Flask)</p>

      {% if erro %}
        <div class="alerta erro">{{ erro }}</div>
      {% endif %}
      {% if mensagem %}
        <div class="alerta ok">{{ mensagem }}</div>
      {% endif %}

      <form method="post" action="{{ url_for('login') }}">
        <label for="loginPerfil">Perfil de Acesso *</label>
        <select id="loginPerfil" name="perfil" required>
          <option value="MEDICO" {% if perfil_selecionado == 'MEDICO' %}selected{% endif %}>Médico</option>
          <option value="ENFERMEIRA" {% if perfil_selecionado == 'ENFERMEIRA' %}selected{% endif %}>Enfermeira</option>
          <option value="PACIENTE" {% if perfil_selecionado == 'PACIENTE' %}selected{% endif %}>Paciente</option>
        </select>

        <label for="loginUsuario">Nome, CRM ou Código (se Paciente) *</label>
        <input type="text" id="loginUsuario" name="usuario" placeholder="Ex: 9876-SC, Roberto Mendes ou PAC-0001" required />

        <label for="loginSenha">Senha (CPF - opcional para Paciente)</label>
        <input type="password" id="loginSenha" name="senha" placeholder="Digite seu CPF" />

        <button type="submit" class="btn-primary">Entrar no Sistema</button>
      </form>

      <hr class="divisor" />

      <!-- PRIMEIRO ACESSO: EQUIPE -->
      <details>
        <summary>Primeiro Acesso? Cadastrar Profissional</summary>
        <form method="post" action="{{ url_for('primeiro_acesso_equipe') }}">
          <label for="cadEqPerfil">Cargo *</label>
          <select id="cadEqPerfil" name="perfil" required>
            <option value="MEDICO">Médico</option>
            <option value="ENFERMEIRA">Enfermeira</option>
          </select>

          <label for="cadEqRegistro">CRM / Registro *</label>
          <input type="text" id="cadEqRegistro" name="registro" placeholder="Ex: 12345-SC" required />

          <label for="cadEqNome">Nome Completo *</label>
          <input type="text" id="cadEqNome" name="nome" placeholder="Ex: Lucas Rocha" required />

          <label for="cadEqCpf">CPF (Senha de Acesso) *</label>
          <input type="text" id="cadEqCpf" name="cpf" placeholder="Ex: 123.456.789-00" required />

          <label for="cadEqEsp">Especialidade</label>
          <input type="text" id="cadEqEsp" name="especialidade" placeholder="Padrão: Clínica Geral" />

          <button type="submit" class="btn-success full">Cadastrar e Entrar</button>
        </form>
      </details>

      <hr class="divisor" />

      <!-- PRIMEIRO ACESSO: PACIENTE -->
      <details>
        <summary>Primeiro Acesso? Fazer Check-in (Paciente)</summary>
        <form method="post" action="{{ url_for('checkin_paciente') }}">
          <label for="chkNome">Nome Completo *</label>
          <input type="text" id="chkNome" name="nome" placeholder="Seu nome completo" required />

          <label for="chkIdade">Idade (0 a 130) *</label>
          <input type="number" id="chkIdade" name="idade" min="0" max="130" placeholder="Sua idade" required />

          <label for="chkSintomas">Sintomas Relatados *</label>
          <input type="text" id="chkSintomas" name="sintomas" placeholder="O que você está sentindo?" required />

          <button type="submit" class="btn-success full">Gerar Código e Entrar</button>
        </form>
      </details>
    </div>
  </section>

{% else %}
  <!-- PAINEL PRINCIPAL -->
  <header>
    <div>
      <h1>{{ hospital.nome }} - Triagem e Atendimento</h1>
      <small>
        {% if sessao.perfil == 'PACIENTE' %}
          Paciente: {{ sessao.nome }} | Código: {{ sessao.codigo }}
        {% else %}
          {{ sessao.perfil }}: {{ sessao.nome }} ({{ sessao.crm }})
        {% endif %}
      </small>
    </div>
    <div class="header-actions">
      {% if sessao.perfil != 'PACIENTE' %}
        <form method="post" action="{{ url_for('chamar_proximo') }}" style="margin:0;">
          <button type="submit" class="btn-danger">Chamar Próximo Paciente</button>
        </form>
        <form method="post" action="{{ url_for('rodar_testes') }}" style="margin:0;">
          <button type="submit" class="btn-dark">Executar Testes</button>
        </form>
      {% endif %}
      <a href="{{ url_for('sair') }}" class="btn-link btn-outline">Sair</a>
    </div>
  </header>

  <div class="container {% if sessao.perfil == 'PACIENTE' %}modo-paciente{% endif %}">
    {% if sessao.perfil != 'PACIENTE' %}
      <div>
        <div class="card">
          <h2>Triagem de Paciente</h2>
          <form method="post" action="{{ url_for('registrar_paciente') }}">
            <label for="pacNome">Nome Completo *</label>
            <input type="text" id="pacNome" name="nome" placeholder="Ex: Ana Paula Silva" required />

            <label for="pacIdade">Idade (0 a 130) *</label>
            <input type="number" id="pacIdade" name="idade" min="0" max="130" placeholder="Ex: 45" required />

            <label for="pacSintomas">Sintomas Relatados *</label>
            <input type="text" id="pacSintomas" name="sintomas" placeholder="Ex: Dor torácica e falta de ar" required />

            <label for="pacPrio">Classificação de Risco *</label>
            <select id="pacPrio" name="prioridade">
              <option value="1">1 - Vermelho (Emergência)</option>
              <option value="2" selected>2 - Amarelo (Urgente)</option>
              <option value="3">3 - Verde (Pouco Urgente)</option>
            </select>

            <button type="submit" class="btn-primary">Registrar e Gerar Código</button>
          </form>
        </div>

        <div class="card">
          <h2>Cadastrar Médico</h2>
          <form method="post" action="{{ url_for('cadastrar_medico') }}">
            <label for="medCrm">CRM *</label>
            <input type="text" id="medCrm" name="crm" placeholder="Ex: 12345-SC" required />

            <label for="medNome">Nome do Médico *</label>
            <input type="text" id="medNome" name="nome" placeholder="Ex: Carlos Andrade" required />

            <label for="medCpf">CPF (Senha de Acesso) *</label>
            <input type="text" id="medCpf" name="cpf" placeholder="Ex: 111.222.333-44" required />

            <label for="medEsp">Especialidade</label>
            <input type="text" id="medEsp" name="especialidade" placeholder="Padrão: Clínica Geral" />

            <button type="submit" class="btn-dark full">Cadastrar Médico</button>
          </form>
        </div>

        <div class="stats">
          Médicos Livres: {{ medicos_livres }}/{{ hospital.medicos|length }} | Altas: {{ hospital.historico_altas|length }}
        </div>
      </div>
    {% endif %}

    <div>
      {% if erro %}
        <div class="alerta erro">{{ erro }}</div>
      {% endif %}
      {% if mensagem %}
        <div class="alerta ok">{{ mensagem }}</div>
      {% endif %}

      {% if sessao.perfil == 'PACIENTE' and paciente_atual %}
        <div class="card">
          <h2>Meu Atendimento Individual</h2>
          <div class="ficha-individual">
            <div><strong>Código de Atendimento:</strong> <span class="codigo-destaque">{{ paciente_atual.codigo }}</span></div>
            <div><strong>Nome:</strong> {{ paciente_atual.nome }} ({{ paciente_atual.idade }} anos)</div>
            <div><strong>Status Atual:</strong> {{ paciente_atual.status }}</div>
            <div><strong>Classificação de Risco:</strong> <span class="badge p-{{ paciente_atual.prioridade }}">{{ paciente_atual.risco_label }}</span></div>
            <div><strong>Sintomas Relatados:</strong> {{ paciente_atual.sintomas }}</div>
            <div>
              <strong>Profissional Responsável:</strong>
              {% if paciente_atual.medico_responsavel %}
                Dr(a). {{ paciente_atual.medico_responsavel.nome }} ({{ paciente_atual.medico_responsavel.especialidade }})
              {% else %}
                <span class="sigilo">Aguardando alocação médica</span>
              {% endif %}
            </div>
            {% if paciente_atual.diagnostico %}
              <div><strong>Diagnóstico / Observação:</strong> {{ paciente_atual.diagnostico }}</div>
            {% endif %}
            <div><strong>Hora de Entrada:</strong> {{ paciente_atual.hora_entrada }}</div>
          </div>
        </div>
      {% else %}
        <div class="card">
          <h2>Fila de Espera (Ordenada por Prioridade)</h2>
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Código</th>
                <th>Paciente</th>
                <th>Idade</th>
                <th>Estado / Risco</th>
                <th>Sintomas (Prontuário)</th>
              </tr>
            </thead>
            <tbody>
              {% for p in fila_espera %}
                <tr>
                  <td>{{ p.id }}</td>
                  <td><span class="codigo-destaque">{{ p.codigo }}</span></td>
                  <td>{{ p.nome }}</td>
                  <td>{{ p.idade }} anos</td>
                  <td><span class="badge p-{{ p.prioridade }}">{{ p.risco_label }}</span></td>
                  <td class="sintoma-medico">{{ p.sintomas }}</td>
                </tr>
              {% else %}
                <tr><td colspan="6" class="sigilo">Nenhum paciente aguardando na fila.</td></tr>
              {% endfor %}
            </tbody>
          </table>
        </div>

        <div class="card">
          <h2>Pacientes em Atendimento</h2>
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Código</th>
                <th>Paciente</th>
                <th>Médico Responsável</th>
                <th>Estado / Risco</th>
                <th>Sintomas (Prontuário)</th>
                <th>Dar Alta</th>
              </tr>
            </thead>
            <tbody>
              {% for p in em_atendimento %}
                <tr>
                  <td>{{ p.id }}</td>
                  <td><span class="codigo-destaque">{{ p.codigo }}</span></td>
                  <td>{{ p.nome }}</td>
                  <td>{% if p.medico_responsavel %}Dr(a). {{ p.medico_responsavel.nome }}{% else %}-{% endif %}</td>
                  <td><span class="badge p-{{ p.prioridade }}">{{ p.risco_label }}</span></td>
                  <td class="sintoma-medico">{{ p.sintomas }}</td>
                  <td>
                    <form method="post" action="{{ url_for('dar_alta') }}" class="alta-form">
                      <input type="hidden" name="id_paciente" value="{{ p.id }}" />
                      <input type="text" name="diagnostico" placeholder="Diagnóstico..." />
                      <button type="submit" class="btn-success">Alta</button>
                    </form>
                  </td>
                </tr>
              {% else %}
                <tr><td colspan="7" class="sigilo">Nenhum paciente em atendimento no momento.</td></tr>
              {% endfor %}
            </tbody>
          </table>
        </div>

        <div class="card">
          <h2>Corpo Clínico</h2>
          <table>
            <thead>
              <tr><th>CRM</th><th>Médico</th><th>Especialidade</th><th>Status</th></tr>
            </thead>
            <tbody>
              {% for m in hospital.medicos %}
                <tr>
                  <td>{{ m.crm }}</td>
                  <td>Dr(a). {{ m.nome }}</td>
                  <td>{{ m.especialidade }}</td>
                  <td>{{ m.estado }}</td>
                </tr>
              {% else %}
                <tr><td colspan="4" class="sigilo">Nenhum médico cadastrado.</td></tr>
              {% endfor %}
            </tbody>
          </table>
        </div>
      {% endif %}
    </div>
  </div>
{% endif %}

</body>
</html>
"""


# ==========================================================================
# Aplicação Flask e Rotas
# ==========================================================================

app = Flask(__name__)

hospital = Hospital("Hospital Regional Santa Catarina")
hospital.cadastrar_medico("9876-SC", "Roberto Mendes", "Clínica Geral", "111.111.111-11", "MEDICO")
hospital.cadastrar_medico("5432-SC", "Fernanda Costa", "Cardiologia", "222.222.222-22", "MEDICO")

# Estado simples da sessão ativa em memória
sessao_ativa: dict | None = None


def _redirecionar(msg: str = "", erro: str = ""):
    params = []
    if msg:
        params.append(f"msg={quote(msg)}")
    if erro:
        params.append(f"erro={quote(erro)}")
    destino = url_for("index")
    if params:
        destino += "?" + "&".join(params)
    return redirect(destino)


def _converter_inteiro(valor, campo: str, minimo: int | None = None, maximo: int | None = None) -> int:
    try:
        numero = int(str(valor).strip())
    except (TypeError, ValueError):
        raise ErroHospitalar(f"O campo '{campo}' deve ser um número inteiro.")
    if minimo is not None and numero < minimo:
        raise ErroHospitalar(f"O campo '{campo}' deve ser maior ou igual a {minimo}.")
    if maximo is not None and numero > maximo:
        raise ErroHospitalar(f"O campo '{campo}' deve ser menor ou igual a {maximo}.")
    return numero


@app.get("/")
def index():
    msg = request.args.get("msg", "")
    erro = request.args.get("erro", "")
    fila_espera = hospital.obter_fila_espera()
    em_atendimento = [p for p in hospital.pacientes if p.status == "Em Atendimento"]
    medicos_livres = sum(1 for m in hospital.medicos if m.disponivel)

    paciente_atual = None
    if sessao_ativa and sessao_ativa.get("perfil") == "PACIENTE":
        paciente_atual = next(
            (p for p in hospital.pacientes if p.id == sessao_ativa.get("id_paciente")), None
        )

    return render_template_string(
        TEMPLATE_HTML,
        hospital=hospital,
        sessao=sessao_ativa,
        fila_espera=fila_espera,
        em_atendimento=em_atendimento,
        medicos_livres=medicos_livres,
        paciente_atual=paciente_atual,
        mensagem=msg,
        erro=erro,
        perfil_selecionado="MEDICO",
    )


@app.post("/login")
def login():
    global sessao_ativa
    perfil = request.form.get("perfil", "MEDICO").strip().upper()
    usuario = request.form.get("usuario", "").strip()
    senha = request.form.get("senha", "").strip()

    if not usuario:
        return _redirecionar(erro="Informe o usuário/identificação.")

    if perfil in ("MEDICO", "ENFERMEIRA"):
        profissional = next(
            (
                m
                for m in hospital.medicos
                if m.crm == usuario.upper() or m.nome.lower() == usuario.lower()
            ),
            None,
        )
        if not profissional:
            return _redirecionar(
                erro="Profissional não encontrado. Abra 'Primeiro Acesso? Cadastrar Profissional'."
            )
        if senha and profissional.cpf != senha:
            return _redirecionar(erro="Senha (CPF) inválida.")

        sessao_ativa = {
            "perfil": perfil,
            "nome": profissional.nome,
            "crm": profissional.crm,
        }
        return _redirecionar(msg=f"Bem-vindo(a), {profissional.nome}!")

    if perfil == "PACIENTE":
        paciente = next(
            (
                p
                for p in hospital.pacientes
                if p.codigo.lower() == usuario.lower()
                or str(p.id) == usuario
                or p.nome.lower() == usuario.lower()
            ),
            None,
        )
        if not paciente:
            return _redirecionar(
                erro="Paciente não encontrado. Abra 'Primeiro Acesso? Fazer Check-in'."
            )
        sessao_ativa = {
            "perfil": "PACIENTE",
            "nome": paciente.nome,
            "codigo": paciente.codigo,
            "id_paciente": paciente.id,
        }
        return _redirecionar(msg=f"Acompanhando atendimento de {paciente.nome}.")

    return _redirecionar(erro="Perfil inválido.")


@app.post("/primeiro-acesso-equipe")
def primeiro_acesso_equipe():
    global sessao_ativa
    try:
        profissional = hospital.cadastrar_medico(
            crm=request.form.get("registro", ""),
            nome=request.form.get("nome", ""),
            especialidade=request.form.get("especialidade", "Clínica Geral"),
            cpf=request.form.get("cpf", ""),
            perfil=request.form.get("perfil", "MEDICO"),
        )
        sessao_ativa = {
            "perfil": profissional.perfil,
            "nome": profissional.nome,
            "crm": profissional.crm,
        }
        return _redirecionar(msg=f"{profissional.nome} cadastrado(a) e conectado(a)!")
    except ErroHospitalar as e:
        return _redirecionar(erro=str(e))


@app.post("/checkin-paciente")
def checkin_paciente():
    global sessao_ativa
    try:
        idade = _converter_inteiro(request.form.get("idade"), "idade", 0, 130)
        paciente = hospital.registrar_paciente(
            nome=request.form.get("nome", ""),
            idade=idade,
            sintomas=request.form.get("sintomas", ""),
            prioridade=3,
        )
        sessao_ativa = {
            "perfil": "PACIENTE",
            "nome": paciente.nome,
            "codigo": paciente.codigo,
            "id_paciente": paciente.id,
        }
        return _redirecionar(msg=f"Check-in feito! Seu código é {paciente.codigo}.")
    except ErroHospitalar as e:
        return _redirecionar(erro=str(e))


@app.get("/sair")
def sair():
    global sessao_ativa
    sessao_ativa = None
    return _redirecionar(msg="Sessão encerrada.")


@app.post("/pacientes")
def registrar_paciente():
    try:
        idade = _converter_inteiro(request.form.get("idade"), "idade", 0, 130)
        prioridade = _converter_inteiro(request.form.get("prioridade"), "prioridade", 1, 3)
        paciente = hospital.registrar_paciente(
            nome=request.form.get("nome", ""),
            idade=idade,
            sintomas=request.form.get("sintomas", ""),
            prioridade=prioridade,
        )
        return _redirecionar(msg=f"Paciente {paciente.nome} registrado ({paciente.codigo}).")
    except ErroHospitalar as e:
        return _redirecionar(erro=str(e))


@app.post("/medicos")
def cadastrar_medico():
    try:
        medico = hospital.cadastrar_medico(
            crm=request.form.get("crm", ""),
            nome=request.form.get("nome", ""),
            especialidade=request.form.get("especialidade", "Clínica Geral"),
            cpf=request.form.get("cpf", ""),
            perfil="MEDICO",
        )
        return _redirecionar(msg=f"Dr(a). {medico.nome} (CRM {medico.crm}) cadastrado.")
    except ErroHospitalar as e:
        return _redirecionar(erro=str(e))


@app.post("/chamar-proximo")
def chamar_proximo():
    try:
        paciente, medico = hospital.chamar_proximo_paciente()
        return _redirecionar(
            msg=f"CHAMADA: {paciente.nome} ({paciente.codigo}) -> Dr(a). {medico.nome}."
        )
    except ErroHospitalar as e:
        return _redirecionar(erro=str(e))


@app.post("/alta")
def dar_alta():
    try:
        id_paciente = _converter_inteiro(request.form.get("id_paciente"), "id_paciente", 1)
        diagnostico = request.form.get("diagnostico", "")
        paciente = hospital.finalizar_atendimento(id_paciente, diagnostico)
        return _redirecionar(msg=f"Alta registrada para {paciente.nome}. Médico liberado.")
    except ErroHospitalar as e:
        return _redirecionar(erro=str(e))


@app.post("/testes")
def rodar_testes():
    try:
        resultado = executar_testes_suite()
        return _redirecionar(msg=resultado)
    except AssertionError as e:
        return _redirecionar(erro=f"Falha nos testes: {e}")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)