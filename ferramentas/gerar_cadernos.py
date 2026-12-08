"""Gera a trilha prática de KQL a partir de ferramentas/missoes/capNN.py.

  praticar/capNN_*.ipynb   -> explicação curta + célula %%kql vazia: você escreve a consulta
  resolvidos/capNN_*.ipynb -> a mesma trilha com as consultas prontas
  comum/esperado.json      -> as consultas do gabarito, usadas pelo conferidor (%%kql n.k)

Tipos de passo em PASSOS:
  ("texto", markdown)                        -> explicação (igual nos dois)
  ("kql", markdown, consulta[, opcoes])      -> exercício de KQL; opcoes: {"ordem": True} se a ordem conta,
                                                {"conferir": False} se o resultado não é fixo (take, .show)
  ("tarefa", markdown, codigo_python)        -> exercício em Python (gráficos, automação)
  ("pronto", markdown, codigo)               -> código de apoio já preenchido nos dois

Uso (na raiz):  .venv\\Scripts\\python.exe ferramentas\\gerar_cadernos.py   (nunca sobrescreve praticar/)
"""
import importlib.util
import json
import re
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

PREPARACAO = '''import sys
sys.path.insert(0, "../comum")                 # kql.py: conexão, mágica %%kql e conferidor
import pandas as pd
from kql import kql, comando, conferir, registrar_magica, configuracao
registrar_magica()
cfg = configuracao()
print("Pronto. Cluster:", cfg["cluster"], "| banco:", cfg["banco"])'''


def slug(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", t.lower()).strip("_")[:45].strip("_")


def md(s):
    return {"cell_type": "markdown", "metadata": {}, "source": s}


def code(s=""):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s}


def caderno(cells):
    for i, c in enumerate(cells):
        c["id"] = f"c{i:03d}"
    return {"cells": cells, "nbformat": 4, "nbformat_minor": 5,
            "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3 (.venv)", "language": "python"},
                         "language_info": {"name": "python"}}}


def carregar(arq):
    spec = importlib.util.spec_from_file_location(arq.stem, arq)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


esperado, total = {}, 0
for arq in sorted((RAIZ / "ferramentas" / "missoes").glob("cap*.py")):
    s = carregar(arq)
    n = int(re.search(r"\d+", arq.stem).group())
    nome = f"cap{n:02d}_{slug(s.TITULO)}.ipynb"
    leitura = "\n".join(f"- [{sec}]({url})" if url else f"- {sec}" for sec, url in s.LEITURA)
    for pasta in ("praticar", "resolvidos"):
        pratica = pasta == "praticar"
        cab = (f"# Capítulo {n} — {s.TITULO}\n\n## Missão\n{s.MISSAO}\n\n"
               f"**No fim deste caderno você saberá:** {s.ENTREGA}\n\n**Para consultar (opcional):**\n{leitura}\n\n"
               + ("**Como usar:** cada exercício tem uma célula que começa com `%%kql n.k`. Escreva a consulta embaixo "
                  "dessa linha e rode com `Shift+Enter`: o resultado aparece e o conferidor diz se está certo. "
                  f"Travou por mais de 10 minutos? O gabarito está em `../resolvidos/{nome}`." if pratica else
                  "**Gabarito:** a mesma trilha com as consultas prontas. Tente primeiro em `praticar/`."))
        cells = [md(cab), md("## Preparação\nConecta ao seu cluster (já vem pronta). Rode antes de tudo."),
                 code(PREPARACAO)]
        k = 0
        for passo in s.PASSOS:
            tipo = passo[0]
            if tipo == "texto":
                cells.append(md(passo[1]))
            elif tipo == "pronto":
                cells += [md(passo[1]), code(passo[2])]
            elif tipo == "tarefa":
                k += 1
                cells += [md(f"### {n}.{k} " + passo[1]), code("" if pratica else passo[2])]
            elif tipo == "kql":
                k += 1
                opcoes = passo[3] if len(passo) > 3 else {}
                ident = f"{n}.{k}"
                confere = opcoes.get("conferir", True)
                if confere:
                    esperado[ident] = {"consulta": passo[2].strip(), "ordem": opcoes.get("ordem", False)}
                topo = f"%%kql {ident}\n" if confere else "%%kql\n"
                aviso = "" if confere else "\n\n_Este não tem conferência automática: o resultado muda a cada execução._"
                cells += [md(f"### {ident} " + passo[1] + aviso), code(topo + ("" if pratica else passo[2].strip()))]
        cells.append(md("## Fechamento\n\n- O que eu aprendi hoje:\n- Uma consulta que quero guardar:\n"
                        "- O que ainda não ficou claro:\n"))
        destino = RAIZ / pasta / nome
        destino.parent.mkdir(exist_ok=True)
        if pratica and destino.exists():
            print("já existe, mantido:", destino.relative_to(RAIZ))
            continue
        destino.write_text(json.dumps(caderno(cells), ensure_ascii=False, indent=1), encoding="utf-8")
    total += k
    print(f"cap {n:02d}: {k} passos -> {nome}")
(RAIZ / "comum" / "esperado.json").write_text(json.dumps(esperado, ensure_ascii=False, indent=1), encoding="utf-8")
print("Total de passos:", total, "| conferidos automaticamente:", len(esperado))
