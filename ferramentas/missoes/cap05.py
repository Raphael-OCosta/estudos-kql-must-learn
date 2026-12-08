TITULO = "Extend, project e distinct: moldando o resultado"
MISSAO = (
    "Dados brutos raramente têm a coluna que você precisa. `extend` cria colunas calculadas (conversões, "
    "classificações com `iff` e `case`, pedaços de texto, campos de JSON), `project` escolhe, renomeia e ordena "
    "colunas, e `distinct` mostra os valores únicos. Aqui entram também os tipos: `tostring`, `toint`, `toreal`, "
    "e o tipo `dynamic` (JSON), muito comum em logs de nuvem."
)
ENTREGA = "criar colunas calculadas, ler campos de JSON, classificar com case e entregar só as colunas certas."
LEITURA = [("Must Learn KQL, partes 13 a 15", "https://github.com/rod-trent/MustLearnKQL"),
           ("Operador extend", "https://learn.microsoft.com/kusto/query/extend-operator"),
           ("Operador project e variações", "https://learn.microsoft.com/kusto/query/project-operator"),
           ("Tipo dynamic", "https://learn.microsoft.com/kusto/query/scalar-data-types/dynamic")]

PASSOS = [
    ("texto",
     "## Ideia em 30 segundos\n"
     "- `extend Nova = expressão` acrescenta uma coluna e mantém todas as outras.\n"
     "- `project A, B, C = expr` fica **só** com essas colunas (e pode calcular). `project-away X` tira; "
     "`project-rename Novo = Antigo` renomeia; `project-reorder` muda a ordem.\n"
     "- `iff(condição, se_sim, se_não)` e `case(cond1, v1, cond2, v2, ..., padrão)`.\n"
     "- Coluna `dynamic` (JSON): acesse com ponto, `LocationDetails.city`, e converta com `tostring()` / "
     "`toreal()` antes de comparar ou agrupar.\n"
     "- `distinct A, B`: as combinações únicas, sem contar."),

    ("kql",
     "**Unidade amigável.** No contador `\"Free Megabytes\"` de `Perf`, crie `LivreGB = round(CounterValue / "
     "1024, 1)` e mostre o menor valor por `Computer` (coluna `MinimoGB`).",
     r'''Perf
| where CounterName == "Free Megabytes"
| extend LivreGB = round(CounterValue / 1024, 1)
| summarize MinimoGB = min(LivreGB) by Computer'''),

    ("kql",
     "**Valores únicos.** Quais computadores aparecem em `SecurityEvent`? Use `distinct`.",
     r'''SecurityEvent
| distinct Computer'''),

    ("kql",
     "**Classificando eventos.** Em `SecurityEvent`, crie `Resultado` com `case`: 4624 vira `\"sucesso\"`, 4625 "
     "vira `\"falha\"`, o resto `\"outro\"`. Conte por `Resultado` (coluna `Eventos`).",
     r'''SecurityEvent
| extend Resultado = case(EventID == 4624, "sucesso", EventID == 4625, "falha", "outro")
| summarize Eventos = count() by Resultado'''),

    ("kql",
     "**Campo de JSON.** Em `SigninLogs`, extraia `Cidade = tostring(LocationDetails.city)`, descarte as vazias "
     "(`isnotempty`) e conte logins por `Cidade` (coluna `Logins`).",
     r'''SigninLogs
| extend Cidade = tostring(LocationDetails.city)
| where isnotempty(Cidade)
| summarize Logins = count() by Cidade'''),

    ("kql",
     "**Renomear e entregar.** Liste os pares distintos usuário e IP dos logins de fora do Brasil, com as colunas "
     "renomeadas para `Usuario` e `IP` (`project-rename` ou `project Usuario = ...`).",
     r'''SigninLogs
| where Location != "BR"
| project Usuario = UserPrincipalName, IP = IPAddress
| distinct Usuario, IP'''),

    ("kql",
     "**Extensão do arquivo.** Em `DeviceFileEvents`, crie `Extensao = tostring(split(FileName, \".\")[-1])` (o "
     "último pedaço depois do ponto; `[-1]` conta do fim) e mostre `FileName, Extensao, DeviceName`.",
     r'''DeviceFileEvents
| extend Extensao = tostring(split(FileName, ".")[-1])
| project FileName, Extensao, DeviceName'''),

    ("kql",
     "**Extensão dupla, golpe clássico.** Em `EmailAttachmentInfo`, ache anexos como `fatura.pdf.exe`: "
     "`FileName matches regex @\"\\.\\w+\\.(exe|scr|js)$\"`. Mostre `FileName, SenderFromAddress, "
     "RecipientEmailAddress`. (O `@` antes das aspas deixa as barras como estão.)",
     r'''EmailAttachmentInfo
| where FileName matches regex @"\.\w+\.(exe|scr|js)$"
| project FileName, SenderFromAddress, RecipientEmailAddress'''),

    ("kql",
     "**Tamanho de texto.** Em `DeviceProcessEvents`, crie `Tamanho = strlen(ProcessCommandLine)` e mostre "
     "`DeviceName, FileName, Tamanho` das linhas de comando com mais de 60 caracteres (linhas longas costumam "
     "esconder scripts).",
     r'''DeviceProcessEvents
| extend Tamanho = strlen(ProcessCommandLine)
| where Tamanho > 60
| project DeviceName, FileName, Tamanho'''),

    ("texto",
     "## Para levar\n"
     "- `extend` para calcular, `project` para entregar. Projete cedo em tabelas largas: menos colunas, consulta "
     "mais leve.\n"
     "- JSON (`dynamic`): ponto para navegar, `tostring`/`toreal` para usar.\n"
     "- `case` deixa a regra de classificação legível; mantenha um valor padrão no fim."),
]
