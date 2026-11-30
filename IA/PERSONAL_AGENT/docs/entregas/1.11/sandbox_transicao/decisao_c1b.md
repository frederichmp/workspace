# C1b do plano `1.11-sandbox-transicao`: charset WE8MSWIN1252 (leitura P4) no fake, no K3, no T6 e no §8 do C1

- **Autor:** subagente `seguranca`, modelo `claude-opus-5-5`, em 2026-11-27. Só leitura. Não houve conexão nem pytest.
- **Base:** `main`, HEAD `14bf4b9`. Baseline: 1770 passed, 16 skipped.
- **Insumos:** `leitura_p4_charset.txt`, `decisao_c1.md` (§3, §8 e §9) e o plano (§1, §3 e §5).
- **Veredito:** **PENDENTE** em 2 pontos (§7). As decisões técnicas não pedem mudança em `oracle_dba.py`, `conftest.py`, `db/` nem `registry/`.

## 1. Fatos verificados agora

| # | Fato | Onde |
|---|---|---|
| G1 | MODELO: `NLS_CHARACTERSET = WE8MSWIN1252`. Leitura do responsável, como STARTUPADMIN, com a consulta exata colada | `leitura_p4_charset.txt:5-9` |
| G2 | O limite local conta **caracteres** (`len`) e não transforma o valor | `oracle_dba.py:105-107`, `1000-1009`, `1036` |
| G3 | O PKG recusa `LENGTHB(..) > 128` nos 3 textos com PARAM_INVALIDO. `v_user`, `v_prog` e `v_mach` são `VARCHAR2(128)` | `ops_kill_v2_migracao_parte2.sql:77-80`, `104-109`; `item6/ops_kill.sql:131-133` |
| G4 | O PKG filtra por `inst_id`, `sid` e `serial#`, compara o `logon_time` como DATE e compara os textos como RAW: `DECODE(UTL_RAW.CAST_TO_RAW(obs), UTL_RAW.CAST_TO_RAW(esp), 0, 1)` | `parte2.sql:122-133` |
| G5 | No caminho de produção, a identidade esperada vem **só** da reconsulta DIAG cujo hash bateu. O LLM manda só `inst_id`, `sid` e `serial` | `oracle_dba.py:1386`, `1408-1409`, `1465-1472`, `2339-2341`, `2406-2407`; Web `app.py:386-393`; CLI `main.py:441-444` |
| G6 | Não há modo thick: o grep de `init_oracle_client` em `src/` e em `app.py` dá 0 ocorrências | grep desta conferência |
| G7 | O fake simula o LENGTHB em UTF-8 e diz que isso é o MODELO. `PREMISSA_CHARSET_MODELO` não é usada (grep em `tests/`, `src/` e `tools/` acha só a definição). A citação `ops_kill.sql:123-125` envelheceu; hoje são as linhas 131-133 (L9) | `fakes_oracle.py:24-27`, `145-146` |
| G8 | Só o K3 depende do ramo LENGTHB do fake. Grep em `tests/` por `"é" *`, `* 128`, `* 129`, `LIMITE_LENGTHB_IDENTIDADE` e `BINDS_IDENTIDADE_TEXTO`: só o K3 e os casos de 129 caracteres, que a validação local recusa antes do fake (L70) | `test_oracle_kill.py:806-808`, `884-911` |
| G9 | O K3 mata `m27_limite_em_bytes_utf8` e `M_LIMITE_GE_128` pela contagem de execute (906), e não pelo status | `v2_refeito/correcao/mut_k3.json:2,16`; `test_oracle_kill.py:906` |
| G10 | O tratamento, no Python, da recusa PARAM_INVALIDO do PKG já tem prova no K2, com o fake, sem depender do K3 | `test_oracle_kill.py:1494-1498`; `test_item1_intencao.py:585` |
| G11 | Os sandbox atuais leem a identidade esperada da GV$SESSION pela conexão; não a montam a partir de `sys.executable` | `test_oracle_kill.py:1877-1890` |
| G12 | O S6 do C1 recusa constantes com `NLS_` nas funções `sandbox_only` | `decisao_c1.md` §8 |

**Inferências** (esperadas pela documentação, não verificadas no banco; L7):
- **J1:** o modo thin usa sempre UTF-8, e o servidor converte o bind para o charset do banco. Num charset de 1 byte, cada caractere vira exatamente 1 byte. Um caractere fora do cp1252 vira o caractere de substituição do charset, também com 1 byte.
- **J2:** em qualquer charset, as colunas USERNAME, PROGRAM e MACHINE da GV$SESSION têm até 128 bytes.
- **J3:** um caractere suplementar (fora do BMP) vira 1 byte de substituição.
- **J4:** os bytes 0x81, 0x8D, 0x8F, 0x90 e 0x9D do cp1252 não têm mapeamento padrão. Não sei se o Oracle faz a ida e volta deles.

