from datetime import datetime
from urllib.parse import quote
from flask import Flask, redirect, render_template_string, request, url_for
import sqlite3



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

import os


BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

caminho_banco = os.path.join(
    BASE_DIR,
    "banco_de_dados",
    "streaming.db"
)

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
    app.run(debug=True)