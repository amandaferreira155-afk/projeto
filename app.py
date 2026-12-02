
from datetime import datetime
from urllib.parse import quote
from flask import Flask, redirect, render_template, request, url_for, session
import sqlite3
import os

# =========================================================
# CONFIGURAÇÃO
# =========================================================

app = Flask(__name__)
app.secret_key = os.environ.get(
    "SECRET_KEY", "chave-local-hospital-alterar-em-producao"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Procura o banco hospital.db na pasta do projeto ou banco_de_dados.
if os.path.exists(os.path.join(BASE_DIR, "hospital.db")):
    CAMINHO_BANCO = os.path.join(BASE_DIR, "hospital.db")
elif os.path.exists(os.path.join(BASE_DIR, "banco_de_dados", "hospital.db")):
    CAMINHO_BANCO = os.path.join(BASE_DIR, "banco_de_dados", "hospital.db")
elif os.path.basename(BASE_DIR).lower() == "codigo":
    CAMINHO_BANCO = os.path.join(
        os.path.dirname(BASE_DIR), "banco_de_dados", "hospital.db"
    )
else:
    CAMINHO_BANCO = os.path.join(BASE_DIR, "hospital.db")

os.makedirs(os.path.dirname(CAMINHO_BANCO), exist_ok=True)

PRIORIDADES = {
    1: "Vermelho - Emergência",
    2: "Amarelo - Urgente",
    3: "Verde - Pouco Urgente",
}


# =========================================================
# BANCO DE DADOS SQLITE
# =========================================================

def conectar_banco():
    conexao = sqlite3.connect(CAMINHO_BANCO)
    conexao.row_factory = sqlite3.Row
    conexao.execute("PRAGMA foreign_keys = ON")
    return conexao


def inicializar_banco():
    with conectar_banco() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS profissionais (
                crm TEXT PRIMARY KEY,
                nome TEXT NOT NULL,
                especialidade TEXT,
                cpf TEXT NOT NULL,
                perfil TEXT NOT NULL DEFAULT 'MEDICO',
                disponivel INTEGER NOT NULL DEFAULT 1
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS pacientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo TEXT UNIQUE,
                nome TEXT NOT NULL,
                idade INTEGER NOT NULL,
                sintomas TEXT NOT NULL,
                prioridade INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'Aguardando',
                hora_entrada TEXT NOT NULL,
                medico_crm TEXT,
                diagnostico TEXT
            )
        """)


# =========================================================
# CLASSES DO SISTEMA
# =========================================================

class ErroHospitalar(Exception):
    pass


class Paciente:
    def __init__(self, id_paciente, nome, idade, sintomas, prioridade):
        if not nome or not nome.strip():
            raise ErroHospitalar("O nome do paciente é obrigatório.")

        if not 0 <= idade <= 130:
            raise ErroHospitalar("A idade deve estar entre 0 e 130.")

        if not sintomas or not sintomas.strip():
            raise ErroHospitalar("Os sintomas são obrigatórios.")

        if prioridade not in PRIORIDADES:
            raise ErroHospitalar("Prioridade inválida.")

        self.id = id_paciente
        self.codigo = f"PAC-{id_paciente:04d}"
        self.nome = nome.strip()
        self.idade = idade
        self.sintomas = sintomas.strip()
        self.prioridade = prioridade
        self.status = "Aguardando"
        self.hora_entrada = datetime.now().strftime("%H:%M:%S")
        self.medico_responsavel = None
        self.diagnostico = None

    @property
    def risco_label(self):
        return PRIORIDADES[self.prioridade]


class Medico:
    def __init__(self, crm, nome, especialidade, cpf, perfil="MEDICO"):
        if not crm or not crm.strip():
            raise ErroHospitalar("CRM/Registro obrigatório.")

        if not nome or not nome.strip():
            raise ErroHospitalar("Nome obrigatório.")

        self.crm = crm.strip().upper()
        self.nome = nome.strip()
        self.especialidade = (
            especialidade.strip()
            if especialidade and especialidade.strip()
            else "Clínica Geral"
        )
        self.cpf = cpf.strip()
        self.perfil = perfil.strip().upper()
        self.disponivel = True

    @property
    def estado(self):
        return "Disponível" if self.disponivel else "Em atendimento"


class Hospital:
    def __init__(self, nome):
        self.nome = nome
        self.pacientes = []
        self.medicos = []
        self.historico_altas = []

    def cadastrar_medico(self, crm, nome, especialidade, cpf, perfil="MEDICO"):
        crm = crm.strip().upper()

        if any(m.crm == crm for m in self.medicos):
            raise ErroHospitalar(f"Registro {crm} já cadastrado.")

        medico = Medico(crm, nome, especialidade, cpf, perfil)
        self.medicos.append(medico)
        return medico

    def registrar_paciente(self, nome, idade, sintomas, prioridade):
        novo_id = max(
            (p.id for p in self.pacientes), default=0
        ) + 1

        paciente = Paciente(
            novo_id, nome, idade, sintomas, prioridade
        )
        self.pacientes.append(paciente)
        return paciente

    def obter_fila_espera(self):
        return sorted(
            [p for p in self.pacientes if p.status == "Aguardando"],
            key=lambda p: (p.prioridade, p.id)
        )

    def chamar_proximo_paciente(self):
        fila = self.obter_fila_espera()

        if not fila:
            raise ErroHospitalar("Não existem pacientes aguardando.")

        medico = next(
            (m for m in self.medicos
             if m.perfil == "MEDICO" and m.disponivel),
            None
        )

        if not medico:
            raise ErroHospitalar("Nenhum médico disponível.")

        paciente = fila[0]
        paciente.status = "Em Atendimento"
        paciente.medico_responsavel = medico
        medico.disponivel = False

        return paciente, medico

    def finalizar_atendimento(self, id_paciente, diagnostico):
        paciente = next(
            (p for p in self.pacientes if p.id == id_paciente),
            None
        )

        if not paciente:
            raise ErroHospitalar("Paciente não encontrado.")

        if paciente.status != "Em Atendimento":
            raise ErroHospitalar("Paciente não está em atendimento.")

        if paciente.medico_responsavel:
            paciente.medico_responsavel.disponivel = True

        paciente.status = "Alta Médica"
        paciente.diagnostico = (
            diagnostico.strip()
            if diagnostico and diagnostico.strip()
            else "Atendimento concluído sem observações."
        )

        self.historico_altas.append(paciente.id)
        return paciente


# =========================================================
# CARREGAMENTO E GRAVAÇÃO DO BANCO
# =========================================================

def carregar_hospital():
    inicializar_banco()
    hospital = Hospital("Hospital Regional Santa Catarina")

    with conectar_banco() as conn:
        profissionais = conn.execute(
            "SELECT * FROM profissionais"
        ).fetchall()

        for item in profissionais:
            medico = Medico(
                item["crm"],
                item["nome"],
                item["especialidade"],
                item["cpf"],
                item["perfil"]
            )
            medico.disponivel = bool(item["disponivel"])
            hospital.medicos.append(medico)

        mapa_medicos = {m.crm: m for m in hospital.medicos}

        pacientes = conn.execute(
            "SELECT * FROM pacientes ORDER BY id"
        ).fetchall()

        for item in pacientes:
            paciente = Paciente(
                item["id"],
                item["nome"],
                item["idade"],
                item["sintomas"],
                item["prioridade"]
            )

            paciente.codigo = item["codigo"]
            paciente.status = item["status"]
            paciente.hora_entrada = item["hora_entrada"]
            paciente.diagnostico = item["diagnostico"]

            crm = item["medico_crm"]
            if crm:
                paciente.medico_responsavel = mapa_medicos.get(crm)

            hospital.pacientes.append(paciente)

            if paciente.status == "Alta Médica":
                hospital.historico_altas.append(paciente.id)

    return hospital


def salvar_profissional(medico):
    with conectar_banco() as conn:
        conn.execute("""
            INSERT INTO profissionais
            (crm, nome, especialidade, cpf, perfil, disponivel)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(crm) DO UPDATE SET
                nome=excluded.nome,
                especialidade=excluded.especialidade,
                cpf=excluded.cpf,
                perfil=excluded.perfil,
                disponivel=excluded.disponivel
        """, (
            medico.crm,
            medico.nome,
            medico.especialidade,
            medico.cpf,
            medico.perfil,
            int(medico.disponivel)
        ))


def salvar_paciente(paciente):
    crm = (
        paciente.medico_responsavel.crm
        if paciente.medico_responsavel else None
    )

    with conectar_banco() as conn:
        conn.execute("""
            INSERT INTO pacientes (
                id, codigo, nome, idade, sintomas, prioridade,
                status, hora_entrada, medico_crm, diagnostico
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                codigo=excluded.codigo,
                nome=excluded.nome,
                idade=excluded.idade,
                sintomas=excluded.sintomas,
                prioridade=excluded.prioridade,
                status=excluded.status,
                hora_entrada=excluded.hora_entrada,
                medico_crm=excluded.medico_crm,
                diagnostico=excluded.diagnostico
        """, (
            paciente.id,
            paciente.codigo,
            paciente.nome,
            paciente.idade,
            paciente.sintomas,
            paciente.prioridade,
            paciente.status,
            paciente.hora_entrada,
            crm,
            paciente.diagnostico
        ))


# =========================================================
# FUNÇÕES AUXILIARES
# =========================================================

def redirecionar(msg="", erro=""):
    destino = url_for("index")
    parametros = []

    if msg:
        parametros.append("msg=" + quote(msg))

    if erro:
        parametros.append("erro=" + quote(erro))

    if parametros:
        destino += "?" + "&".join(parametros)

    return redirect(destino)


def converter_inteiro(valor, campo, minimo=None, maximo=None):
    try:
        numero = int(valor)
    except (TypeError, ValueError):
        raise ErroHospitalar(
            f"O campo {campo} deve ser um número inteiro."
        )

    if minimo is not None and numero < minimo:
        raise ErroHospitalar(f"{campo} deve ser maior ou igual a {minimo}.")

    if maximo is not None and numero > maximo:
        raise ErroHospitalar(f"{campo} deve ser menor ou igual a {maximo}.")

    return numero


def exigir_equipe():
    usuario = session.get("usuario")

    if not usuario or usuario.get("perfil") not in ("MEDICO", "ENFERMEIRA"):
        raise ErroHospitalar("Acesso permitido somente à equipe.")

    return usuario


# =========================================================
# PÁGINA PRINCIPAL
# =========================================================

@app.get("/")
def index():
    hospital = carregar_hospital()
    sessao = session.get("usuario")

    fila_espera = hospital.obter_fila_espera()

    em_atendimento = [
        p for p in hospital.pacientes
        if p.status == "Em Atendimento"
    ]

    medicos_livres = sum(
        1 for m in hospital.medicos
        if m.perfil == "MEDICO" and m.disponivel
    )

    paciente_atual = None

    if sessao and sessao.get("perfil") == "PACIENTE":
        paciente_atual = next(
            (
                p for p in hospital.pacientes
                if p.id == sessao.get("id_paciente")
            ),
            None
        )

    return render_template(
        "index.html",
        hospital=hospital,
        sessao=sessao,
        fila_espera=fila_espera,
        em_atendimento=em_atendimento,
        medicos_livres=medicos_livres,
        paciente_atual=paciente_atual,
        mensagem=request.args.get("msg", ""),
        erro=request.args.get("erro", ""),
        perfil_selecionado="MEDICO"
    )


# =========================================================
# LOGIN
# =========================================================

@app.post("/login")
def login():
    perfil = request.form.get("perfil", "").strip().upper()
    usuario = request.form.get("usuario", "").strip()
    senha = request.form.get("senha", "").strip()

    if not usuario:
        return redirecionar(erro="Informe seu usuário.")

    hospital = carregar_hospital()

    if perfil in ("MEDICO", "ENFERMEIRA"):
        profissional = next(
            (
                m for m in hospital.medicos
                if m.perfil == perfil and (
                    m.crm.upper() == usuario.upper()
                    or m.nome.lower() == usuario.lower()
                )
            ),
            None
        )

        if not profissional:
            return redirecionar(erro="Profissional não encontrado.")

        if profissional.cpf != senha:
            return redirecionar(erro="Senha (CPF) inválida.")

        session["usuario"] = {
            "perfil": profissional.perfil,
            "nome": profissional.nome,
            "crm": profissional.crm
        }

        return redirecionar(msg=f"Bem-vindo(a), {profissional.nome}!")

    if perfil == "PACIENTE":
        paciente = next(
            (
                p for p in hospital.pacientes
                if p.codigo.lower() == usuario.lower()
                or str(p.id) == usuario
                or p.nome.lower() == usuario.lower()
            ),
            None
        )

        if not paciente:
            return redirecionar(erro="Paciente não encontrado.")

        session["usuario"] = {
            "perfil": "PACIENTE",
            "nome": paciente.nome,
            "codigo": paciente.codigo,
            "id_paciente": paciente.id
        }

        return redirecionar(msg="Acompanhando atendimento.")

    return redirecionar(erro="Perfil inválido.")


# =========================================================
# PRIMEIRO ACESSO DA EQUIPE
# =========================================================

@app.post("/primeiro-acesso-equipe")
def primeiro_acesso_equipe():
    hospital = carregar_hospital()

    try:
        perfil = request.form.get("perfil", "MEDICO").upper()

        if perfil not in ("MEDICO", "ENFERMEIRA"):
            raise ErroHospitalar("Perfil inválido.")

        profissional = hospital.cadastrar_medico(
            request.form.get("registro", ""),
            request.form.get("nome", ""),
            request.form.get("especialidade", ""),
            request.form.get("cpf", ""),
            perfil
        )

        salvar_profissional(profissional)

        session["usuario"] = {
            "perfil": profissional.perfil,
            "nome": profissional.nome,
            "crm": profissional.crm
        }

        return redirecionar(
            msg=f"{profissional.nome} cadastrado(a) e conectado(a)!"
        )

    except ErroHospitalar as e:
        return redirecionar(erro=str(e))


# =========================================================
# CHECK-IN DE PACIENTE
# =========================================================

@app.post("/checkin-paciente")
def checkin_paciente():
    hospital = carregar_hospital()

    try:
        idade = converter_inteiro(
            request.form.get("idade"), "idade", 0, 130
        )

        paciente = hospital.registrar_paciente(
            request.form.get("nome", ""),
            idade,
            request.form.get("sintomas", ""),
            3
        )

        salvar_paciente(paciente)

        session["usuario"] = {
            "perfil": "PACIENTE",
            "nome": paciente.nome,
            "codigo": paciente.codigo,
            "id_paciente": paciente.id
        }

        return redirecionar(
            msg=f"Check-in realizado! Código: {paciente.codigo}"
        )

    except ErroHospitalar as e:
        return redirecionar(erro=str(e))


# =========================================================
# SAIR
# =========================================================

@app.get("/sair")
def sair():
    session.clear()
    return redirecionar(msg="Sessão encerrada.")


# =========================================================
# REGISTRAR PACIENTE
# =========================================================

@app.post("/pacientes")
def registrar_paciente():
    try:
        exigir_equipe()
        hospital = carregar_hospital()

        idade = converter_inteiro(
            request.form.get("idade"), "idade", 0, 130
        )

        prioridade = converter_inteiro(
            request.form.get("prioridade"), "prioridade", 1, 3
        )

        paciente = hospital.registrar_paciente(
            request.form.get("nome", ""),
            idade,
            request.form.get("sintomas", ""),
            prioridade
        )

        salvar_paciente(paciente)

        return redirecionar(
            msg=f"Paciente {paciente.nome} registrado ({paciente.codigo})."
        )

    except ErroHospitalar as e:
        return redirecionar(erro=str(e))


# =========================================================
# CADASTRAR MÉDICO
# =========================================================

@app.post("/medicos")
def cadastrar_medico():
    try:
        exigir_equipe()
        hospital = carregar_hospital()

        medico = hospital.cadastrar_medico(
            request.form.get("crm", ""),
            request.form.get("nome", ""),
            request.form.get("especialidade", ""),
            request.form.get("cpf", ""),
            "MEDICO"
        )

        salvar_profissional(medico)

        return redirecionar(
            msg=f"Médico {medico.nome} cadastrado."
        )

    except ErroHospitalar as e:
        return redirecionar(erro=str(e))


# =========================================================
# CHAMAR PRÓXIMO PACIENTE
# =========================================================

@app.post("/chamar-proximo")
def chamar_proximo():
    try:
        exigir_equipe()
        hospital = carregar_hospital()

        paciente, medico = hospital.chamar_proximo_paciente()

        salvar_paciente(paciente)
        salvar_profissional(medico)

        return redirecionar(
            msg=f"CHAMADA: {paciente.nome} ({paciente.codigo}) "
                f"-> Dr(a). {medico.nome}."
        )

    except ErroHospitalar as e:
        return redirecionar(erro=str(e))


# =========================================================
# DAR ALTA
# =========================================================

@app.post("/alta")
def dar_alta():
    try:
        exigir_equipe()
        hospital = carregar_hospital()

        id_paciente = converter_inteiro(
            request.form.get("id_paciente"),
            "id_paciente",
            1
        )

        paciente = hospital.finalizar_atendimento(
            id_paciente,
            request.form.get("diagnostico", "")
        )

        salvar_paciente(paciente)

        if paciente.medico_responsavel:
            salvar_profissional(paciente.medico_responsavel)

        return redirecionar(
            msg=f"Alta registrada para {paciente.nome}. Médico liberado."
        )

    except ErroHospitalar as e:
        return redirecionar(erro=str(e))


# =========================================================
# TESTES
# =========================================================

def executar_testes_suite():
    hospital_teste = Hospital("Hospital Teste")

    hospital_teste.cadastrar_medico(
        "12345-SC", "Ana Silva", "Emergência",
        "111.111.111-11"
    )

    hospital_teste.registrar_paciente(
        "Carlos", 30, "Dor leve no braço", 3
    )

    hospital_teste.registrar_paciente(
        "Mariana", 55, "Dor torácica intensa", 1
    )

    paciente, medico = hospital_teste.chamar_proximo_paciente()

    assert paciente.nome == "Mariana"
    assert not medico.disponivel

    hospital_teste.finalizar_atendimento(
        paciente.id, "Quadro estável."
    )

    assert medico.disponivel

    return "Testes executados com sucesso!"


@app.post("/testes")
def rodar_testes():
    try:
        exigir_equipe()
        resultado = executar_testes_suite()
        return redirecionar(msg=resultado)
    except (ErroHospitalar, AssertionError) as e:
        return redirecionar(erro=f"Falha nos testes: {e}")


# =========================================================
# INICIALIZAÇÃO
# =========================================================

if __name__ == "__main__":
    inicializar_banco()
    app.run(debug=True)
