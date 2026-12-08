"""Monta o laboratório no cluster: as 28 tabelas do MustLearnKQL (MIT, Rod Trent), os dados originais e um volume
extra gerado aqui (janeiro de 2024 inteiro), para os exercícios de tempo, gráfico e detecção terem o que mostrar.

Uso: preparar()  -> cria o que falta e confere as contagens. preparar(recriar=True) apaga e cria de novo.
"""
from __future__ import annotations

import csv
import io
import json
import random
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

from kql import comando, kql

DADOS = Path(__file__).resolve().parent / "kql_dados"
INICIO = datetime(2024, 1, 1, tzinfo=timezone.utc)
DIAS = 31
COMPUTADORES = [f"WKS-WIN10-{i:02d}" for i in range(1, 13)]
SERVIDORES = ["SRV-DC01", "SRV-FILE01", "SRV-SQL01", "SRV-WEB01", "SERVER01", "SERVER02"]
USUARIOS = ["ana.silva", "bruno.costa", "carla.souza", "diego.lima", "elisa.rocha", "fabio.alves", "gabi.melo",
            "hugo.dias", "iris.nunes", "joao.pinto", "user1", "user2", "user5", "user8", "user12", "admin"]
PAISES = {"BR": ("São Paulo", -23.55, -46.63), "US": ("Seattle", 47.6, -122.3), "PT": ("Lisboa", 38.7, -9.1),
          "NG": ("Lagos", 6.5, 3.4), "RU": ("Moscou", 55.8, 37.6)}


# ------------------------------------------------------------------ leitura dos arquivos do MustLearnKQL
def esquemas() -> dict[str, str]:
    """{tabela: comando .create table} lidos de All_Tables.kql."""
    texto = (DADOS / "All_Tables.kql").read_text(encoding="utf-8")
    return {m.group(1): m.group(0) for m in re.finditer(r"^\.create table (\w+) \(.*\)$", texto, re.M)}


def colunas(tabela: str) -> list[str]:
    corpo = esquemas()[tabela].split("(", 1)[1].rsplit(")", 1)[0]
    return [c.split(":")[0].strip() for c in corpo.split(",")]


def ingestoes_originais() -> list[tuple[str, str]]:
    """[(tabela, comando .ingest inline)] de INGEST_ALL_DATA.kql, sem os comentários."""
    texto = (DADOS / "INGEST_ALL_DATA.kql").read_text(encoding="utf-8")
    saida = []
    for bloco in re.split(r"\n(?=\.ingest inline)", texto)[1:]:
        linhas = []
        for linha in bloco.splitlines():
            if linha.startswith("//") and "<|" in "\n".join(linhas):
                break
            linhas.append(linha)
        cmd = "\n".join(linhas).rstrip()
        saida.append((re.match(r"\.ingest inline into table (\w+)", cmd).group(1), cmd))
    return saida


# ------------------------------------------------------------------ volume extra (gerado, reprodutível)
def _ts(d: datetime) -> str:
    return d.strftime("%Y-%m-%dT%H:%M:%SZ")


