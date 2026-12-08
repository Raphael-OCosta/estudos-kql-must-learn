TITULO = "Tempo, bin e gráficos: quando as coisas acontecem"
MISSAO = (
    "Segurança e operação são sobre **quando**: o pico de falhas às 2h da manhã, o disco que encolhe dia a dia, a "
    "máquina que parou de mandar sinal. Você vai agrupar o tempo em baldes com `bin()`, usar funções de data "
    "(`startofday`, `dayofweek`, `hourofday`, `format_datetime`) e desenhar os resultados. No portal o `render` "
    "faz o gráfico; aqui você traz o resultado para o Python e desenha com o pandas, o que serve para relatórios."
)
ENTREGA = "séries por hora e por dia com bin, filtros por dia da semana e hora, e gráficos a partir de consultas."
LEITURA = [("Must Learn KQL, parte 12 (render, bin e tempo)", "https://github.com/rod-trent/MustLearnKQL"),
           ("Função bin", "https://learn.microsoft.com/kusto/query/bin-function"),
           ("Funções de data e hora", "https://learn.microsoft.com/kusto/query/datetime-timespan-arithmetic"),
           ("Operador render", "https://learn.microsoft.com/kusto/query/render-operator")]

PASSOS = [
    ("texto",
     "## Ideia em 30 segundos\n"
     "- `bin(TimeGenerated, 1h)` arredonda cada horário para o começo da sua hora: todos os eventos das 14h viram "
     "um grupo. Com `summarize ... by bin(...)` você tem uma série temporal.\n"
     "- Duração (`timespan`) se escreve `30m`, `1h`, `7d`. Data menos data dá duração; data mais duração dá data.\n"
     "- `dayofweek()` devolve dias como duração: domingo é `0d`, sábado é `6d`. `hourofday()` devolve 0 a 23.\n"
     "- No portal: `| render timechart`. No Python: `kql(...)` + `DataFrame.plot()`."),

    ("kql",
     "**Logons por dia.** Logons com sucesso (4624) por dia (`Dia = bin(TimeGenerated, 1d)`), na coluna "
     "`Logons`, em ordem de data (`order by Dia asc`).",
     r'''SecurityEvent
| where EventID == 4624
| summarize Logons = count() by Dia = bin(TimeGenerated, 1d)
| order by Dia asc''', {"ordem": True}),

    ("tarefa",
     "**O gráfico.** Rode a mesma consulta com `kql()` e desenhe uma linha. Repare nos fins de semana.",
     r'''logons = kql("""SecurityEvent
| where EventID == 4624
| summarize Logons = count() by Dia = bin(TimeGenerated, 1d)
| order by Dia asc""")
logons.plot(x="Dia", y="Logons", figsize=(10, 3), title="Logons por dia (janeiro de 2024)", legend=False);'''),

    ("kql",
     "**A hora do ataque.** Falhas de logon (4625) por hora (`Hora = bin(TimeGenerated, 1h)`), coluna `Falhas`, e "
     "fique com as 2 horas de mais falhas (`top 2 by Falhas`).",
     r'''SecurityEvent
| where EventID == 4625
| summarize Falhas = count() by Hora = bin(TimeGenerated, 1h)
| top 2 by Falhas''', {"ordem": True}),

    ("kql",
     "**O pico de CPU.** CPU média (`Media`, arredondada a 1 casa) do `SRV-SQL01` por hora no dia 15/01/2024, em "
     "ordem de tempo.",
     r'''Perf
| where TimeGenerated between (datetime(2024-01-15) .. datetime(2024-01-15 23:59:59))
| where Computer == "SRV-SQL01" and CounterName == "% Processor Time"
| summarize Media = round(avg(CounterValue), 1) by Hora = bin(TimeGenerated, 1h)
| order by Hora asc''', {"ordem": True}),

    ("tarefa",
     "**Disco encolhendo.** Traga o espaço livre médio por dia e por servidor (`Free Megabytes`) e desenhe uma linha "
     "por servidor (`pivot` no pandas). Qual servidor está enchendo rápido?",
     r'''disco = kql("""Perf
| where CounterName == "Free Megabytes" and Computer startswith "SRV"
| summarize LivreMB = avg(CounterValue) by Dia = bin(TimeGenerated, 1d), Computer""")
disco.pivot(index="Dia", columns="Computer", values="LivreMB").plot(figsize=(10, 3), title="Espaço livre (MB)");'''),

    ("kql",
     "**A máquina calada.** Pelo `Heartbeat`, quais computadores mandaram o último sinal antes de "
     "`datetime(2024-01-30)`? Mostre `Computer` e `UltimoSinal`.",
     r'''Heartbeat
| summarize UltimoSinal = max(TimeGenerated) by Computer
| where UltimoSinal < datetime(2024-01-30)'''),

    ("kql",
     "**Fora do expediente.** Logons com sucesso (4624) em fim de semana: `dayofweek(TimeGenerated)` igual a `0d` "
     "(domingo) ou `6d` (sábado). Conte por `Account` na coluna `LogonsFimDeSemana`.",
     r'''SecurityEvent
| where EventID == 4624
| where dayofweek(TimeGenerated) in (0d, 6d)
| summarize LogonsFimDeSemana = count() by Account'''),

    ("kql",
     "**Formatando datas.** Logins em `SigninLogs` por dia formatado como texto (`Dia = format_datetime("
     "TimeGenerated, \"yyyy-MM-dd\")`) só da última semana de janeiro (a partir de 25/01), coluna `Logins`.",
     r'''SigninLogs
| where TimeGenerated >= datetime(2024-01-25)
| summarize Logins = count() by Dia = format_datetime(TimeGenerated, "yyyy-MM-dd")'''),

    ("texto",
     "## Para levar\n"
     "- `summarize ... by bin(TimeGenerated, X)` é a base de qualquer gráfico de tempo.\n"
     "- Escolha o balde pelo período: 1 dia de dados pede 5m ou 1h; 1 mês pede 1h ou 1d.\n"
     "- No portal, troque o fim da consulta por `| render timechart` e compare com o seu gráfico do pandas."),
]
