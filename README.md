# Must Learn KQL na prática

Kusto Query Language do zero à primeira regra de detecção, com conferidor automático.

Este curso transforma as 21 partes da série [Must Learn KQL](https://github.com/rod-trent/MustLearnKQL), de Rod Trent, em 10 capítulos práticos em notebook. Você escreve cada consulta no seu cluster gratuito Kusto.Free, e um conferidor compara o resultado com o gabarito na hora. O KQL é a linguagem do Azure Data Explorer, do Log Analytics, do Microsoft Sentinel, do Defender XDR e do Real-Time Intelligence do Fabric.

## Capítulos

| Cap. | Conteúdo | Partes da série |
|---|---|---|
| 1 | Ferramentas, fluxo com pipe, esquema, primeiro contato | 1–3, 6, 7 |
| 2 | `search` e `where`: texto, listas, tempo, `has` contra `contains` | 4, 5, 8 |
| 3 | `take`, `count`, `summarize`, `dcount`, `countif`, `arg_max`, percentis | 9–11 |
| 4 | Tempo, `bin` e gráficos (o `render` do portal, aqui com pandas) | 12 |
| 5 | `extend`, `project`, `distinct`, `case`, JSON (`dynamic`), regex | 13–15 |
| 6 | `order`, `top`, `let` (valores, tabelas, funções) e watchlists com `datatable` | 16, 17 |
| 7 | `union` e `join` (inner, leftouter, leftanti) | 18, 19 |
| 8 | Primeira regra de detecção: força bruta, pulverização de senha, viagem impossível, funções armazenadas e agendador simulado | 20 |
| 9 | `parse`, `extract`, `mv-expand`, `make-series`, anomalias, `materialize`, desempenho | 21 e Advanced_KQL |
| 10 | Projeto final: investigação do incidente de 15/01 com linha do tempo e relatório | todas |

## Como usar

1. Crie o seu cluster gratuito em https://aka.ms/kustofree com a sua conta Microsoft, crie o banco `MustLearnKQL` e copie o *Cluster URI*.
2. Copie `comum/config.exemplo.json` para `comum/config.json` e preencha:
   - `cluster` e `banco`;
   - `autoridade`, o **ID do locatário** do seu diretório. Ele fica no portal do Azure, em Microsoft Entra ID e depois Visão geral;
   - `cliente_app`, que deve ficar como `azure-cli`.

   Esse caminho é o que funciona com conta pessoal (Gmail, Outlook). O login genérico `common` recusa conta pessoal. Os padrões de segurança do Azure bloqueiam o login por código (erro 530035), por isso o login é sempre pelo navegador.
3. Ambiente:
   ```powershell
   py -3.12 -m venv .venv
   .venv\Scripts\python.exe -m pip install -r requirements-estudos.txt
   ```
4. Rode `.venv\Scripts\python.exe -c "import sys; sys.path.insert(0, 'comum'); import kql; kql.identidade()"`: ele faz o login e mostra a identidade usada (`aaduser=<oid>;<tenant>`). Dê acesso a ela uma vez, rodando no portal do cluster, em **Consulta**:
   ```kusto
   .add database MustLearnKQL admins ('aaduser=<oid>;<tenant>') 'Curso Must Learn KQL'
   ```
5. Abra `praticar/cap01_...ipynb` no VS Code, escolha o kernel `.venv` e rode a Preparação e a célula *Montar o laboratório*. Ela cria as 28 tabelas e carrega cerca de 22 mil linhas, só na primeira vez. O login abre o navegador uma vez, e o token fica guardado criptografado pelo Windows.
6. Em cada exercício, escreva a consulta embaixo da linha `%%kql n.k` e rode. O gabarito está em `resolvidos/`. Para conferir tudo: `.venv\Scripts\python.exe ferramentas\testar_cadernos.py`.

Guia em PDF: [Guia_de_Estudos.pdf](Guia_de_Estudos.pdf).

## Estrutura

- `comum/kql.py`: conexão (MSAL com cache criptografado), a mágica `%%kql` e o conferidor.
- `comum/laboratorio.py`: cria as tabelas, carrega os dados originais e gera o volume extra de janeiro de 2024.
- `comum/kql_dados/`: esquemas e dados do MustLearnKQL (licença MIT, Rod Trent).
- `ferramentas/missoes/capNN.py`: fonte dos cadernos. `gerar_cadernos.py` gera `praticar/`, `resolvidos/` e `comum/esperado.json`.

## Direitos

Os esquemas e os dados originais em `comum/kql_dados/` vêm do repositório MustLearnKQL, de Rod Trent, sob licença MIT (ver `comum/kql_dados/LICENSE_MustLearnKQL.txt`). Os textos da série e o livro ficam só como links. Explicações, exercícios, dados extras, conferidor e código deste curso são autorais, sob licença MIT.
