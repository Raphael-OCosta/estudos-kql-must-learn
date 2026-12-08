"""Gera o guia da trilha prática (guia_pdf/guia_trilha.html -> Guia_de_Estudos.pdf) a partir das missões.

Uso (na raiz):  .venv\\Scripts\\python.exe ferramentas\\gerar_guia.py   (precisa do Microsoft Edge)
"""
import html
import json
import importlib.util
import re
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
C = json.loads((RAIZ / "ferramentas" / "curso.json").read_text(encoding="utf-8"))
E = html.escape


def carregar(arq):
    spec = importlib.util.spec_from_file_location(arq.stem, arq)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


linhas, total = [], 0
for arq in sorted((RAIZ / "ferramentas" / "missoes").glob("cap*.py")):
    m = carregar(arq)
    n = int(re.search(r"\d+", arq.stem).group())
    passos = sum(1 for p in m.PASSOS if p[0] in ("tarefa", "kql"))
    modulos = [p[2] for p in m.PASSOS if p[0] == "arquivo"]
    total += passos
    linhas.append(f"<tr><td>{n}</td><td><b>{E(m.TITULO)}</b><br><span class='p'>{re.sub(r'`([^`]+)`', r'<code>\1</code>', E(m.ENTREGA.replace('PKG/', C['pkg_praticar'] + '/')))}</span></td>"
                  f"<td>{passos}</td></tr>")

CSS = """
@page{size:A4;margin:16mm 15mm 18mm 15mm}html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{font-family:"Segoe UI",Calibri,Arial,sans-serif;color:#1f2933;font-size:11pt;line-height:1.55;margin:0}
.pg{break-after:page}.capa{height:250mm;display:flex;flex-direction:column;justify-content:center;
background:linear-gradient(160deg,#2f2a6b,#2f7d6d);color:#fff;border-radius:10px;padding:0 16mm}
.capa .tag{letter-spacing:.2em;text-transform:uppercase;font-size:10pt;opacity:.85}
.capa h1{font-size:30pt;margin:4mm 0 2mm;line-height:1.15}.capa h2{font-weight:400;font-size:15pt;color:#fff;border:0;margin:0 0 10mm}
.capa .lema{font-size:13pt;border-left:4px solid #9fe0c9;padding-left:5mm;max-width:145mm}
h2{color:#2f2a6b;font-size:18pt;margin:0 0 4mm;padding-bottom:2mm;border-bottom:2px solid #e6eef6}
h3{color:#2f2a6b;font-size:13pt;margin:6mm 0 2mm}code{font-family:Consolas,monospace;font-size:9.3pt;background:#f2f5f8;padding:0 4px;border-radius:3px}
kbd{border:1px solid #c9d2db;border-bottom-width:2px;border-radius:4px;padding:0 5px;font-size:9.5pt}
.passo{display:flex;gap:4mm;margin:0 0 3.5mm;break-inside:avoid}.n{flex:0 0 9mm;height:9mm;border-radius:50%;background:#2f2a6b;color:#fff;display:flex;align-items:center;justify-content:center;font-weight:700}
.box{border-radius:7px;padding:3mm 5mm;margin:3mm 0;break-inside:avoid}.dica{background:#e8f5ee;border-left:4px solid #2e7d5b}.aviso{background:#fff5df;border-left:4px solid #a86b00}
table{border-collapse:collapse;width:100%;font-size:9.8pt;margin:2mm 0}th{background:#2f2a6b;color:#fff;text-align:left;padding:2mm}
td{padding:1.6mm 2mm;border-bottom:1px solid #e3e8ee;vertical-align:top}tr:nth-child(even) td{background:#f7f9fb}.p{color:#5b6b7a;font-size:9pt}
.linha{display:flex;gap:3mm;margin:2mm 0}.min{flex:0 0 22mm;font-weight:700;color:#2f7d6d}
"""

