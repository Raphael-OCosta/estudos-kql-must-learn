TITULO = "Além do básico: parse, mv-expand, séries e anomalias"
MISSAO = (
    "A parte 21 do Must Learn KQL e o material avançado reúnem as ferramentas que separam quem consulta de quem "
    "investiga: `parse` e `extract` para tirar campos de texto livre, `mv-expand` para abrir listas, "
    "`make-series` com `series_decompose_anomalies` para achar picos sem escolher limite à mão, funções de rede "
    "(`ipv4_is_private`) e `materialize` para reaproveitar um resultado caro. No fim, as regras de desempenho que "
    "valem em qualquer tabela grande."
)
ENTREGA = "extrair campos de texto, abrir listas, detectar anomalias em séries e escrever consultas eficientes."
LEITURA = [("Must Learn KQL, parte 21 e Advanced_KQL", "https://github.com/rod-trent/MustLearnKQL"),
           ("Operador parse", "https://learn.microsoft.com/kusto/query/parse-operator"),
           ("Operador mv-expand", "https://learn.microsoft.com/kusto/query/mv-expand-operator"),
           ("make-series e anomalias", "https://learn.microsoft.com/kusto/query/series-decompose-anomalies-function"),
           ("Boas práticas de consulta", "https://learn.microsoft.com/kusto/query/best-practices")]

