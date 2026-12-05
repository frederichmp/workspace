# Conferência C7 restrita: correções do passo 2 (M1, M2, m1 a m6) e ajuste E1a (`1.11-residuais-9b`)

- **Quem confere:** subagente `seguranca`, modelo `claude-opus-5-5`. Só leitura. Não conectei ao Oracle e não rodei o pytest.
- **Base:** `main`, HEAD `e9afcb9`. O diff no working tree está em `roteiro_janela.md`, `test_roteiros_janela.py`, `test_web_loopback.py` e no plano (E1a, linhas 169-176).
- **Veredito:** **CONFORME, com 1 menor novo (n1) e 1 lacuna de prova no 5.1 (n2).** Nenhum dos dois bloqueia. Cada achado da `conferencia_p2.md` está fechado, e os testes o travam.
- **Incidente de ferramenta:** o guarda (R4) barrou a minha sonda do comando "Achar a `ref`" no pwsh 7 e no 5.1, por causa do `python -I -c` com gravação no scratchpad. Não contornei. A sonda está descrita no §4 para a sessão principal rodar (L33).

## 1. Achados contra o texto novo (linhas conferidas agora)

| Achado | Onde está no texto novo | Trava | Situação |
|---|---|---|---|
| M1 | 9b (4) e (2b): grava em `j9b_conferencia_janela.txt` (`roteiro_janela.md:129,170`). Classificação: "grava em `jrb_conferencia_janela.txt`, sem sobrescrever o `j7_` … nem os `j9b_`" (`:171`). A linha 163 cita `jrb_` (`:173`). Rollback passo 2: "nunca sobrescreve um `j*_conferencia_janela.txt` já gravado … o arquivo é `jrb_`" (`:183`) | `test_c7p2_m1_*` (`tests/test_roteiros_janela.py:1615-1630`); mutantes `M_C7_M1_ROLLBACK/163/PASSO2_EM_J9B`, DETECTADA (`mut_p2c_roteiro.md:47-49`); falha em `HEAD~` (`controle_negativo.txt:286`) | **Fechado** |
| M1-b | A linha 163 diz o arquivo dos passos 8, 9 e 9b (`:173`). A linha 162 continua reaproveitando o `j7_` (`:162`), coerente com o passo 2 | o mesmo teste, item "linha 163" | **Fechado**. A citação literal do `SPOOL` ficou de fora: ver n1 |
| M2 | O `$ts` sai do texto bruto por `[regex]::Match`. A `hora_local` é calculada por `[DateTimeOffset]::Parse(…InvariantCulture).ToLocalTime()` (`:105`). O texto explica o G9 (`:108`) | O teste comportamental exige `2026-12-04T11:00:00+00:00` literal e a hora local (`:1538-1540`). O mutante `[string]$r.timestamp` cai no **pwsh 7** e mostra `12/04/2026 08:00:00` (`mut_p2c_roteiro_M_C7_M2_HORA_CONVERTIDA.txt:57-60`, motor `pwsh.EXE`) | **Fechado no pwsh 7.** O 5.1 está no n2 |
| m1 | "só aparece depois da resposta do LLM" (`:129`, 9b (1)). Gatilho: "spinner por mais de 3 min depois do ✅" (`:170`) | `M_G_QUEDA_DEPOIS_DO_APROVAR`, DETECTADA | Fechado |
| m2 | "(2), (3) e (4) da coluna "Conferir" da linha 9b dos passos" (`:170`) | `M_C7_m2_REFERENCIA_AMBIGUA`, DETECTADA (`:55`) | Fechado |
| m3 | "o responsável confere se a Web grava o log em outra pasta …" (`:108`). Falha fechada: sem INTENCAO, vale só a `conferencia_janela.sql` | `M_C7_M3_SEM_LOG_DA_WEB`, DETECTADA | Fechado |
| m4 | `KILL_DESABILITADO` em Infra (`:171`). O motivo existe em `app.py:581` | `M_C7_m4_*`, DETECTADA | Fechado |
| m5 | "o operador anota o detalhe "Notificação SMTP" do banner" (`:129`). O texto existe em `app.py:599,606,612` | `M_C7_m5_*`, DETECTADA | Fechado |
| m6 | "(o texto final da `conferencia_janela.sql` fala do passo 7; no 9b vale a linha com a `ref` do 9b)" (`:129`) | `M_C7_m6_*`, DETECTADA | Fechado |
| E1a | Plano `:169-176`, igual ao texto do roteiro (`:171,173,183`) | o mesmo teste do M1 | Texto conforme. **Aceite: PENDENTE APROVAÇÃO do responsável** (muda o E1 aprovado) |

Placar fornecido:
- `mut_p2c_roteiro.md`: m0 com 137 passed; **46/46 DETECTADA**, sem inválidas.
- `mut_p2_web.md`: m0 com 8 passed; **1/1 DETECTADA**.
- `controle_negativo.txt`: 13 failed e 2 passed em `HEAD~`; o teste novo `test_c7p2_m1_*` está entre os que falham.
- O baseline 2069 + 1 passed / 32 skipped não foi visto por mim (não me foi fornecida a saída).

## 2. O comando "Achar a `ref`" (`roteiro_janela.md:104-106`)