## 2. (b) T6a: o LENGTHB > 128 é inalcançável pelo caminho de produção no MODELO

- O limite local é de no máximo 128 caracteres (G2), o que dá no máximo 128 bytes em WE8MSWIN1252 (J1).
- No fluxo real, o valor vem da GV$SESSION (G5) e já tem no máximo 128 bytes em qualquer charset (J2).
- A `ref` local usa o mesmo formato do PKG.

**Conclusão:** no MODELO, nenhum PARAM_INVALIDO do PKG é alcançável por `matar_sessao_oracle`. O ramo LENGTHB só protege a chamada direta (SQL*Plus pela conta KILL). Do jeito que o C1 escreveu, o T6a falharia sempre na pré-condição. O T6b, com `"é"*64`, mediria 64 bytes e também falharia.

**Decisão:** substitui o T6a e o T6b do C1 §3. Todos exigem v2 e usam `SID_INEXISTENTE`.

| T | Chamada | Valor | Pré-condição (mesma conexão KILL da prova) | Esperado | Auditoria |
|---|---|---|---|---|---|
| **T6a** | bloco direto de 9 formais, como o T6c, parametrizado nos 3 campos | `"a"*129`; os demais campos válidos; `ref = uuid4().hex` | `_exigir_lengthb(conn, v, 129)` | `p_status == "PARAM_INVALIDO"` | 1 linha por `ref`: PARAM_INVALIDO, com `alvo_*` e `campos_divergentes` nulos |
| **T6b** | igual ao T6a, nos 3 campos (reforço sobre o C1, que fazia só `program`) | `"a"*128` | `_exigir_lengthb(conn, v, 128)` | ALVO_NAO_ENCONTRADO, o que prova `>` e não `>=` | 1 linha por `ref`, ALVO_NAO_ENCONTRADO |
| **T6c** | sem mudança | — | — | — | — |
| **T6d** (recomendado) | `matar_sessao_oracle(sid=SID_INEXISTENTE, ...)`, caminho de produção | `program = "é"*128` e `"ś"*128` (ś, fora do cp1252) | `_exigir_lengthb(conn, v, 128)` | ALVO_NAO_ENCONTRADO e `resultado_desconhecido is False` | 1 linha por `ref`, ALVO_NAO_ENCONTRADO |

- **O que o T6d prova no banco:** no MODELO, o limite local e o do PKG coincidem para caracteres dentro e fora do cp1252. Assim a P4 deixa de ser só um documento e vira teste.
- **Helper `_exigir_lengthb(conn, valor, esperado)`:**
  - executa `SELECT LENGTHB(:v) FROM DUAL` e fecha o cursor no `finally`;
  - se o valor medido for diferente do esperado, chama `pytest.fail("PREMISSA_CHARSET_MODELO: LENGTHB medido=<n>, esperado=<m>")`, nunca `skip`;
  - a mensagem leva só números e não contém `NLS_` (S6).
- **Por que medir o LENGTHB em vez de ler o `NLS_CHARACTERSET`:** a medida passa pela mesma conversão que o PKG recebe (o mesmo driver, o mesmo bind e a mesma conexão). Ler `nls_database_parameters` poria `NLS_` no teste e violaria o S6 (G12).
- **Fora do teste:** o caractere suplementar (J3). Pelo caminho de produção ele nunca chega ao PKG, porque a fonte é a GV$SESSION de 1 byte. Qualquer resultado seria falha fechada.

## 3. (a) O fake e o K3

**Decisão:** o comportamento do fake e as asserções do K3 **não mudam**. Muda o rótulo: o UTF-8 do fake passa a ser declarado como **hipótese de banco multibyte (AL32UTF8)**, e não como o MODELO.

O K3 prova duas coisas:
- **(i) O limite local conta caracteres.** Mata o m27 e o `M_LIMITE_GE_128` pela contagem de execute (G9) e vale em qualquer charset.
- **(ii) O Python trata a recusa do PKG por bytes** quando caracteres e bytes divergem. Isso só acontece em banco multibyte.

Por que manter o UTF-8:
- Com o fake em 1 byte, o caso `"é"*128` daria ENCERRADA por tautologia, porque o fake e a validação local usariam o mesmo `len`. O K3 perderia o ponto (ii) sem matar nenhum mutante novo.
- O charset do banco de produção não foi lido; só o do MODELO. A hipótese multibyte continua relevante.
- O comportamento do MODELO passa a ser provado no banco real, pelo T6d, que é prova mais forte que o fake.