PASSOS = [
    ("texto",
     "## Ideia em 30 segundos\n"
     "- `parse Coluna with Fixo1 Campo1:tipo Fixo2 Campo2:tipo`: recorta texto por pedaços fixos. "
     "`extract(@\"regex(grupo)\", 1, Coluna)` faz o mesmo com expressão regular.\n"
     "- `mv-expand Lista`: uma linha por elemento da lista (o inverso de `make_set`).\n"
     "- `make-series Media = avg(X) default = 0 on TimeGenerated from A to B step 1h by Grupo`: uma série "
     "completa, com zero onde não houve dado. `series_decompose_anomalies(serie, limiar)` marca 1 nos picos e -1 "
     "nos vales.\n"
     "- `materialize(subconsulta)`: calcula uma vez e reaproveita no resto da consulta."),

    ("kql",
     "**parse.** A coluna `Activity` de `SecurityEvent` vem como `\"4625 - An account failed to log on\"`. Use "
     "`parse Activity with Codigo: int \" - \" Descricao: string` e mostre os pares distintos `Codigo, Descricao`.",
     r'''SecurityEvent
| parse Activity with Codigo: int " - " Descricao: string
| distinct Codigo, Descricao'''),

    ("kql",
     "**extract.** Em `DeviceProcessEvents`, tire a URL de dentro das linhas de comando com `Url = extract("
     "@\"(https?://[^\\s'\\x22)]+)\", 1, ProcessCommandLine)`, fique com as não vazias e mostre `DeviceName, Url`. "
     "Dentro de `@\"...\"` a barra não escapa nada; por isso a aspa dupla entra como `\\x22`.",
     r'''DeviceProcessEvents
| extend Url = extract(@"(https?://[^\s'\x22)]+)", 1, ProcessCommandLine)
| where isnotempty(Url)
| project DeviceName, Url'''),

    ("kql",
     "**mv-expand.** `Tactics` em `SecurityAlert` é uma lista. Abra com `mv-expand Tatica = Tactics to typeof("
     "string)` e conte alertas por `Tatica` (coluna `Alertas`).",
     r'''SecurityAlert
| mv-expand Tatica = Tactics to typeof(string)
| summarize Alertas = count() by Tatica'''),

    ("kql",
     "**IP interno ou externo.** Em `SecurityEvent`, com `IpAddress` preenchido, crie `Privado = "
     "ipv4_is_private(IpAddress)` e conte eventos por `Privado` (coluna `Eventos`).",
     r'''SecurityEvent
| where isnotempty(IpAddress)
| extend Privado = ipv4_is_private(IpAddress)
| summarize Eventos = count() by Privado'''),

    ("kql",
     "**Anomalia sem escolher limite.** Faça a série de CPU média por hora do `SRV-SQL01` em janeiro "
     "(`make-series Media = avg(CounterValue) default = 0 on TimeGenerated from datetime(2024-01-01) to "
     "datetime(2024-02-01) step 1h`), calcule `Anomalias = series_decompose_anomalies(Media, 3)`, abra as três "
     "listas com `mv-expand TimeGenerated to typeof(datetime), Media to typeof(double), Anomalias to typeof(int)` e "
     "mostre `TimeGenerated, Media` só dos picos (`Anomalias == 1`).",
     r'''Perf
| where Computer == "SRV-SQL01" and CounterName == "% Processor Time"
| make-series Media = avg(CounterValue) default = 0 on TimeGenerated from datetime(2024-01-01) to datetime(2024-02-01) step 1h
| extend Anomalias = series_decompose_anomalies(Media, 3)
| mv-expand TimeGenerated to typeof(datetime), Media to typeof(double), Anomalias to typeof(int)
| where Anomalias == 1
| project TimeGenerated, Media'''),

    ("tarefa",
     "**Veja a anomalia.** Traga a série inteira do `SRV-SQL01` (sem o filtro de anomalia) e desenhe, marcando os "
     "pontos anômalos em vermelho.",
     r'''serie = kql("""Perf
| where Computer == "SRV-SQL01" and CounterName == "% Processor Time"
| make-series Media = avg(CounterValue) default = 0 on TimeGenerated from datetime(2024-01-01) to datetime(2024-02-01) step 1h
| extend Anomalias = series_decompose_anomalies(Media, 3)
| mv-expand TimeGenerated to typeof(datetime), Media to typeof(double), Anomalias to typeof(int)""")
import matplotlib.pyplot as plt
serie["TimeGenerated"] = pd.to_datetime(serie["TimeGenerated"]).dt.tz_localize(None)
picos = serie[serie["Anomalias"] == 1]
fig, ax = plt.subplots(figsize=(11, 3))
ax.plot(serie["TimeGenerated"], serie["Media"])
ax.scatter(picos["TimeGenerated"], picos["Media"], color="red", zorder=3)
ax.set_title("CPU do SRV-SQL01 (média por hora)");'''),

    ("kql",
     "**materialize.** Guarde `let falhas = materialize(SecurityEvent | where EventID == 4625);` e, a partir dela, "
     "monte uma tabela com duas linhas: `union (falhas | summarize Valor = count() | extend Medida = \"falhas\"), "
     "(falhas | summarize Valor = dcount(Account) | extend Medida = \"contas\")`. Mostre `Medida, Valor`.",
     r'''let falhas = materialize(SecurityEvent | where EventID == 4625);
union (falhas | summarize Valor = count() | extend Medida = "falhas"),
      (falhas | summarize Valor = dcount(Account) | extend Medida = "contas")
| project Medida, Valor'''),

    ("kql",
     "**Os 2 maiores de cada.** Em `SigninLogs`, para cada `Location`, os 2 usuários com mais logins: "
     "`summarize Logins = count() by Location, UserPrincipalName` e depois "
     "`partition hint.strategy=native by Location (order by Logins desc, UserPrincipalName asc | take 2)`. O `top` aceita só uma coluna de ordenação; para desempatar, use `order by` + `take`.",
     r'''SigninLogs
| summarize Logins = count() by Location, UserPrincipalName
| partition hint.strategy=native by Location (order by Logins desc, UserPrincipalName asc | take 2)'''),

    ("texto",
     "## Regras de desempenho\n"
     "1. Filtre o tempo primeiro (`where TimeGenerated ...`): o motor pula partes inteiras dos dados.\n"
     "2. `has` antes de `contains`; `==` antes de `=~`; termos inteiros usam o índice.\n"
     "3. `project` cedo em tabelas largas.\n"
     "4. `summarize` antes de `join`; tabela menor à esquerda.\n"
     "5. `materialize` quando a mesma subconsulta aparece mais de uma vez.\n"
     "6. Evite `search *` e `union *` em produção: diga as tabelas."),
]
