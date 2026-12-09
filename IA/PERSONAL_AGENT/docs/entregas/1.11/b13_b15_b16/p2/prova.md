# P2 do plano `1.11-b13-b15-b16`: provas do B16 (b) e do B13 (a), sem código

Feito pela sessão principal (claude-opus-5-5) em 2026-12-09. A base é `34dac19` para o B13 (a cópia é `git archive 1534405`, com o mesmo `app.py`) e `666d6d2` para a sonda do B16. Não houve banco, MODELO, VPN nem `ORACLE_SANDBOX`, e nada foi baixado nem instalado.

## Resultado

| Item | Resultado | Arquivo |
|---|---|---|
| B13, chaves de configuração (C017, A6 a) | [C] `server.enableCORS`, `server.corsAllowedOrigins` e `server.allowedHosts` existem no 1.67; nenhuma é "n/a" | (grep em `streamlit/config.py`) |
| B13, controle do harness (C017, A6 b) | [C] `http://example.invalid` é RECUSADA (403) nas 3 configurações: o harness distingue | `origin_matriz.txt` |
| B13, recusa da Origin hostil da loopback | **[C] refutado:** nenhuma configuração recusa a hostil mantendo o operador | `origin_matriz.txt`, `origin_resultado.json` |
| B13 (b), conexão hostil aceita | [C] o `new_session` traz o `main_script_path` e o `app.py` roda (imports das linhas 9 a 32): os residuais 3 e 4 do B7 foram comprovados ao vivo | idem |
| B16, guarda atual (controle negativo) | [C] no `verificador` e no `seguranca`, pytest e `verificacao_padrao.py` passam; o `grep` de `load_dotenv(` no Bash é barrado (R2); a ferramenta Grep com o mesmo padrão passa | `decidir_hoje.md` |
| B16 (b), papel no stdin do hook | **[H] não provado:** o agente temporário não foi carregado nesta sessão | abaixo |
| AJ1 do C018, flags de pytest | levantamento feito; as flags fora da allowlist estão listadas | `aj1_flags_pytest.txt` |

## B13: matriz Origin × configuração

**Sonda:** `sonda_origin.py`, que roda numa cópia `git archive 1534405` no scratchpad.
- O servidor fica em `127.0.0.1:8599`, com o interpretador pelo caminho completo (INC1 do B7).
- O `.env` é fictício, sem credencial e sem `ORACLE_SANDBOX`.
- Não há lançador nem token. A checagem do B7 para toda sessão, e a sonda mede só o handshake.
- **Instrumentação declarada, só na cópia:** a 1ª linha do `app.py` marca cada execução do script.

**Configurações:**
- **c1, produção:** o `config.toml` versionado, com `allowedHosts` por nome, `enableCORS` e `corsAllowedOrigins` da 8501.
- **c2:** `enableCORS = true`, com `corsAllowedOrigins` só da 8599 e sem `allowedHosts`.
- **c3:** a c2 mais `allowedHosts = ["127.0.0.1:8599", "localhost:8599"]`.

| Origin | Papel | c1 | c2 | c3 |
|---|---|---|---|---|
| `http://localhost:9999` | hostil | aceita; app rodou | aceita; app rodou | recusada 403 |
| `http://127.0.0.1:9999` | hostil | aceita; app rodou | aceita; app rodou | recusada 403 |
| `http://0.0.0.0:9999` | hostil | aceita; app rodou | aceita; app rodou | recusada 403 |
| `http://127.0.0.1:8599` | operador | aceita | aceita | **recusada 403** |
| `http://localhost:8599` | operador | aceita | aceita | **recusada 403** |
| `http://example.invalid` | controle | recusada 403 | recusada 403 | recusada 403 |

**Por que a c3 recusa até o operador [F]:**
- o `is_host_allowed` (`streamlit/web/server/starlette/starlette_websocket.py:107-145`) compara só o nome do Host e ignora a porta, então `"127.0.0.1:8599"` nunca casa;
- além disso, o `allowedHosts` olha o Host, não a Origin;
- a página hostil da loopback conecta com o mesmo Host do operador.

**Por que c1 e c2 aceitam a hostil [F]:**
- o `is_url_from_allowed_origins` (`server_util.py:58-101`) compara só o nome do host da Origin;
- `localhost`, `0.0.0.0` e `127.0.0.1` são aceitos em qualquer porta.

**Consequência (C018, DEC3 "OPC_A (Recomendado)"):** o P4 não entra e fica sem commit.
- Os residuais 2 a 4 do B7 seguem aceitos.
- A checagem E2' do B7 continua sendo a única camada contra a página hostil da loopback (C018, OBS1).
- Backlog novo B17: "aguardar versão do Streamlit que compare a porta da Origin".
- A consulta externa do R4 não apareceu nas saídas.

## B16 (b): sonda temporária do stdin do hook

- **Antes:** depois do commit do P1 (`666d6d2`), o hash e a listagem de `.claude/agents/` foram tirados (`hash_fiacao_antes_sonda.txt`, `listagem_agents_antes_sonda.txt`).
- **Agente gravado:** a sessão principal gravou `.claude/agents/sonda_b16.md` com `model: haiku`, `tools: Bash` e `maxTurns: 3`.
  - O hook encadeia primeiro o guarda real (`--perfil verificador`, `onFailure: block`, `|| exit 2`; C017, A3). Só se o guarda liberar, ele grava o stdin bruto no scratchpad.
- **1ª delegação ("Papel: disparo"):** a ferramenta respondeu "Agent type 'sonda_b16' not found". As definições de agente desta sessão são as da abertura dela, e o agente gravado depois não foi carregado.
- **Depois:** o agente foi apagado na hora.
  - O hash e a listagem ficaram iguais aos de antes (`hash_fiacao_depois_sonda.txt`, `listagem_agents_depois_sonda.txt`).
  - Nenhum stdin foi gravado.
  - Nada entrou em commit.
- **Resultado:** [H]. Pelo plano (§3, P2), a prova vai para uma sessão nova, com PARE e volta ao responsável. Sem [C], o R6c não entra no P3 (C017, A4).
- **Lição candidata:** um agente gravado em `.claude/agents/` no meio da sessão não fica disponível na própria sessão.

## AJ1 do C018: flags de pytest

O levantamento está em `aj1_flags_pytest.txt`.
- **A allowlist do plano** (`-q`, `-rs`, `-x`, `-vv`, `-k`, `--tb=`, `-p no:cacheprovider`) cobre o comando do `mecanico.md:57` e o uso registrado de `-q`, `-rs`, `-p no:cacheprovider` e `-k`.
- **Fora dela:**
  - `-v` (1 vez);
  - `-rf` (1 vez);
  - `-m sandbox_only` (9 vezes, só em sessão sandbox, nunca do `mecanico`);
  - `--version` (2 vezes).
- **Sem registro:** `--durations=` e `-x`.
- Não houve ampliação por conta própria (C018, AJ1).