**A expectativa do `"é"*128` continua PARAM_INVALIDO**, agora rotulada como hipótese AL32UTF8. Não é alteração de expectativa, e sim correção de premissa (L7). Texto para a lista de alterações: "fake e K3: premissa de charset corrigida pela leitura P4 (WE8MSWIN1252 no MODELO); comportamento e asserções inalterados; o caso `"é"*128` → PARAM_INVALIDO passa a ser hipótese AL32UTF8; o MODELO é provado pelo T6d".

**Mudanças mínimas, para o K:**
1. `fakes_oracle.py:24-27`:
   - comentário novo, que cita a leitura P4, `parte2.sql:104-106` e `item6/ops_kill.sql:131-133`;
   - `CHARSET_SIMULADO_LENGTHB = "AL32UTF8"` entra no lugar de `PREMISSA_CHARSET_MODELO`, que não tem uso (G7);
   - `CHARSET_MODELO_VERIFICADO = "WE8MSWIN1252"`, com a fonte.
2. `fakes_oracle.py:145`:
   - o codec passa a vir de `{"AL32UTF8": "utf-8"}[CHARSET_SIMULADO_LENGTHB]`. Assim, trocar o rótulo sem trocar o codec dá `KeyError`, em vez de deixar um rótulo falso em silêncio (L17);
   - o comentário da 146 também muda.
3. `test_oracle_kill.py:888` e `895-897`: o comentário e o docstring passam a dizer "hipótese AL32UTF8; o MODELO é WE8MSWIN1252 (P4) e o caso é provado pelo T6d". Os `ids` podem ficar.

**Prova:** o comportamento não muda, então nenhum teste desta parte falha no código atual. O controle é a regressão:
- o m0 passa;
- o `M_LIMITE_GE_128` e o `m27` (`mut_k3.json`) morrem como antes;
- o caso `"é"*128` → PARAM_INVALIDO é o teste da invariante do comentário (L23): ele falha se alguém passar o fake para 1 byte.

## 4. (c) Caracteres fora do cp1252 e a comparação de identidade

**Kill indevido: não.**
1. O trio (`inst_id`, `sid`, `serial#`) e o `logon_time` não passam por conversão de caracteres (G4).
2. No caminho de produção, o texto esperado é o próprio observado lido pela DIAG (G5). O percurso é bytes do banco → Unicode (thin) → bytes do banco no bind. Para os bytes com mapeamento, a ida e volta é exata e a comparação RAW dá igual.
3. A conversão com perda só acontece em texto que não veio do banco, e esse texto não existe no caminho de produção. O LLM não fornece a identidade (G5).
4. **Colisão:** dois textos diferentes fora do cp1252 podem virar o mesmo byte. Isso já acontece no logon do alvo, quando o banco guarda o `program` com perda. O PKG compara com o que o banco guardou, então a conversão não cria colisão nova. Além disso, o texto é a segunda camada, depois do trio e do `logon_time`.
5. **No Python,** o hash compara duas leituras DIAG, exatas em Unicode (`oracle_dba.py:1408-1409`), sem nenhuma transformação (`1036`).

**Recusa (falha fechada):**
- **Byte sem mapeamento guardado no banco (J4).** Só aparece com um cliente que grava sem conversão, por exemplo thick com `NLS_LANG` igual ao do banco. A leitura thin pode devolver um caractere de substituição, e o bind volta com outro byte. O resultado é ALVO_DIVERGENTE: linha em `OPS_KILL_AUDIT` com `campos_divergentes`, sem kill e com `resultado_desconhecido` False. Residual operacional: o agente não encerra essa sessão.
- **Identidade montada fora da GV$SESSION.** Um teste sandbox que montasse a identidade a partir de `sys.executable` ou do hostname poderia receber ALVO_DIVERGENTE, por substituição ou por truncamento. **Regra para o K:** a identidade esperada é sempre lida da GV$SESSION, como já acontece (G11).

**Registros:**
- JSONL, e-mail e `auditoria_oracle.log` não mudam.
- `OPS_KILL_AUDIT` guarda os textos no charset do banco. Na ALVO_DIVERGENTE, a `mensagem` leva o esperado já convertido (`parte2.sql:143-148`).
- Nos T6, as colunas `alvo_*` ficam nulas, e os valores de teste são sintéticos (L57).

**Entradas:** LLM, CLI, Web e o rerun do Streamlit não mudam, porque a mudança é só em testes.