desafios = "".join(f"<li>{d}</li>" for d in C["desafios"])
corpo = f"""
<section class="pg capa"><div class="tag">Guia de estudos · trilha prática</div>
<h1>{C['livro']}</h1><h2>{C['subtitulo']}</h2>
<p class="lema">{C['lema']}</p></section>

<section class="pg"><h2>1. Como o curso funciona</h2>
<div class="passo"><div class="n">1</div><div><b>Missão</b>: cada capítulo abre com o problema real e as ideias em 30 segundos.</div></div>
<div class="passo"><div class="n">2</div><div><b>Exercício</b>: uma célula que começa com <code>%%kql 3.2</code>. Escreva a consulta embaixo dessa linha e rode com <kbd>Shift</kbd>+<kbd>Enter</kbd>.</div></div>
<div class="passo"><div class="n">3</div><div><b>Conferidor</b>: ele roda a consulta do gabarito no seu cluster e compara colunas e linhas. Responde <i>Certo!</i> ou diz o que falta (colunas, quantidade de linhas, valores, ordem).</div></div>
<div class="passo"><div class="n">4</div><div><b>Python quando ajuda</b>: gráficos, simulação do agendador de regras e o relatório final usam <code>kql(consulta)</code>, que devolve um DataFrame.</div></div>
<div class="passo"><div class="n">5</div><div><b>Gabarito</b> em <code>resolvidos/</code>. Travou por mais de 10 minutos? Olhe, entenda e escreva de novo sem copiar.</div></div>
<h3>Ambiente</h3>
<p>Seu cluster gratuito <b>Kusto.Free</b> (<code>aka.ms/kustofree</code>) com o banco <code>MustLearnKQL</code>, configurado em <code>comum/config.json</code>. O modelo está em <code>config.exemplo.json</code>. Com conta pessoal, use em <code>autoridade</code> o ID do locatário do seu diretório (Microsoft Entra ID, Visão geral) e mantenha <code>cliente_app = "azure-cli"</code>. Depois rode <code>kql.identidade()</code> e execute no portal o <code>.add database ... admins</code> que ele imprime. O login abre o navegador uma vez; o token fica guardado criptografado pelo Windows em <code>comum/.token_cache.bin</code>. Python 3.12 num <code>.venv</code> com <code>azure-kusto-data</code>.</p>
<h3>Primeira vez</h3>
<div class="passo"><div class="n">1</div><div>Abra o VS Code pelo atalho <b>Projetos e Estudos</b> e entre na pasta <code>{C['pasta']}</code>.</div></div>
<div class="passo"><div class="n">2</div><div>Abra <code>praticar/cap01_…ipynb</code>, clique em <b>Select Kernel</b> e escolha o <b>.venv</b> desta pasta.</div></div>
<div class="passo"><div class="n">3</div><div>Rode a Preparação e a célula <i>Montar o laboratório</i>: ela cria as 28 tabelas e carrega cerca de 22 mil linhas (só na primeira vez).</div></div>
</section>

<section class="pg"><h2>2. As 21 partes do Must Learn KQL no curso</h2>
<table><tr><th>Partes</th><th>Assunto</th><th>Capítulo</th></tr>
<tr><td>1–3, 6, 7</td><td>Ferramentas, fluxo de trabalho, interface, esquema</td><td>1</td></tr>
<tr><td>4, 5, 8</td><td><code>search</code>, <code>where</code>, operadores de texto e tempo</td><td>2</td></tr>
<tr><td>9–11</td><td><code>take</code>, <code>count</code>, <code>summarize</code>, <code>arg_max</code></td><td>3</td></tr>
<tr><td>12</td><td><code>render</code>, <code>bin</code> e funções de tempo (gráficos no pandas)</td><td>4</td></tr>
<tr><td>13–15</td><td><code>extend</code>, <code>project</code>, <code>distinct</code>, JSON (<code>dynamic</code>)</td><td>5</td></tr>
<tr><td>16–17</td><td><code>order</code>, <code>top</code>, <code>let</code> e watchlists com <code>datatable</code></td><td>6</td></tr>
<tr><td>18–19</td><td><code>union</code> e <code>join</code> (inner, leftouter, leftanti)</td><td>7</td></tr>
<tr><td>20</td><td>Primeira regra de detecção: força bruta, pulverização de senha, viagem impossível</td><td>8</td></tr>
<tr><td>21 e avançado</td><td><code>parse</code>, <code>extract</code>, <code>mv-expand</code>, <code>make-series</code>, anomalias, desempenho</td><td>9</td></tr>
<tr><td>Tudo</td><td>Investigação completa do incidente de 15/01 com linha do tempo e relatório</td><td>10</td></tr>
</table>
<h3>O que está escondido nos dados</h3>
<p>Janeiro de 2024 inteiro: logons, logins no Entra ID, CPU, disco e sinais dos agentes. Para descobrir ao longo do curso: o ataque de 15/01 (phishing, malware, persistência, Mimikatz), força bruta em 20/01, viagem impossível em 24/01, pulverização de senha em 27/01, pico de CPU, disco enchendo e uma máquina que parou de responder.</p>
</section>

<section class="pg"><h2>3. Mapa do curso ({total} passos)</h2>
<table><tr><th>Cap.</th><th>Missão e entrega</th><th>Passos</th></tr>{''.join(linhas)}</table>
<h3>Rotina de 60 minutos</h3>
<div class="linha"><div class="min">0–5 min</div><div>Rode a Preparação e refaça de cabeça a última consulta do dia anterior.</div></div>
<div class="linha"><div class="min">5–45 min</div><div>Resolva os exercícios em ordem até o conferidor dizer <i>Certo!</i>.</div></div>
<div class="linha"><div class="min">45–55 min</div><div>Rode uma das consultas no portal (dataexplorer.azure.com) e troque o fim por <code>| render timechart</code> quando couber.</div></div>
<div class="linha"><div class="min">55–60 min</div><div>Anote uma consulta que quer guardar e faça commit + Sync no VS Code.</div></div>
<div class="box dica">{C['pdf']}. Explicações, exercícios, dados extras e conferidor deste curso são autorais.</div>
</section>
"""

saida = RAIZ / "guia_pdf" / "guia_trilha.html"
saida.parent.mkdir(exist_ok=True)
saida.write_text(f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Guia {C['livro']}</title>'
                 f"<style>{CSS}</style></head><body>{corpo}</body></html>", encoding="utf-8")
pdf = RAIZ / "Guia_de_Estudos.pdf"
edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
import tempfile
perfil = tempfile.mkdtemp(prefix="edge_guia_")      # perfil separado: funciona mesmo com o Edge aberto
subprocess.run([edge, "--headless=new", "--disable-gpu", f"--user-data-dir={perfil}", "--no-pdf-header-footer",
                f"--print-to-pdf={pdf}", saida.as_uri()], check=True, capture_output=True, timeout=120)
import time
for _ in range(60):                                  # o Edge às vezes termina de gravar depois de sair
    if pdf.exists():
        break
    time.sleep(0.5)
print("Guia gerado:", pdf, pdf.exists())
