TITULO = "Projeto final: investigando o incidente de 15 de janeiro"
MISSAO = (
    "Hora de juntar tudo. No dia 15/01/2024 a empresa teve um dia ruim: e-mails de phishing, um anexo com extensão "
    "dupla, um PowerShell escondido aberto pelo Word, um executável falando com um servidor externo, persistência no "
    "registro, roubo de credenciais e logins de fora do país. Você é o analista: parta dos alertas, reconstrua a "
    "**linha do tempo** com `union`, meça o **escopo** e escreva o relatório. Cada pergunta usa operadores dos "
    "capítulos anteriores."
)
ENTREGA = "uma investigação completa em KQL, com linha do tempo unificada e um relatório em Markdown gerado do resultado."
LEITURA = [("Must Learn KQL (série completa e livro)", "https://github.com/rod-trent/MustLearnKQL"),
           ("Kusto Detective Agency (desafios de investigação)", "https://detective.kusto.io"),
           ("Caça a ameaças no Sentinel", "https://learn.microsoft.com/azure/sentinel/hunting"),
           ("Certificação SC-200 (usa KQL)", "https://learn.microsoft.com/credentials/certifications/security-operations-analyst/")]

PASSOS = [
    ("texto",
     "## Como investigar\n"
     "1. **Ponto de partida**: os alertas.\n"
     "2. **Porta de entrada**: como o atacante chegou (e-mail, login, vulnerabilidade).\n"
     "3. **Execução e persistência**: o que rodou e como ficou.\n"
     "4. **Comunicação**: para onde a máquina falou.\n"
     "5. **Escopo**: que outras máquinas e contas foram tocadas.\n"
     "6. **Linha do tempo e relatório**."),

    ("kql",
     "**Os alertas.** Em `SecurityAlert`, mostre `TimeGenerated, AlertName, AlertSeverity, CompromisedEntity, "
     "ProviderName` em ordem de tempo.",
     r'''SecurityAlert
| project TimeGenerated, AlertName, AlertSeverity, CompromisedEntity, ProviderName
| order by TimeGenerated asc''', {"ordem": True}),

    ("kql",
     "**Phishing que chegou.** Em `EmailEvents`, e-mails cujo `ThreatTypes` tem `\"Phish\"` e foram entregues "
     "(`DeliveryAction == \"Delivered\"`): `TimeGenerated, SenderFromAddress, RecipientEmailAddress, Subject`.",
     r'''EmailEvents
| where ThreatTypes has "Phish" and DeliveryAction == "Delivered"
| project TimeGenerated, SenderFromAddress, RecipientEmailAddress, Subject'''),

    ("kql",
     "**Anexos perigosos.** Em `EmailAttachmentInfo`, os anexos executáveis (`FileType == \"Executable\"`) com "
     "`FileName, SenderFromAddress, RecipientEmailAddress, MalwareFilterVerdict`.",
     r'''EmailAttachmentInfo
| where FileType == "Executable"
| project FileName, SenderFromAddress, RecipientEmailAddress, MalwareFilterVerdict'''),

    ("kql",
     "**O que rodou na WKS-WIN10-08.** Em `DeviceProcessEvents`, os processos da `DeviceName == "
     "\"WKS-WIN10-08\"` com `TimeGenerated, InitiatingProcessFileName, FileName, ProcessCommandLine`, em ordem de "
     "tempo. Repare em quem abriu o PowerShell.",
     r'''DeviceProcessEvents
| where DeviceName == "WKS-WIN10-08"
| project TimeGenerated, InitiatingProcessFileName, FileName, ProcessCommandLine
| order by TimeGenerated asc''', {"ordem": True}),

    ("kql",
     "**Comando e controle.** Em `DeviceNetworkEvents`, as conexões feitas pelo `malicious.exe`, resumidas por "
     "`RemoteIP, RemotePort` com `Conexoes = count()`, `Primeira = min(TimeGenerated)` e `Ultima = "
     "max(TimeGenerated)`.",
     r'''DeviceNetworkEvents
| where InitiatingProcessFileName == "malicious.exe"
| summarize Conexoes = count(), Primeira = min(TimeGenerated), Ultima = max(TimeGenerated) by RemoteIP, RemotePort'''),

    ("kql",
     "**Persistência.** Em `DeviceRegistryEvents`, as chaves de inicialização automática (`RegistryKey contains "
     "\"CurrentVersion\\\\Run\"`) alteradas na `WKS-WIN10-08`: `TimeGenerated, RegistryKey, RegistryValueName, "
     "RegistryValueData`.",
     r'''DeviceRegistryEvents
| where DeviceName == "WKS-WIN10-08" and RegistryKey contains @"CurrentVersion\\Run"
| project TimeGenerated, RegistryKey, RegistryValueName, RegistryValueData'''),

    ("kql",
     "**Escopo de rede.** Que dispositivos falaram com o IP de comando e controle `203.0.113.25`? (`distinct "
     "DeviceName`).",
     r'''DeviceNetworkEvents
| where RemoteIP == "203.0.113.25"
| distinct DeviceName'''),

    ("kql",
     "**Roubo de credencial.** Procure em `DeviceProcessEvents` a assinatura do Mimikatz (`ProcessCommandLine has "
     "\"sekurlsa\"`) e mostre `TimeGenerated, DeviceName, AccountName, InitiatingProcessFileName`.",
     r'''DeviceProcessEvents
| where ProcessCommandLine has "sekurlsa"
| project TimeGenerated, DeviceName, AccountName, InitiatingProcessFileName'''),

    ("kql",
     "**Linha do tempo unificada.** Empilhe (`union`) cinco fontes do dia 15, cada uma projetada para as mesmas "
     "colunas `TimeGenerated, Fonte, Entidade, Evento`:\n"
     "- `SecurityAlert`: `Fonte = \"Alerta\"`, `Entidade = CompromisedEntity`, `Evento = AlertName`;\n"
     "- `EmailEvents` com Phish entregue: `\"E-mail\"`, `RecipientEmailAddress`, `Subject`;\n"
     "- `DeviceProcessEvents`: `\"Processo\"`, `DeviceName`, `strcat(InitiatingProcessFileName, \" -> \", "
     "FileName)`;\n"
     "- `DeviceRegistryEvents` da WKS-WIN10-08: `\"Registro\"`, `DeviceName`, `RegistryValueName`;\n"
     "- `SigninLogs` com falha: `\"Login\"`, `UserPrincipalName`, `strcat(\"falha de \", Location)`.\n"
     "Filtre o dia 15 (`between (datetime(2024-01-15) .. datetime(2024-01-15 23:59:59))`) e ordene por "
     "`TimeGenerated asc, Fonte asc, Entidade asc, Evento asc`.",
     r'''union
    (SecurityAlert | project TimeGenerated, Fonte = "Alerta", Entidade = CompromisedEntity, Evento = AlertName),
    (EmailEvents | where ThreatTypes has "Phish" and DeliveryAction == "Delivered"
        | project TimeGenerated, Fonte = "E-mail", Entidade = RecipientEmailAddress, Evento = Subject),
    (DeviceProcessEvents | project TimeGenerated, Fonte = "Processo", Entidade = DeviceName,
        Evento = strcat(InitiatingProcessFileName, " -> ", FileName)),
    (DeviceRegistryEvents | where DeviceName == "WKS-WIN10-08"
        | project TimeGenerated, Fonte = "Registro", Entidade = DeviceName, Evento = RegistryValueName),
    (SigninLogs | where ResultType != "0"
        | project TimeGenerated, Fonte = "Login", Entidade = UserPrincipalName, Evento = strcat("falha de ", Location))
| where TimeGenerated between (datetime(2024-01-15) .. datetime(2024-01-15 23:59:59))
| order by TimeGenerated asc, Fonte asc, Entidade asc, Evento asc''', {"ordem": True}),

    ("tarefa",
     "**O relatório.** Rode a linha do tempo com `kql()` e grave `relatorio_incidente.md` com um título, um resumo "
     "de 3 linhas escrito por você e a tabela (`DataFrame.to_markdown` precisa do pacote `tabulate`; sem ele, monte "
     "as linhas com um laço).",
     r'''linha = kql("""union
    (SecurityAlert | project TimeGenerated, Fonte = "Alerta", Entidade = CompromisedEntity, Evento = AlertName),
    (EmailEvents | where ThreatTypes has "Phish" and DeliveryAction == "Delivered"
        | project TimeGenerated, Fonte = "E-mail", Entidade = RecipientEmailAddress, Evento = Subject),
    (DeviceProcessEvents | project TimeGenerated, Fonte = "Processo", Entidade = DeviceName,
        Evento = strcat(InitiatingProcessFileName, " -> ", FileName)),
    (DeviceRegistryEvents | where DeviceName == "WKS-WIN10-08"
        | project TimeGenerated, Fonte = "Registro", Entidade = DeviceName, Evento = RegistryValueName),
    (SigninLogs | where ResultType != "0"
        | project TimeGenerated, Fonte = "Login", Entidade = UserPrincipalName, Evento = strcat("falha de ", Location))
| where TimeGenerated between (datetime(2024-01-15) .. datetime(2024-01-15 23:59:59))
| order by TimeGenerated asc, Fonte asc, Entidade asc, Evento asc""")
resumo = ("Phishing entregue com anexos de extensão dupla; na WKS-WIN10-08 o Word abriu um PowerShell oculto que "
          "baixou malicious.exe, que se comunicou com 203.0.113.25:8080 e criou persistência no registro.\n"
          "Houve uso de Mimikatz na WKS-WIN10-12 e falhas de login vindas de fora do país.\n"
          "Ações: isolar WKS-WIN10-08 e WKS-WIN10-12, bloquear 203.0.113.25 e os domínios .tk, trocar senhas afetadas.")
linhas = ["| Hora | Fonte | Entidade | Evento |", "|---|---|---|---|"]
linhas += [f"| {r.TimeGenerated:%H:%M} | {r.Fonte} | {r.Entidade} | {r.Evento} |" for r in linha.itertuples()]
texto = "# Incidente de 15/01/2024\n\n## Resumo\n" + resumo + "\n\n## Linha do tempo\n" + "\n".join(linhas) + "\n"
open("relatorio_incidente.md", "w", encoding="utf-8").write(texto)
print(texto[:1500])'''),

    ("texto",
     "## Fechamento do curso\n"
     "- Você passou por todas as partes do Must Learn KQL: ferramentas, search, where, take, count, summarize, "
     "render/bin, extend, project, distinct, sort/top, let, union, join, regra de detecção e as técnicas avançadas.\n"
     "- **Próximos passos:** resolver os casos do Kusto Detective Agency (detective.kusto.io), conectar um KQL "
     "Database no Real-Time Intelligence do Fabric e repetir as consultas lá, e estudar para a SC-200 se o caminho "
     "for segurança."),
]
