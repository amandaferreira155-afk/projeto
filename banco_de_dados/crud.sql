<DOCTYPE html> html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewp<ort" content="width=device-width, initial-scale=1.0" />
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
      color: vaar(--muted);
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

      <!-- PRIMEIRO