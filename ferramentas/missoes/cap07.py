TITULO = "Union e join: juntando fontes diferentes"
MISSAO = (
    "Um ataque deixa rastros em várias tabelas: o e-mail em `EmailEvents`, o link em `EmailUrlInfo`, o login em "
    "`SecurityEvent`, o alerta em `SecurityAlert`. `union` empilha tabelas (mais linhas); `join` combina linhas de "
    "duas tabelas por uma chave (mais colunas). Você vai praticar os tipos de join que importam: `inner`, "
    "`leftouter` e `leftanti` (o que existe de um lado e falta do outro), inclusive com chaves de nomes diferentes."
)
ENTREGA = "empilhar tabelas com union e cruzar tabelas com join inner, leftouter e leftanti."
LEITURA = [("Must Learn KQL, partes 18 e 19", "https://github.com/rod-trent/MustLearnKQL"),
           ("Operador union", "https://learn.microsoft.com/kusto/query/union-operator"),
           ("Operador join e seus tipos", "https://learn.microsoft.com/kusto/query/join-operator"),
           ("Boas práticas de join", "https://learn.microsoft.com/kusto/query/best-practices")]

PASSOS = [
    ("texto",
     "## Ideia em 30 segundos\n"
     "- `union A, B`: as linhas de A e as de B juntas; colunas que só existem de um lado ficam vazias do outro. "
     "`union withsource=Tabela Device*` aceita curinga e marca a origem.\n"
     "- `A | join kind=inner (B) on Chave`: só as chaves que existem nos dois. Com nomes diferentes: "
     "`on $left.ColA == $right.ColB`.\n"
     "- `kind=leftouter`: tudo de A, com B quando houver. `kind=leftanti`: as linhas de A **sem** par em B.\n"
     "- O `join` padrão do KQL (`innerunique`) tira duplicatas da esquerda: escreva o `kind` sempre, para não ter "
     "surpresa.\n"
     "- Regra de desempenho: resuma e filtre **antes** do join; a tabela menor de preferência à esquerda."),

    ("kql",
     "**Empilhando.** `union` de `SecurityEvent` e `SigninLogs`, contando por `Type` (coluna `Linhas`).",
     r'''union SecurityEvent, SigninLogs
| summarize Linhas = count() by Type'''),

    ("kql",
     "**Curinga.** Todas as tabelas que começam com `Device`: `union withsource=Tabela Device*` e conte por "
     "`Tabela` (coluna `Linhas`).",
     r'''union withsource=Tabela Device*
| summarize Linhas = count() by Tabela'''),

    ("kql",
     "**E-mail e link.** Junte `EmailEvents` com `EmailUrlInfo` pela `NetworkMessageId` (`kind=inner`) e mostre "
     "`Subject, RecipientEmailAddress, Url, DeliveryAction`.",
     r'''EmailEvents
| join kind=inner (EmailUrlInfo) on NetworkMessageId
| project Subject, RecipientEmailAddress, Url, DeliveryAction'''),

    ("kql",
     "**Quem nunca gerou evento de segurança?** Computadores distintos do `Heartbeat` que **não** aparecem em "
     "`SecurityEvent` (`kind=leftanti`, cada lado com `distinct Computer`).",
     r'''Heartbeat
| distinct Computer
| join kind=leftanti (SecurityEvent | distinct Computer) on Computer'''),

    ("kql",
     "**Situação de atualização.** Para cada computador do `Heartbeat` (distintos), traga de `UpdateSummary` as "
     "colunas `CriticalUpdatesMissing` e `SecurityUpdatesMissing` com `kind=leftouter`, e fique com quem tem "
     "informação (`isnotnull(CriticalUpdatesMissing)`). Mostre `Computer, CriticalUpdatesMissing, "
     "SecurityUpdatesMissing`.",
     r'''Heartbeat
| distinct Computer
| join kind=leftouter (UpdateSummary | project Computer, CriticalUpdatesMissing, SecurityUpdatesMissing) on Computer
| where isnotnull(CriticalUpdatesMissing)
| project Computer, CriticalUpdatesMissing, SecurityUpdatesMissing'''),

    ("kql",
     "**Força bruta que deu certo.** Resuma as falhas (4625) por `Account, IpAddress` com `Falhas = count()` e "
     "`UltimaFalha = max(TimeGenerated)`, só grupos com 10 ou mais. Junte (`inner`) com os sucessos (4624) "
     "resumidos por `Account, IpAddress` com `PrimeiroSucessoDepois = min(TimeGenerated)`. Fique com os casos em "
     "que o sucesso veio depois da última falha e mostre `Account, IpAddress, Falhas, UltimaFalha, "
     "PrimeiroSucessoDepois`.",
     r'''let falhas = SecurityEvent
    | where EventID == 4625
    | summarize Falhas = count(), UltimaFalha = max(TimeGenerated) by Account, IpAddress
    | where Falhas >= 10;
let sucessos = SecurityEvent
    | where EventID == 4624
    | summarize PrimeiroSucessoDepois = min(TimeGenerated) by Account, IpAddress;
falhas
| join kind=inner (sucessos) on Account, IpAddress
| where PrimeiroSucessoDepois > UltimaFalha
| project Account, IpAddress, Falhas, UltimaFalha, PrimeiroSucessoDepois'''),

    ("kql",
     "**Chaves com nomes diferentes.** Para cada alerta de `SecurityAlert`, quantos eventos de `SecurityEvent` "
     "existem no computador comprometido? Junte `on $left.CompromisedEntity == $right.Computer` (`inner`) e conte "
     "por `AlertName, CompromisedEntity` (coluna `Eventos`).",
     r'''SecurityAlert
| join kind=inner (SecurityEvent) on $left.CompromisedEntity == $right.Computer
| summarize Eventos = count() by AlertName, CompromisedEntity'''),

    ("texto",
     "## Para levar\n"
     "- `union` = mais linhas; `join` = mais colunas.\n"
     "- Sempre diga o `kind`. `leftanti` responde \"o que está faltando\" (máquinas sem agente, contas sem MFA, "
     "alertas sem dono).\n"
     "- Resuma antes de juntar: juntar 60 falhas a 400 sucessos é barato; juntar milhões de linhas brutas, não."),
]