**Verificado** (saída fornecida e código):
- O registro grava `timestamp` como a 1ª chave, com `datetime.now(timezone.utc).isoformat()` (`src/tools/oracle_dba.py:1621`), no formato `…T11:00:00.123456+00:00`.
- O regex pega a 1ª ocorrência, que é a do topo, e não um campo aninhado.
- No pwsh 7, o m0 passa e o mutante de controle cai (§1).

**Inferência (análise estática, sem execução no 5.1):** no Windows PowerShell 5.1, cada parte tem equivalente:
- `[regex]::Match`, `[DateTimeOffset]::Parse(string, IFormatProvider)` e `ToString('… zzz')` existem no .NET Framework 4.x;
- `[pscustomobject]@{}` mantém a ordem desde o PS 3;
- `$(if …)` como argumento do `Join-Path` funciona;
- `Get-Content -Encoding UTF8` lê UTF-8 sem BOM.

A linha truncada ou vazia é descartada nas duas versões. Se o `ConvertFrom-Json` não lançar exceção terminante, o `$r` fica nulo e a linha cai fora do `if`; aparece um erro vermelho, mas a linha não é escolhida.

**Residual observado (não é defeito):** se o `Parse` falhar numa INTENCAO com o timestamp malformado, o operador roda sem `Stop`, e o `-Last 1` mostra a INTENCAO anterior. Isso falha fechado, pela conferência humana do trio contra o `defs.sql` e da `hora_local` contra o clique (`:108`), e o Python sempre grava o campo.

## 3. Achados novos

### n1 (menor): o comando literal do `SPOOL` no bloco de critérios continua só com `j7_`

- **Fato:**
  - `roteiro_janela.md:146-151` ("Saída da conferência salva antes de qualquer rollback") manda `SPOOL j7_conferencia_janela.txt`;
  - a frase "O rollback só começa com esse arquivo gravado" não tem exceção;
  - o Rollback passo 2 (`:183`) remete a essa seção ("(seção "Critérios de rollback")") e só depois traz a exceção `jrb_`.
- **Efeito:** depois do 9b, um operador que copia o comando do bloco `:147` sobrescreve o `j7_` da 7c. A perda é menor que a do M1:
  - a auditoria é imutável, e a tentativa do passo 7 continua listada desde o t0;
  - perde-se a fotografia da 7c ("a última tentativa é a do passo 7").
- **Mudança mínima:** na `:147`, `SPOOL j7_conferencia_janela.txt` (depois da 7c, `SPOOL jrb_conferencia_janela.txt`; passo 2 da seção Rollback).
- **Teste:** no `test_c7p2_m1_*`, acrescentar o bloco de `"**Saída da conferência salva antes de qualquer rollback.**"` até `"O rollback só começa"` e exigir `jrb_conferencia_janela.txt` nele.
- **Controle negativo:** falha no texto atual (o bloco só tem `j7_`). O mutante de controle é retirar o parêntese novo.

### n2 (lacuna de prova): o 5.1 não é exercitado

- **Fato:** `shutil.which("pwsh") or shutil.which("powershell")` (`tests/test_roteiros_janela.py:1514`) escolhe o pwsh 7 quando ele existe. Nesta máquina, nunca roda o 5.1.
- **Efeito:** o roteiro serve aos dois motores, mas só o 7 é provado.
- **Sugestão:** parametrizar o motor em `["pwsh", "powershell"]`, com `skip` por motor ausente.
  - A asserção do M2 vale nos dois.
  - O mutante `[string]$r.timestamp` só cai no 7, o que é esperado, porque o 5.1 não converte datas.
  - Registrar o motor no id do teste.

## 4. Sonda para a sessão principal (barrada pelo guarda; L33)

1. No scratchpad, gerar um `kill_approval.log` com 3 linhas JSON, com timestamps `isoformat()` com microssegundos:
   - INTENCAO antiga;
   - INTENCAO do 9b com `+00:00`;
   - RESULTADO.

   Acrescentar uma linha vazia e uma truncada, com fim de linha CRLF.
2. Extrair o bloco `powershell` da `:104-106` para `semstop.ps1` (sem `$ErrorActionPreference`, como o operador roda) e para `stop.ps1` (com `Stop`, como o teste), ambos em UTF-8 com BOM.
3. Rodar `pwsh -NoProfile -File` e `powershell -NoProfile -File` com `AGENTDBA_LOG_DIR` apontando para o scratchpad, sem `ORACLE_SANDBOX`.
4. **Esperado nos 4 casos:**
   - a `ref` `a…a` e o trio do 9b;
   - `hora_utc_gravada` literal com microssegundos;
   - `hora_local` com o fuso local;
   - nenhum aprovador;
   - no `semstop`, no máximo um erro vermelho da linha truncada, sem trocar a linha escolhida.

## 5. Decisões do responsável

- **PENDENTE APROVAÇÃO:** o aceite do E1a (plano `:176`), porque muda o texto do E1 aprovado.
- **PENDENTE APROVAÇÃO**, sem mudança: a trava de conta no código (R5-02 técnico).
- n1 e n2 são da sessão principal (Opus) e não bloqueiam o delta ao Gemini. O n1 entra no mesmo commit das linhas 161, 163 e 173.
