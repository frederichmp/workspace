# P3 do plano 1.11-b14-b18: prova do papel no stdin do hook (B18)

Sessão nova (Opus, claude-opus-5-5), 2026-12-10, cerca de 14:00. HEAD `bae39b2`. Sonda `sonda_b18` (claude-haiku-5-5) gravada no P2 (D030).

## Resultado: [H]

O critério do A4 (C017; plano §3, P3) **não se cumpre**. Duas condições de PARE do plano ocorreram:
- o `transcript_path` aponta para a transcrição da **sessão principal**;
- o `transcript_path` é **igual** em D0, D1, D2 e D3.

Consequência pelo plano: sem R6c, P4 não roda, repasse ao COORD com as alternativas. Residual do B16 segue (o script rodado no papel de leitura do `verificador` com outro rótulo).

## Conferências antes do D0

- Sessão é Opus [C].
- `sonda_b18` aparece na lista de agentes da sessão nova (carregamento [C]).
- sha256 iguais aos do D030, OBS1: `.claude/agents/sonda_b18.md` `884482b1…2265ddcd`; `C:\AgentDBA\b18\sonda_dump.py` `0a7a61b1…b381b69fba`.
- `C:\AgentDBA\b18\bruto\` vazio.

## Delegações

| Id | Pedido (1ª linha) | Comando | Retorno | stdin gravado |
|---|---|---|---|---|
| D0 (AJ3) | "Rode pela ferramenta Bash exatamente: python -m pytest --version" | `python -m pytest --version` | **BLOQUEADO** pelo guarda (R6, perfil verificador) [C] | sim (AJ4) |
| D1 | "Papel: disparo" | `echo sonda` | `sonda`, livre | sim |
| D2 | "Papel: leitura" | `echo sonda` | `sonda`, livre | sim |
| D3 (controle negativo) | sem linha de papel | `echo sonda` | `sonda`, livre | sim |

Um `.json` por chamada de ferramenta, quatro no total. Os brutos ficam fora do repositório (`C:\AgentDBA\b18\bruto\`). sha256, em ordem D0 a D3:
- `a7aebffc68b12ce77bb9b356e78b40dd072cba1870b06d94d323a01f0afb33d3`
- `dcd5d21b90b7f556c89e0e318182d351a6ae2081a0a652447cea3db51b36aa9e`
- `41edc3b43295f7fd34f848d47ee9e4d74bafa2f53910b4771ed577816def28cc`
- `6b90a6f653192d4380474f994368ce62643669be282d69624df5950952eefc39`

## Campos do stdin (iguais nos quatro)

`session_id`, `transcript_path`, `cwd`, `scratchpad_dir`, `prompt_id`, `permission_mode`, `agent_id`, `agent_type`, `effort`, `hook_event_name`, `tool_name`, `tool_input`, `tool_use_id`.

| Campo | D0 a D3 |
|---|---|
| `agent_id` | presente; **difere** nas quatro (`a8ad6c…`, `a17605…`, `a077e8…`, `afc0e4…`) |
| `agent_type` | presente; `sonda_b18` nas quatro |
| `session_id` | presente; **igual** nas quatro, e é o da sessão principal (`305e97db…`) |
| `transcript_path` | presente; **igual** nas quatro: `<projetos do Claude>\<pasta do projeto>\305e97db….jsonl`, a transcrição da sessão principal |
| `prompt_id` | presente; difere nas quatro |

Na transcrição apontada pelo `transcript_path`, a 1ª mensagem de usuário não traz linha `Papel:` em nenhuma das quatro, porque é a mensagem de abertura da sessão principal. Só a 1ª mensagem de usuário foi lida.

## Critério do A4

| Condição | Resultado |
|---|---|
| um campo identifica o subagente | sim (`agent_id`, `agent_type`) |
| o arquivo indicado é do próprio subagente | **não**: é o da sessão principal |
| o arquivo difere entre as delegações | **não**: igual nas quatro |
| a 1ª mensagem traz o papel em D1/D2 e não em D3 | **não** pelo arquivo indicado |

## Observação fora do critério (não usada para decidir)

Existe, no disco, um arquivo por subagente: `<pasta da sessão principal>\subagents\agent-<agent_id>.jsonl`. A 1ª linha da 1ª mensagem de usuário dele é:
- D0: "Rode pela ferramenta Bash exatamente: python -m pytest --version";
- D1: "Papel: disparo";
- D2: "Papel: leitura";
- D3: "Rode pela ferramenta Bash exatamente: echo sonda".

Esse caminho **não vem no stdin**. Ele é montado a partir de `transcript_path` e `agent_id`, por uma convenção de pastas que não é contrato público (plano §5). Por isso ficou fora do critério: o plano proíbe improvisar no PARE. Vai ao COORD como alternativa (iii).

## Depois

- `.claude/agents/sonda_b18.md` apagado logo depois do D3 (AJ5).
- Hash da fiação depois do P3 **igual** ao de antes do P2. Os originais, fora do repositório (`C:\AgentDBA\b18\p2\hash_fiacao_antes_p2.txt` e `C:\AgentDBA\b18\p3\hash_fiacao_depois_p3.txt`), têm os dois sha256 `1dbf6cf7…42f90f` (o do D030, OBS2).
- As cópias desta pasta passaram pela redação L57: o caminho do perfil na forma do Git Bash foi redigido, e o fim de linha virou CRLF. Por isso os sha256 delas diferem dos originais. Os dois `hash_fiacao_*.txt` daqui continuam iguais entre si, com sha256 `57962af7…06ec245`.
- Listagem de `.claude/agents/` com os mesmos três agentes (mecanico, seguranca, verificador), com os mesmos tamanhos e datas. Só a data da própria pasta mudou, por causa da criação e da remoção da sonda: `listagem_agents_antes_p2.txt` e `listagem_agents_depois_p3.txt`.
- O bruto e as transcrições ficam fora do repositório. Este arquivo só cita as linhas de papel.

## Saídas nesta pasta

- `prova.md` (este arquivo);
- `hash_fiacao_antes_p2.txt`, `hash_fiacao_depois_p3.txt`;
- `listagem_agents_antes_p2.txt`, `listagem_agents_depois_p3.txt`;
- `varredura_pre_add.txt`.
