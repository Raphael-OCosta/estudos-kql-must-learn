TITULO = "Order, top e let: ordem, ranking e consultas reutilizáveis"
MISSAO = (
    "`order by` e `top` respondem \"quais são os piores\". `let` dá nome a valores, listas, tabelas e até funções "
    "dentro da consulta: o limite de falhas vira um parâmetro, a lista de IPs suspeitos vira uma variável, uma "
    "subconsulta vira uma tabela reaproveitada. No Sentinel, listas como essa são as *watchlists*; aqui você as "
    "simula com `datatable`."
)
ENTREGA = "ordenar e ranquear resultados e escrever consultas parametrizadas com let (valores, tabelas e funções)."
LEITURA = [("Must Learn KQL, partes 16 e 17", "https://github.com/rod-trent/MustLearnKQL"),
           ("Operadores sort e top", "https://learn.microsoft.com/kusto/query/top-operator"),
           ("Instrução let", "https://learn.microsoft.com/kusto/query/let-statement"),
           ("Operador datatable", "https://learn.microsoft.com/kusto/query/datatable-operator")]

PASSOS = [
    ("texto",
     "## Ideia em 30 segundos\n"
     "- `order by Coluna desc` (ou `sort by`): ordena; `desc` é o padrão. `top 5 by Coluna`: ordena e corta em um "
     "passo, mais eficiente que `order by | take`.\n"
     "- `let nome = valor;` vem **antes** da consulta e termina com `;`. Valor pode ser número, texto, duração, "
     "data, lista (`dynamic([...])`), uma tabela (outra consulta) ou uma função (`(x:tipo) { ... }`).\n"
     "- `datatable(Col:tipo, ...)[ valores ]` cria uma tabelinha na hora: ótimo para listas de referência."),

    ("kql",
     "**Os 5 piores momentos de CPU.** Contador `\"% Processor Time\"`: as 5 maiores medições, com "
     "`TimeGenerated, Computer, CounterValue`.",
     r'''Perf
| where CounterName == "% Processor Time"
| top 5 by CounterValue desc
| project TimeGenerated, Computer, CounterValue''', {"ordem": True}),

    ("kql",
     "**Ranking com desempate.** Logins por `UserPrincipalName` (coluna `Logins`), do maior para o menor e, no "
     "empate, em ordem alfabética do usuário.",
     r'''SigninLogs
| summarize Logins = count() by UserPrincipalName
| order by Logins desc, UserPrincipalName asc''', {"ordem": True}),

    ("kql",
     "**Parâmetros com let.** Defina `let limite = 10;` e `let janela = 1h;`. Conte falhas (4625) por `Account`, "
     "`IpAddress` e `bin(TimeGenerated, janela)` (coluna `Falhas`) e fique com os grupos que chegam ao limite.",
     r'''let limite = 10;
let janela = 1h;
SecurityEvent
| where EventID == 4625
| summarize Falhas = count() by Account, IpAddress, bin(TimeGenerated, janela)
| where Falhas >= limite'''),

    ("kql",
     "**Lista de IPs suspeitos.** `let suspeitos = dynamic([\"45.155.205.233\", \"203.0.113.100\", "
     "\"203.0.113.88\"]);` e conte, em `SigninLogs`, as tentativas por `IPAddress` vindas desses IPs (coluna "
     "`Tentativas`).",
     r'''let suspeitos = dynamic(["45.155.205.233", "203.0.113.100", "203.0.113.88"]);
SigninLogs
| where IPAddress in (suspeitos)
| summarize Tentativas = count() by IPAddress'''),

    ("kql",
     "**Uma tabela no let.** Guarde em `contas_com_falha` as contas distintas com algum 4625. Depois conte, só "
     "para essas contas, os logons com sucesso (4624) por `Account` (coluna `Sucessos`).",
     r'''let contas_com_falha = SecurityEvent
    | where EventID == 4625
    | distinct Account;
SecurityEvent
| where EventID == 4624 and Account in (contas_com_falha)
| summarize Sucessos = count() by Account'''),

    ("kql",
     "**Uma função no let.** Crie `let NoExpediente = (t: datetime) { hourofday(t) between (8 .. 18) };` e conte, "
     "por `Account`, os logons com sucesso (4624) **fora** do expediente (`not(NoExpediente(TimeGenerated))`), "
     "coluna `ForaDoExpediente`.",
     r'''let NoExpediente = (t: datetime) { hourofday(t) between (8 .. 18) };
SecurityEvent
| where EventID == 4624
| where not(NoExpediente(TimeGenerated))
| summarize ForaDoExpediente = count() by Account'''),

    ("kql",
     "**Watchlist com datatable.** Monte `let vip = datatable(Usuario: string, Cargo: string) "
     "[\"ana.silva@company.com\", \"Diretora\", \"admin@company.com\", \"TI\"];` e mostre os logins "
     "**fora do Brasil** de pessoas VIP: `TimeGenerated, UserPrincipalName, Location, IPAddress`.",
     r'''let vip = datatable(Usuario: string, Cargo: string)
    ["ana.silva@company.com", "Diretora",
     "admin@company.com", "TI"];
SigninLogs
| where UserPrincipalName in ((vip | project Usuario)) and Location != "BR"
| project TimeGenerated, UserPrincipalName, Location, IPAddress'''),

    ("kql",
     "**O relógio do laboratório.** Com `let agora = datetime(2024-01-31 23:59:59);`, conte os logins com falha "
     "em `SigninLogs` nos \"últimos 7 dias\" (`TimeGenerated > agora - 7d`), por `UserPrincipalName` (coluna "
     "`Falhas`). Em produção você trocaria `agora - 7d` por `ago(7d)`.",
     r'''let agora = datetime(2024-01-31 23:59:59);
SigninLogs
| where TimeGenerated > agora - 7d
| where ResultType != "0"
| summarize Falhas = count() by UserPrincipalName'''),

    ("texto",
     "## Para levar\n"
     "- `top N by` em vez de `order by | take N`.\n"
     "- Tudo que é \"número mágico\" (limite, janela, lista) vira `let` no topo: a regra fica legível e fácil de "
     "ajustar.\n"
     "- `let` com tabela evita repetir subconsultas; com função, evita repetir lógica."),
]
