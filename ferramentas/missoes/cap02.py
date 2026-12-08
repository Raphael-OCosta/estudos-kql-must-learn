TITULO = "Search e where: achando a agulha no palheiro"
MISSAO = (
    "Investigação começa com uma pista: um nome de conta, um IP, um arquivo. `search` procura em todas as tabelas "
    "quando você ainda não sabe onde está; `where` filtra com precisão quando já sabe. Você vai aprender os "
    "operadores de texto (`==`, `=~`, `has`, `contains`, `startswith`, `in`), comparações de tempo e a regra de "
    "ouro de desempenho: filtre o tempo primeiro e prefira `has` a `contains`."
)
ENTREGA = "encontrar eventos por texto, por valor exato, por lista de valores e por intervalo de tempo."
LEITURA = [("Must Learn KQL, partes 4, 5 e 8", "https://github.com/rod-trent/MustLearnKQL"),
           ("Operador search", "https://learn.microsoft.com/kusto/query/search-operator"),
           ("Operador where", "https://learn.microsoft.com/kusto/query/where-operator"),
           ("Operadores de texto (has, contains...)", "https://learn.microsoft.com/kusto/query/datatypes-string-operators")]

PASSOS = [
    ("texto",
     "## Ideia em 30 segundos\n"
     "- `search \"texto\"` varre todas as colunas de todas as tabelas. Ótimo para começar, caro em produção. A coluna "
     "`$table` diz de onde veio cada linha.\n"
     "- `where` mantém só as linhas em que a condição é verdadeira. Junte condições com `and` / `or`.\n"
     "- Texto: `==` é exato e diferencia maiúsculas; `=~` ignora maiúsculas; `has` procura uma **palavra inteira** "
     "(rápido, usa índice); `contains` procura qualquer pedaço (lento); `startswith`/`endswith`; `in (...)` e "
     "`in~ (...)` para listas; `!` nega (`!=`, `!has`, `!in`).\n"
     "- Tempo: `datetime(2024-01-20)`, `between (inicio .. fim)` e comparações `>`, `<`."),

    ("kql",
     "**Onde aparece a conta `svc_backup`?** Use `search` e conte por tabela: `| summarize Linhas = count() by "
     "$table`.",
     r'''search "svc_backup"
| summarize Linhas = count() by $table'''),

    ("kql",
     "**Quantas falhas de logon** (evento 4625) há em `SecurityEvent`?",
     r'''SecurityEvent
| where EventID == 4625
| count'''),

    ("kql",
     "**Logins que falharam no Entra ID.** Em `SigninLogs`, `ResultType` é texto e `\"0\"` é sucesso. Mostre as "
     "falhas com as colunas `TimeGenerated, UserPrincipalName, ResultType, IPAddress, Location`.",
     r'''SigninLogs
| where ResultType != "0"
| project TimeGenerated, UserPrincipalName, ResultType, IPAddress, Location'''),

    ("kql",
     "**Lista de contas, sem ligar para maiúsculas.** Conte as falhas (4625) das contas `\"ADMIN\"` e "
     "`\"SVC_BACKUP\"` escritas assim mesmo, em maiúsculas. Dica: `in~`.",
     r'''SecurityEvent
| where EventID == 4625 and Account in~ ("ADMIN", "SVC_BACKUP")
| count'''),

    ("kql",
     "**Intervalo de tempo.** Quantos eventos o servidor `SRV-DC01` registrou no dia 20/01/2024 inteiro? Filtre o "
     "tempo **primeiro** com `between (datetime(2024-01-20) .. datetime(2024-01-20 23:59:59))`.",
     r'''SecurityEvent
| where TimeGenerated between (datetime(2024-01-20) .. datetime(2024-01-20 23:59:59))
| where Computer == "SRV-DC01"
| count'''),

    ("kql",
     "**Linha de comando suspeita.** Em `DeviceProcessEvents`, ache os processos cuja `ProcessCommandLine` tem "
     "qualquer uma das palavras `bypass`, `hidden` ou `sekurlsa` (`has_any`). Mostre `TimeGenerated, DeviceName, "
     "AccountName, ProcessCommandLine`.",
     r'''DeviceProcessEvents
| where ProcessCommandLine has_any ("bypass", "hidden", "sekurlsa")
| project TimeGenerated, DeviceName, AccountName, ProcessCommandLine'''),

    ("kql",
     "**Domínio de remetente.** Em `EmailEvents`, liste `SenderFromAddress, RecipientEmailAddress, Subject, "
     "DeliveryAction` dos e-mails cujo remetente termina em `.tk`.",
     r'''EmailEvents
| where SenderFromAddress endswith ".tk"
| project SenderFromAddress, RecipientEmailAddress, Subject, DeliveryAction'''),

    ("kql",
     "**has contra contains.** Conte as linhas de `SigninLogs` cuja `UserPrincipalName` **contém** o pedaço "
     "`\"silv\"`. Depois, numa célula sua, troque por `has \"silv\"` (dá zero) e por `has \"silva\"` (volta a "
     "achar). Por quê? O índice quebra `ana.silva@company.com` em termos inteiros (`ana`, `silva`, `company`, "
     "`com`): `has` só acha termos completos.",
     r'''SigninLogs
| where UserPrincipalName contains "silv"
| count'''),

    ("kql",
     "**Negação.** Em `SigninLogs`, quantos logins **com sucesso** vieram de fora do Brasil (`Location != \"BR\"`)?",
     r'''SigninLogs
| where ResultType == "0" and Location != "BR"
| count'''),

    ("texto",
     "## Para levar\n"
     "- `search` para explorar, `where` para trabalhar.\n"
     "- Ordem dos filtros: tempo primeiro, depois colunas com valor exato, por último texto livre.\n"
     "- `has` é rápido e procura palavras; `contains` acha pedaços mas lê tudo. Em tabelas de bilhões de linhas, "
     "essa escolha é a diferença entre segundos e minutos."),
]
