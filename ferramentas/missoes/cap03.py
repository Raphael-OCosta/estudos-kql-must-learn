TITULO = "Take, count e summarize: de linhas a respostas"
MISSAO = (
    "Ninguém lê 20 mil linhas. `summarize` transforma eventos em respostas: quantas falhas por conta, quantos "
    "usuários distintos, qual o último sinal de cada máquina, qual a média e o pico de CPU. É o operador mais usado "
    "em detecção e em painéis. Você vai praticar `count()`, `dcount()`, `countif()`, `avg/min/max`, "
    "`percentile()`, `make_set()` e o poderoso `arg_max()`."
)
ENTREGA = "agrupar e agregar com summarize, incluindo arg_max para pegar a linha mais recente de cada grupo."
LEITURA = [("Must Learn KQL, partes 9 a 11", "https://github.com/rod-trent/MustLearnKQL"),
           ("Operador summarize", "https://learn.microsoft.com/kusto/query/summarize-operator"),
           ("Funções de agregação", "https://learn.microsoft.com/kusto/query/aggregation-functions"),
           ("arg_max", "https://learn.microsoft.com/kusto/query/arg-max-aggregation-function")]

PASSOS = [
    ("texto",
     "## Ideia em 30 segundos\n"
     "- `take N` (ou `limit N`): N linhas quaisquer. Para espiar, nunca para concluir.\n"
     "- `count`: o total de linhas. `summarize count() by Coluna`: o total **por grupo**.\n"
     "- Forma geral: `| summarize Nome1 = agregacao1(...), Nome2 = agregacao2(...) by Grupo1, Grupo2`.\n"
     "- `dcount(col)`: valores distintos (aproximado em tabelas gigantes, exato nas pequenas). "
     "`countif(condição)`: conta só onde a condição vale.\n"
     "- `arg_max(TimeGenerated, *)`: a linha inteira com o maior `TimeGenerated` de cada grupo. É como se pega "
     "\"o estado mais recente\" de cada máquina ou usuário."),

    ("kql",
     "**Eventos por tipo.** Em `SecurityEvent`, conte as linhas por `EventID`, com a contagem na coluna `Total`.",
     r'''SecurityEvent
| summarize Total = count() by EventID'''),

    ("kql",
     "**Candidatos a força bruta.** Falhas de logon (4625) por `Account` e `Computer`, na coluna `Falhas`, só os "
     "grupos com 5 falhas ou mais (um `where` depois do `summarize`).",
     r'''SecurityEvent
| where EventID == 4625
| summarize Falhas = count() by Account, Computer
| where Falhas >= 5'''),

    ("kql",
     "**Distintos.** Em `SigninLogs`, quantos usuários diferentes (`Usuarios`) e quantos países diferentes "
     "(`Paises`) aparecem?",
     r'''SigninLogs
| summarize Usuarios = dcount(UserPrincipalName), Paises = dcount(Location)'''),

    ("kql",
     "**Sucesso e falha lado a lado.** Por `UserPrincipalName`, conte `Sucesso` (`ResultType == \"0\"`) e "
     "`Falha` (o resto) com `countif` e fique só com quem tem alguma falha.",
     r'''SigninLogs
| summarize Sucesso = countif(ResultType == "0"), Falha = countif(ResultType != "0") by UserPrincipalName
| where Falha > 0'''),

    ("kql",
     "**O último sinal de cada máquina.** Em `Heartbeat`, use `arg_max(TimeGenerated, OSName)` por `Computer` e "
     "mostre `Computer, UltimoSinal = TimeGenerated, OSName` (`project` também renomeia: `Novo = Antigo`).",
     r'''Heartbeat
| summarize arg_max(TimeGenerated, OSName) by Computer
| project Computer, UltimoSinal = TimeGenerated, OSName'''),

    ("kql",
     "**CPU por servidor.** No contador `\"% Processor Time\"` de `Perf`, calcule por `Computer`: `Media` "
     "(média arredondada com `round(..., 1)`), `P95` (`percentile(CounterValue, 95)`, também arredondado) e "
     "`Maximo`.",
     r'''Perf
| where CounterName == "% Processor Time"
| summarize Media = round(avg(CounterValue), 1), P95 = round(percentile(CounterValue, 95), 1),
            Maximo = max(CounterValue) by Computer'''),

    ("kql",
     "**De onde cada um entra.** Por `UserPrincipalName`, junte os países distintos em `Paises = "
     "make_set(Location)` e fique com quem entrou de mais de um país (`array_length(Paises) > 1`).",
     r'''SigninLogs
| summarize Paises = make_set(Location) by UserPrincipalName
| where array_length(Paises) > 1'''),

    ("kql",
     "**Volume faturável.** Em `Usage`, some `Quantity` por `DataType` só das linhas `IsBillable == true`, na "
     "coluna `MB` arredondada com `round(..., 1)`.",
     r'''Usage
| where IsBillable == true
| summarize MB = round(sum(Quantity), 1) by DataType'''),

    ("texto",
     "## Para levar\n"
     "- Pergunta de negócio → `where` (quem entra) + `summarize` (o que medir, por quem) + `where` (o que importa).\n"
     "- `arg_max(Tempo, *)` resolve \"o mais recente de cada\" sem join.\n"
     "- Nomeie as colunas agregadas: quem lê o resultado (ou o alerta) agradece."),
]