## 5. (d) O que muda no §8 do C1

- **S0:** T6a, T6b, T6c e T6d entram em `NOMES_SANDBOX_KILL` com a versão 2.
- **S2:** sem mudança na regra. O T6a e o T6b passam para o grupo do bloco direto: a prova e o `execute` usam a mesma conexão.
- **S4 (reescrito):**
  - em todo `execute` de bloco direto (T2, T6a, T6b e T6c), `p_sid` é o `Name` `SID_INEXISTENTE`;
  - T6a, T6b e T6c não chamam `matar_sessao_oracle`;
  - o T6d tem exatamente uma `matar_sessao_oracle(` com `sid=SID_INEXISTENTE`.
- **S8:** o bloco v2 direto é uma única constante, usada pelo T6a, T6b e T6c, com as 9 associações.
- **S9 (novo):**
  - no T6a, no T6b e no T6d, a linha de `_exigir_lengthb(` vem antes da chamada ao PKG;
  - ela usa o mesmo `Name` de conexão da prova da versão.
- **S3b (novo):** testa `_exigir_lengthb` com cursor fake.
  - Valor igual: retorna.
  - Valor diferente: `Failed`, e não `Skipped`.
  - O SQL capturado é `SELECT LENGTHB(:v) FROM DUAL`, com o bind `v`.
- **S6:** sem mudança. É ele que proíbe ler `NLS_CHARACTERSET` no teste.

**Mutantes novos** (nomes conferidos contra `^[A-Za-z0-9_-]{1,40}$`, L55):

| Mutante | Morto por |
|---|---|
| `M_SB17_T6D_SEM_PRECONDICAO` | S9 |
| `M_SB18_LENGTHB_DIVERGENTE_VIRA_SKIP` | S3b |
| `M_SB19_T6A_VIA_MATAR_SESSAO` | S4 |
| `M_SB20_PRECONDICAO_DEPOIS_DA_CHAMADA` | S9 |

- O `M_SB9_BLOCO_DIRETO_ALVO_REAL` passa a cobrir também o T6a e o T6b.
- **Regressão:** `mut_k3.json`, para o `M_LIMITE_GE_128` e o `m27`.
- Os valores 129 e 128 do corpo sandbox só se provam no ensaio. Esses testes não rodam sem Oracle.
- **Controle negativo:** S9, S3b e o S4 reescrito falham no código atual, porque o helper e os T6 ainda não existem.

**Contagem:** os T6 passam de 5 casos no C1 (3+1+1) para 9 (T6a ×3, T6b ×3, T6c ×1, T6d ×2). O K registra o N final de skipped (regra do 01:27).

## 6. Onde o fluxo falha fechado e onde não

| Evento | Desfecho |
|---|---|
| LENGTHB medido diferente do esperado | `pytest.fail` antes da chamada ao PKG |
| Erro no SELECT da pré-condição | erro de teste, sem chamada |
| Versão trocada entre a prova e a chamada (T6d) | v1: PLS-00306, ERRO_ORACLE desconhecido, sem kill (`SID_INEXISTENTE`) |
| PKG sem o ramo LENGTHB (mutado no banco) | T6a falha (ALVO_NAO_ENCONTRADO), sem kill |
| **Não fecha:** DSN fora do MODELO (P5) | ficam linhas de auditoria naquele banco. Se ele for multibyte, o T6d falha, o que é um indício parcial |

## 7. PENDENTE APROVAÇÃO (do responsável; não decidi por ele)

| # | Pendência | Recomendação |
|---|---|---|
| P6 | Incluir `tests/fakes_oracle.py` nos arquivos previstos do plano (§3). Sem isso, o passo 1 do §5 dá FALHA (`PROCESSO.md:181`) | aceitar: só comentário, constante sem uso e mapa de codec, sem mudança de comportamento. Se recusar, o comentário falso sobre o MODELO fica no fake |
| P7 | Declarar não provável no MODELO, pelo caminho de produção, o PARAM_INVALIDO do PKG (por tamanho e por `ref`). Prova substituta: T6a e T6c para o ramo do PKG; K2 e K3 para o tratamento no Python | aceitar |

Nada aqui pede grant, objeto, `db/`, `registry/` nem mudança na lista de usuários protegidos.

## 8. Residuais

- **Charset do banco de produção:** não foi lido. A segurança não depende dele (J2 e falha fechada). Num banco multibyte, o T6d falha de propósito.
- **J3 e J4:** sem verificação no banco, e com desfecho fechado nos dois casos.
- **TOCTOU e interrupção:** iguais ao C1 §10. Os T6 só usam alvo inexistente.
