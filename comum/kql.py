"""Conexão com o cluster Kusto.Free, a mágica %%kql e o conferidor das respostas.

Configuração: comum/config.json (copie de config.exemplo.json) ou as variáveis de ambiente KQL_CLUSTER,
KQL_BANCO e KQL_AUTORIDADE. O login acontece uma vez no navegador; o token fica guardado criptografado pelo
Windows (DPAPI) em comum/.token_cache.bin, para não pedir de novo a cada caderno.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import pandas as pd

PASTA = Path(__file__).resolve().parent
CONFIG = PASTA / "config.json"
ESPERADO = PASTA / "esperado.json"
_cliente = None
_app = None


def configuracao() -> dict:
    cfg = json.loads(CONFIG.read_text(encoding="utf-8")) if CONFIG.exists() else {}
    cfg["cluster"] = os.environ.get("KQL_CLUSTER", cfg.get("cluster", "")).rstrip("/")
    cfg["banco"] = os.environ.get("KQL_BANCO", cfg.get("banco", "MustLearnKQL"))
    cfg["autoridade"] = os.environ.get("KQL_AUTORIDADE", cfg.get("autoridade", "common"))
    if not cfg["cluster"].startswith("https://"):
        raise RuntimeError("Configure o endereço do cluster em comum/config.json (veja config.exemplo.json).")
    return cfg


def _token() -> str:
    """MSAL com cache persistente e criptografado: login interativo só quando não há token válido."""
    global _app
    from azure.kusto.data._cloud_settings import CloudSettings
    from msal import PublicClientApplication
    from msal_extensions import PersistedTokenCache, build_encrypted_persistence

    cfg = configuracao()
    info = CloudSettings.get_cloud_info_for_cluster(cfg["cluster"])
    escopos = [info.kusto_service_resource_id.rstrip("/") + "/.default"]
    if _app is None:
        cache = PersistedTokenCache(build_encrypted_persistence(str(PASTA / ".token_cache.bin")))
        # O app "KustoClient" só aceita conta de trabalho. Para conta pessoal (Kusto.Free com Gmail/Outlook),
        # "cliente_app" em config.json troca pelo app público da Azure CLI, que aceita conta pessoal.
        app_id = {"azure-cli": "04b07795-8ddb-461a-bbee-02f9e1bf7b46"}.get(cfg.get("cliente_app"),
                                                                          cfg.get("cliente_app") or info.kusto_client_app_id)
        _app = PublicClientApplication(app_id, authority=info.authority_uri(cfg["autoridade"]),
                                       token_cache=cache)
    contas = _app.get_accounts()
    resultado = _app.acquire_token_silent(escopos, account=contas[0]) if contas else None
    if not resultado and cfg.get("login") == "codigo":
        # Login por código: abra microsoft.com/devicelogin na aba em que você já está conectado e digite o código.
        fluxo = _app.initiate_device_flow(scopes=escopos)
        if "user_code" not in fluxo:
            raise RuntimeError(f"Login por código falhou: {fluxo.get('error_description', fluxo)}")
        print(fluxo["message"], flush=True)
        resultado = _app.acquire_token_by_device_flow(fluxo)
    elif not resultado:
        resultado = _app.acquire_token_interactive(escopos, prompt="select_account")
    if "access_token" not in resultado:
        raise RuntimeError(f"Login falhou: {resultado.get('error_description', resultado)}")
    return resultado["access_token"]


def cliente():
    global _cliente
    if _cliente is None:
        from azure.kusto.data import KustoClient, KustoConnectionStringBuilder
        kcsb = KustoConnectionStringBuilder.with_token_provider(configuracao()["cluster"], _token)
        _cliente = KustoClient(kcsb)
    return _cliente


def _para_df(tabela) -> pd.DataFrame:
    colunas = [c.column_name for c in tabela.columns]
    return pd.DataFrame([list(linha) for linha in tabela], columns=colunas)


def kql(consulta: str, banco: str | None = None) -> pd.DataFrame:
    """Roda uma consulta KQL e devolve um DataFrame."""
    resposta = cliente().execute_query(banco or configuracao()["banco"], consulta)
    return _para_df(resposta.primary_results[0])


def comando(texto: str, banco: str | None = None) -> pd.DataFrame:
    """Roda um comando de controle (os que começam com ponto: .create, .show, .ingest...)."""
    resposta = cliente().execute_mgmt(banco or configuracao()["banco"], texto)
    return _para_df(resposta.primary_results[0])


# ------------------------------------------------------------------ conferidor
def _texto(v):
    """Valores comparáveis: listas sem ordem (make_set não garante ordem), dicionários com chaves ordenadas."""
    if isinstance(v, list):
        return json.dumps(sorted(v, key=lambda x: json.dumps(x, sort_keys=True, default=str)), sort_keys=True,
                          default=str)
    if isinstance(v, dict):
        return json.dumps(v, sort_keys=True, default=str)
    return v

def _normalizar(df: pd.DataFrame, ordem_importa: bool) -> pd.DataFrame:
    df = df.copy()
    for c in df.columns:
        if pd.api.types.is_float_dtype(df[c]):
            df[c] = df[c].round(4)
        df[c] = df[c].map(_texto)
        df[c] = df[c].astype(str)
    df = df[sorted(df.columns)]
    if not ordem_importa:
        df = df.sort_values(list(df.columns)).reset_index(drop=True)
    return df.reset_index(drop=True)


def conferir(identificador: str, resultado: pd.DataFrame) -> None:
    """Compara o seu resultado com o da consulta do gabarito: mesmas colunas e mesmas linhas.
    Se a tarefa pede ordem (sort, top), a ordem também conta."""
    esperado_info = json.loads(ESPERADO.read_text(encoding="utf-8")).get(identificador)
    if esperado_info is None:
        return
    esperado = kql(esperado_info["consulta"])
    ordem = esperado_info.get("ordem", False)
    faltam = sorted(set(esperado.columns) - set(resultado.columns))
    sobram = sorted(set(resultado.columns) - set(esperado.columns))
    if faltam or sobram:
        print(f"[{identificador}] Ainda não. Colunas que faltam: {faltam or '-'} | colunas a mais: {sobram or '-'}")
        return
    if len(esperado) != len(resultado):
        print(f"[{identificador}] Ainda não. Esperado {len(esperado)} linha(s), veio {len(resultado)}.")
        return
    if not _normalizar(esperado, ordem).equals(_normalizar(resultado, ordem)):
        dica = " (confira a ordenação)" if ordem else ""
        print(f"[{identificador}] Ainda não: as colunas e a quantidade batem, mas os valores diferem{dica}.")
        return
    print(f"[{identificador}] Certo!")


def registrar_magica() -> None:
    """%%kql [id]  -> roda a célula como KQL, mostra o resultado e, com id, confere com o gabarito.
    O resultado fica na variável _kql do caderno."""
    from IPython import get_ipython
    from IPython.display import display

    def kql_magica(linha, celula):
        texto = celula.strip()
        if not texto or all(l.strip().startswith("//") for l in texto.splitlines()):
            print("Escreva a consulta KQL abaixo da linha %%kql e rode de novo.")
            return
        df = comando(texto) if texto.startswith(".") else kql(texto)
        get_ipython().user_ns["_kql"] = df
        with pd.option_context("display.max_columns", 50, "display.max_colwidth", 80):
            display(df)
        if linha.strip():
            conferir(linha.strip(), df)

    get_ipython().register_magic_function(kql_magica, "cell", "kql")


def identidade() -> str:
    """Faz o login (se preciso) e mostra a identidade que o cluster vê, para usar no .add database ... admins."""
    import base64
    parte = _token().split(".")[1]
    dados = json.loads(base64.urlsafe_b64decode(parte + "=" * (-len(parte) % 4)))
    texto = f"aaduser={dados['oid']};{dados['tid']}"
    print("Identidade:", texto)
    print(f".add database {configuracao()['banco']} admins ('{texto}') 'Curso Must Learn KQL'")
    return texto