def gerar_extra(semente: int = 2024) -> dict[str, list[dict]]:
    rng = random.Random(semente)
    t = {"SecurityEvent": [], "SigninLogs": [], "Perf": [], "Heartbeat": []}
    maquina_de = {u: COMPUTADORES[i % len(COMPUTADORES)] for i, u in enumerate(USUARIOS)}
    for dia in range(DIAS):
        base = INICIO + timedelta(days=dia)
        util = base.weekday() < 5
        for u in USUARIOS:
            if not util and rng.random() < 0.8:
                continue
            entrada = base + timedelta(hours=8, minutes=rng.randint(0, 90))
            pc = maquina_de[u]
            ip = f"192.168.1.{50 + USUARIOS.index(u)}"
            for _ in range(rng.choice([0, 0, 0, 1])):           # erro de digitação de senha, de vez em quando
                t["SecurityEvent"].append(dict(TimeGenerated=_ts(entrada - timedelta(minutes=1)), Computer=pc,
                    Account=u, AccountType="User", EventID=4625, Activity="4625 - An account failed to log on",
                    LogonType=2, IpAddress=ip, Status="0xc000006d", FailureReason="Unknown user name or bad password",
                    Type="SecurityEvent"))
            t["SecurityEvent"].append(dict(TimeGenerated=_ts(entrada), Computer=pc, Account=u, AccountType="User",
                EventID=4624, Activity="4624 - An account was successfully logged on", LogonType=2, IpAddress=ip,
                Type="SecurityEvent"))
            pais = "BR" if rng.random() < 0.93 else rng.choice(["US", "PT"])
            cidade, lat, lon = PAISES[pais]
            t["SigninLogs"].append(dict(TimeGenerated=_ts(entrada + timedelta(minutes=2)),
                UserPrincipalName=f"{u}@company.com", ResultType="0", ResultDescription="Success",
                IPAddress=f"189.40.{USUARIOS.index(u)}.{dia + 1}" if pais == "BR" else f"52.{dia}.{USUARIOS.index(u)}.10",
                Location=pais, AppDisplayName=rng.choice(["Office 365", "Microsoft Teams", "Azure Portal"]),
                LocationDetails=json.dumps({"city": cidade, "countryOrRegion": pais,
                                            "geoCoordinates": {"latitude": lat, "longitude": lon}}),
                ClientAppUsed="Browser", IsInteractive="true", Type="SigninLogs"))
        # força bruta no controlador de domínio: 20/01, conta de serviço, IP interno estranho
        if dia == 19:
            for i in range(60):
                t["SecurityEvent"].append(dict(TimeGenerated=_ts(base + timedelta(hours=2, seconds=20 * i)),
                    Computer="SRV-DC01", Account="svc_backup", AccountType="User", EventID=4625,
                    Activity="4625 - An account failed to log on", LogonType=3, IpAddress="10.10.5.77",
                    Status="0xc000006a", FailureReason="Unknown user name or bad password", Type="SecurityEvent"))
            t["SecurityEvent"].append(dict(TimeGenerated=_ts(base + timedelta(hours=2, minutes=21)),
                Computer="SRV-DC01", Account="svc_backup", AccountType="User", EventID=4624,
                Activity="4624 - An account was successfully logged on", LogonType=3, IpAddress="10.10.5.77",
                Type="SecurityEvent"))
        # viagem impossível: ana.silva em São Paulo e 40 minutos depois em Lagos (24/01)
        if dia == 23:
            for minutos, pais, ip in [(0, "BR", "189.40.0.24"), (40, "NG", "102.89.3.17")]:
                cidade, lat, lon = PAISES[pais]
                t["SigninLogs"].append(dict(TimeGenerated=_ts(base + timedelta(hours=13, minutes=minutos)),
                    UserPrincipalName="ana.silva@company.com", ResultType="0", ResultDescription="Success",
                    IPAddress=ip, Location=pais, AppDisplayName="Office 365",
                    LocationDetails=json.dumps({"city": cidade, "countryOrRegion": pais,
                                                "geoCoordinates": {"latitude": lat, "longitude": lon}}),
                    ClientAppUsed="Browser", IsInteractive="true", Type="SigninLogs"))
        # pulverização de senha (password spray): 1 IP, 15 contas, 1 tentativa cada (27/01)
        if dia == 26:
            for i, u in enumerate(USUARIOS[:15]):
                t["SigninLogs"].append(dict(TimeGenerated=_ts(base + timedelta(hours=3, minutes=i)),
                    UserPrincipalName=f"{u}@company.com", ResultType="50126",
                    ResultDescription="Invalid username or password", IPAddress="45.155.205.233", Location="RU",
                    AppDisplayName="Azure Portal", ClientAppUsed="Browser", IsInteractive="true", Type="SigninLogs"))
        for hora in range(24):
            agora = base + timedelta(hours=hora)
            for s in SERVIDORES:
                carga = 20 + 35 * (8 <= hora <= 18 and util) + rng.gauss(0, 6)
                if s == "SRV-SQL01" and dia == 14 and 9 <= hora <= 12:
                    carga = 97 + rng.random() * 2                    # pico de CPU no dia 15
                t["Perf"].append(dict(TimeGenerated=_ts(agora), Computer=s, ObjectName="Processor",
                    CounterName="% Processor Time", InstanceName="_Total", CounterValue=round(max(1, min(carga, 100)), 2),
                    Type="Perf"))
                livre = 40000 - (900 * dia if s == "SRV-FILE01" else 60 * dia) + rng.randint(-300, 300)
                t["Perf"].append(dict(TimeGenerated=_ts(agora), Computer=s, ObjectName="LogicalDisk",
                    CounterName="Free Megabytes", InstanceName="C:", CounterValue=max(livre, 500), Type="Perf"))
            for c in COMPUTADORES + SERVIDORES[:4]:
                if c == "WKS-WIN10-07" and dia >= 24:                # parou de mandar sinal em 25/01
                    continue
                t["Heartbeat"].append(dict(TimeGenerated=_ts(agora + timedelta(minutes=rng.randint(0, 5))),
                    Computer=c, ComputerIP=f"192.168.1.{10 + (COMPUTADORES + SERVIDORES).index(c)}",
                    OSType="Windows", OSMajorVersion="10" if c.startswith("WKS") else "2022",
                    OSName="Windows 10 Enterprise" if c.startswith("WKS") else "Windows Server 2022",
                    Version="10.20.18053", Category="Direct Agent", Type="Heartbeat"))
    return t


def _csv(tabela: str, linhas: list[dict]) -> str:
    cols = colunas(tabela)
    buf = io.StringIO()
    escritor = csv.writer(buf, lineterminator="\n")
    for linha in linhas:
        escritor.writerow([linha.get(c, "") for c in cols])
    return buf.getvalue()


def _ingerir(tabela: str, linhas: list[dict], lote: int = 4000) -> None:
    for i in range(0, len(linhas), lote):
        comando(f'.ingest inline into table {tabela} with (format="csv") <|\n' + _csv(tabela, linhas[i:i + lote]))


# ------------------------------------------------------------------ montar e conferir
def contagens() -> dict[str, int]:
    tabelas = set(comando(".show tables")["TableName"])
    if not tabelas:
        return {}
    uniao = " | union ".join(f'({t} | count | extend Tabela="{t}")' for t in sorted(tabelas))
    df = kql(f"print x=1 | take 0 | union {uniao} | project Tabela, Count")
    return dict(zip(df["Tabela"], df["Count"].astype(int)))


ESPERADO = {"SecurityEvent": 29, "Heartbeat": 14, "Perf": 21, "SigninLogs": 8}   # só os originais


def preparar(recriar: bool = False) -> dict[str, int]:
    existentes = set(comando(".show tables")["TableName"])
    if recriar:
        for t in existentes:
            comando(f".drop table {t} ifexists")
        existentes = set()
    criar = {t: cmd for t, cmd in esquemas().items() if t not in existentes}
    for cmd in criar.values():
        comando(cmd)
    if criar:                                                # tabelas novas: carrega tudo de uma vez
        for tabela, cmd in ingestoes_originais():
            if tabela in criar:
                comando(cmd)
        for tabela, linhas in gerar_extra().items():
            if tabela in criar:
                _ingerir(tabela, linhas)
    final = contagens()
    print(f"{len(final)} tabelas, {sum(final.values()):,} linhas.")
    return final
