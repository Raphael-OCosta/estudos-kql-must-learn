TITULO = "Sua primeira regra de detecção: do KQL ao alerta"
MISSAO = (
    "No Microsoft Sentinel, uma regra analítica é uma consulta KQL que roda de tempos em tempos e gera um alerta "
    "quando devolve linhas. Você vai escrever três detecções clássicas sobre os dados de janeiro (força bruta, "
    "pulverização de senha e viagem impossível), guardá-las no banco como **funções armazenadas** (o equivalente "
    "à regra salva) e simular o agendador em Python: rodar a regra a cada janela e coletar os alertas."
)
ENTREGA = "três detecções prontas, funções armazenadas com parâmetros e uma simulação do agendamento de uma regra."
LEITURA = [("Must Learn KQL, parte 20 (primeira regra do Sentinel)", "https://github.com/rod-trent/MustLearnKQL"),
           ("Regras analíticas agendadas no Sentinel",
            "https://learn.microsoft.com/azure/sentinel/detect-threats-custom"),
           ("Funções armazenadas", "https://learn.microsoft.com/kusto/management/create-alter-function"),
           ("geo_distance_2points", "https://learn.microsoft.com/kusto/query/geo-distance-2points-function"),
           ("serialize e prev()", "https://learn.microsoft.com/kusto/query/prev-function")]

