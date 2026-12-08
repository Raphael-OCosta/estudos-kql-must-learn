TITULO = "Ferramentas, fluxo e primeiro contato com o KQL"
MISSAO = (
    "KQL (Kusto Query Language) é a linguagem de consulta do Azure Data Explorer, do Log Analytics, do Microsoft "
    "Sentinel, do Defender XDR e do Real-Time Intelligence do Fabric. Neste capítulo você monta o laboratório no seu "
    "cluster Kusto.Free (28 tabelas de segurança, mais de 20 mil linhas de janeiro de 2024), entende o **fluxo com "
    "pipe** (`|`) e faz as primeiras consultas: olhar linhas, contar, ver o esquema e o período dos dados."
)
ENTREGA = "conectar ao cluster, criar o laboratório, ler o esquema de uma tabela e escrever consultas de uma linha."
LEITURA = [("Must Learn KQL, partes 1 a 3, 6 e 7 (Rod Trent)", "https://github.com/rod-trent/MustLearnKQL"),
           ("Visão geral do KQL", "https://learn.microsoft.com/kusto/query/"),
           ("Cluster gratuito (Kusto.Free)", "https://learn.microsoft.com/azure/data-explorer/start-for-free"),
           ("Interface web do Azure Data Explorer", "https://dataexplorer.azure.com")]

PASSOS = [
    ("texto",
     "## Ideia em 30 segundos\n"
     "- **Cluster** > **banco de dados** > **tabelas**. Seu cluster gratuito tem um banco; o laboratório cria as "
     "tabelas nele.\n"
     "- Uma consulta KQL começa pelo **nome da tabela** e passa os dados por **operadores** separados por `|`, de "
     "cima para baixo, como uma linha de montagem: `Tabela | filtra | resume | ordena`.\n"
     "- Nomes de tabelas, colunas e operadores **diferenciam maiúsculas de minúsculas**: `SecurityEvent` funciona, "
     "`securityevent` não.\n"
     "- Comandos de **controle** começam com ponto (`.show tables`, `.create table`) e mexem no banco; consultas "
     "só leem.\n"
     "- Comentário é `//`. Use à vontade."),

    ("pronto",
     "**Montar o laboratório.** Na primeira vez abre o navegador para você entrar com a conta do cluster (o token "
     "fica guardado criptografado em `comum/.token_cache.bin`). Cria as 28 tabelas e carrega os dados; nas próximas "
     "vezes só confere as contagens.",
     r'''from laboratorio import preparar
contagens = preparar()
pd.Series(contagens).sort_values(ascending=False).head(10)'''),

    ("kql",
     "**Liste as tabelas do banco** com o comando de controle `.show tables`.",
     r'''.show tables''', {"conferir": False}),

    ("kql",
     "**Olhe 5 linhas** de `SecurityEvent` com o operador `take`. Repare que as linhas vêm em qualquer ordem: "
     "`take` não garante quais.",
     r'''SecurityEvent
| take 5''', {"conferir": False}),

    ("kql",
     "**Quantas linhas** tem a tabela `SecurityEvent`? Use o operador `count`.",
     r'''SecurityEvent
| count'''),

    ("kql",
     "**O esquema.** Mostre nome e tipo das colunas de `SigninLogs` com `getschema` e fique só com as colunas "
     "`ColumnName` e `ColumnType` (operador `project`).",
     r'''SigninLogs
| getschema
| project ColumnName, ColumnType'''),

    ("kql",
     "**Que período os dados cobrem?** Em `Heartbeat`, calcule `Inicio = min(TimeGenerated)` e `Fim = "
     "max(TimeGenerated)` com `summarize`. (Você vai ver `summarize` a fundo no capítulo 3; aqui é só copiar o "
     "formato: `| summarize Nome = funcao(coluna), ...`.)",
     r'''Heartbeat
| summarize Inicio = min(TimeGenerated), Fim = max(TimeGenerated)'''),

    ("texto",
     "**Por que isso importa:** os dados são de janeiro de 2024. Em consultas reais você filtra por "
     "`ago(1d)` (últimas 24 horas); aqui `ago()` não acharia nada. Por isso o curso usa datas fixas ou "
     "`let agora = datetime(2024-01-31 23:59:59)` (capítulo 6)."),

    ("kql",
     "**Uma linha de montagem.** Em `Perf`, fique só com as linhas do contador `\"% Processor Time\"` "
     "(`where CounterName == \"% Processor Time\"`) e conte quantas sobram.",
     r'''Perf
| where CounterName == "% Processor Time"
| count'''),

    ("pronto",
     "**Erro de propósito:** maiúsculas importam. Rode e leia a mensagem do servidor.",
     r'''try:
    kql("securityevent | count")
except Exception as e:
    print(type(e).__name__, "->", str(e).splitlines()[0][:200])'''),

    ("tarefa",
     "**KQL a partir do Python.** A função `kql(consulta)` devolve um DataFrame do pandas. Use-a para buscar as "
     "contagens de `Heartbeat` por computador (`Heartbeat | summarize Sinais = count() by Computer`) e mostre os 5 "
     "com menos sinais. Guarde esse computador: ele volta no capítulo 4.",
     r'''sinais = kql("Heartbeat | summarize Sinais = count() by Computer")
sinais.sort_values("Sinais").head(5)'''),

    ("texto",
     "## Para levar\n"
     "- Tabela primeiro, depois operadores com `|`, um por linha.\n"
     "- `take` para espiar, `count` para medir, `getschema` para conhecer as colunas.\n"
     "- O mesmo KQL roda no portal (dataexplorer.azure.com), no Sentinel, no Defender e no Fabric. Abra o seu "
     "cluster no navegador e rode uma das consultas acima lá também."),
]