PASSOS = [
    ("texto",
     "## Anatomia de uma regra\n"
     "- **Consulta**: devolve uma linha por suspeita, com as entidades (conta, IP, máquina).\n"
     "- **Frequência** (de quanto em quanto tempo roda) e **período** (quanto tempo para trás olha). Ex.: roda a "
     "cada 1h olhando 1h.\n"
     "- **Limite**: quantas linhas disparam o alerta (normalmente \"mais de 0\").\n"
     "- **Mapeamento de entidades** e **agrupamento**: o mesmo atacante não deve gerar 50 alertas.\n"
     "- Uma boa regra é específica (poucos falsos positivos) e explica o porquê nas colunas."),

    ("kql",
     "**Força bruta no dia 20.** Entre `datetime(2024-01-20)` e `datetime(2024-01-21)`, falhas (4625) por "
     "`Account, Computer, IpAddress` em janelas de 15 minutos (`bin(TimeGenerated, 15m)`), coluna `Falhas`, só "
     "grupos com 20 ou mais.",
     r'''SecurityEvent
| where TimeGenerated between (datetime(2024-01-20) .. datetime(2024-01-21))
| where EventID == 4625
| summarize Falhas = count() by Account, Computer, IpAddress, bin(TimeGenerated, 15m)
| where Falhas >= 20'''),

    ("kql",
     "**Pulverização de senha.** O inverso da força bruta: **um IP, muitas contas**, poucas tentativas em cada. Em "
     "`SigninLogs`, falhas de senha (`ResultType == \"50126\"`) por `IPAddress` e hora, com `Contas = "
     "dcount(UserPrincipalName)` e `Tentativas = count()`, só onde `Contas >= 10`.",
     r'''SigninLogs
| where ResultType == "50126"
| summarize Contas = dcount(UserPrincipalName), Tentativas = count() by IPAddress, bin(TimeGenerated, 1h)
| where Contas >= 10'''),

    ("texto",
     "**Viagem impossível.** Para cada login com sucesso, compare com o login anterior **do mesmo usuário**: "
     "distância (km) dividida pelo tempo (h). Acima de ~900 km/h (um avião), é impossível. Para olhar \"a linha "
     "anterior\" o KQL precisa de ordem garantida: `order by` (ou `serialize`) e depois `prev(coluna)`."),

    ("kql",
     "**Viagem impossível, passo a passo.** Em `SigninLogs`, só sucessos (`ResultType == \"0\"`); crie `Lat = "
     "toreal(LocationDetails.geoCoordinates.latitude)` e `Lon` igual com `longitude`; descarte as nulas; ordene por "
     "`UserPrincipalName asc, TimeGenerated asc`; crie `LatAnt = prev(Lat)`, `LonAnt = prev(Lon)`, `TempoAnt = "
     "prev(TimeGenerated)`, `PaisAnt = prev(Location)` e `UsuarioAnt = prev(UserPrincipalName)`; fique com "
     "`UserPrincipalName == UsuarioAnt`; calcule `Km = round(geo_distance_2points(Lon, Lat, LonAnt, LatAnt) / 1000, "
     "0)` e `Horas = (TimeGenerated - TempoAnt) / 1h`; filtre `Horas > 0` e `Km / Horas > 900`. Mostre "
     "`UserPrincipalName, TempoAnt, PaisAnt, TimeGenerated, Location, Km, Horas`.",
     r'''SigninLogs
| where ResultType == "0"
| extend Lat = toreal(LocationDetails.geoCoordinates.latitude), Lon = toreal(LocationDetails.geoCoordinates.longitude)
| where isnotnull(Lat) and isnotnull(Lon)
| order by UserPrincipalName asc, TimeGenerated asc
| extend LatAnt = prev(Lat), LonAnt = prev(Lon), TempoAnt = prev(TimeGenerated), PaisAnt = prev(Location),
         UsuarioAnt = prev(UserPrincipalName)
| where UserPrincipalName == UsuarioAnt
| extend Km = round(geo_distance_2points(Lon, Lat, LonAnt, LatAnt) / 1000, 0), Horas = (TimeGenerated - TempoAnt) / 1h
| where Horas > 0 and Km / Horas > 900
| project UserPrincipalName, TempoAnt, PaisAnt, TimeGenerated, Location, Km, Horas'''),

    ("kql",
     "**Guardando a regra.** Crie a função armazenada `DeteccaoForcaBruta(inicio: datetime, fim: datetime, limite: "
     "int)` com o comando `.create-or-alter function with (folder = \"Deteccoes\", docstring = \"Falhas de logon "
     "em sequência\") DeteccaoForcaBruta(...) { ... }`. Dentro: a consulta do 8.1 usando os parâmetros (janela de "
     "15 minutos).",
     r'''.create-or-alter function with (folder = "Deteccoes", docstring = "Falhas de logon em sequência")
DeteccaoForcaBruta(inicio: datetime, fim: datetime, limite: int) {
    SecurityEvent
    | where TimeGenerated between (inicio .. fim)
    | where EventID == 4625
    | summarize Falhas = count() by Account, Computer, IpAddress, Janela = bin(TimeGenerated, 15m)
    | where Falhas >= limite
}''', {"conferir": False}),

    ("kql",
     "**Usando a regra.** Chame a função para o mês inteiro com limite 3: `DeteccaoForcaBruta(datetime(2024-01-01), "
     "datetime(2024-02-01), 3)`. Repare que ela acha os dois ataques (15/01 e 20/01).",
     r'''DeteccaoForcaBruta(datetime(2024-01-01), datetime(2024-02-01), 3)'''),

    ("kql",
     "**Funções do banco.** Liste as funções armazenadas com `.show functions`.",
     r'''.show functions''', {"conferir": False}),

    ("tarefa",
     "**Simulando o agendador.** Em Python, rode a regra a cada 6 horas de janeiro (janela = período = 6h) e "
     "monte uma tabela de alertas com a janela em que cada um disparou. É isso que o Sentinel faz por você.",
     r'''from datetime import datetime, timedelta, timezone
inicio = datetime(2024, 1, 1, tzinfo=timezone.utc)
alertas = []
for i in range(31 * 4):
    de, ate = inicio + timedelta(hours=6 * i), inicio + timedelta(hours=6 * (i + 1))
    r = kql(f"DeteccaoForcaBruta(datetime({de:%Y-%m-%dT%H:%M:%S}), datetime({ate:%Y-%m-%dT%H:%M:%S}), 3)")
    if len(r):
        alertas.append(r.assign(Execucao=ate))
alertas = pd.concat(alertas, ignore_index=True)
print(len(alertas), "linha(s) de alerta em", alertas["Execucao"].nunique(), "execução(ões) da regra")
alertas[["Execucao", "Account", "Computer", "IpAddress", "Falhas"]]'''),

    ("kql",
     "**Formato de alerta.** Transforme a saída da função num alerta legível: `AlertName = \"Força bruta\"`, "
     "`Severidade = iff(Falhas >= 30, \"Alta\", \"Média\")`, `Descricao = strcat(Falhas, \" falhas para \", "
     "Account, \" em \", Computer, \" vindas de \", IpAddress)` e `Entidades = bag_pack(\"conta\", Account, "
     "\"host\", Computer, \"ip\", IpAddress)`. Mostre `Janela, AlertName, Severidade, Descricao, Entidades`.",
     r'''DeteccaoForcaBruta(datetime(2024-01-01), datetime(2024-02-01), 3)
| extend AlertName = "Força bruta",
         Severidade = iff(Falhas >= 30, "Alta", "Média"),
         Descricao = strcat(Falhas, " falhas para ", Account, " em ", Computer, " vindas de ", IpAddress),
         Entidades = bag_pack("conta", Account, "host", Computer, "ip", IpAddress)
| project Janela, AlertName, Severidade, Descricao, Entidades'''),

    ("texto",
     "## Para levar\n"
     "- Detecção boa = consulta específica + limite justo + colunas que explicam o alerta.\n"
     "- Função armazenada = regra versionável, com parâmetros, reaproveitada por painéis e outras regras.\n"
     "- No Sentinel de verdade você cola a consulta em *Analytics > Create > Scheduled query rule*, define frequência "
     "e período e mapeia as entidades `conta`, `host` e `ip`."),
]
