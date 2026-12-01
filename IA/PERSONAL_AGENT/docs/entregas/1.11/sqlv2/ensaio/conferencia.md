# Conferência do ensaio 4.1 (`roteiro_ensaio_4_1.md`)

- **Quem conferiu:** a sessão principal (claude-opus-5-5), lendo cada arquivo contra a coluna "Conferir" do roteiro. A sessão principal não conectou ao banco. Antes de cada passo, testou só a porta 1521 do MODELO (`Test-NetConnection`), e todos os testes deram `TcpTestSucceeded=True`.
- **Quem executou:** o responsável, no MODELO (base de teste do ambiente controlado, via VPN), de 2026-11-30 20:10 a 2026-12-01 12:47.
- **Veredito do operador:** "Ensaio limpo" (`p7_veredito.md`).
- **Redação L57:** as saídas tiveram usuário do Windows, organização, caminho do perfil e `machine` trocados por `<USUARIO>`, `<ORGANIZACAO>`, `<WORKSPACE>` e `<MAQUINA>`. Os sha256 de antes e de depois estão em `redacao_l57.txt`. O `p2_backup_dbms_metadata.sql` (4,4 MB, sem ocorrências) fica fora do commit, com o sha256 registrado.

## Passo a passo

| Passo | Arquivo | Conferido | Parecer |
|---|---|---|---|
| 1 | `p1_linha_base_v1.txt` | Cópia `ede7525` (Python v1) e PKG v1: 6 passed, sem skipped. | Limpo. A primeira tentativa (`p1_tentativa1_sem_credenciais.txt`: 5 failed, 1 passed) rodou sem o `.env` na cópia de trabalho. Deu DPY-4001 e ERRO_CONFIG, sem contato com o banco. O responsável copiou o `.env` e a rodada foi refeita. |
| 2 | `p2_executar.sql`, `p2_parte1.txt`, `p2_comparacao_backup_rollback.txt` | Pré-condições dos passos 0 e 1 da parte 1 como o script pede. As 3 colunas v2 estão presentes e anuláveis. Spec e body estão VALID, com 4 argumentos. O backup por DBMS_METADATA é igual ao `rollback_ops_kill_v1.sql` sem comentários e espaços: SPEC 123 × 123 e BODY 1944 × 1944 caracteres, com a caixa preservada. | Limpo. |
| 2b | `p2b_transicao_pkg_v1.txt` | 4 passed; 18 skipped, todos "PKG_OPS_KILL instalado é v1; este teste exige v2"; 0 failed. | Limpo. |
| 3 | `p3_parte2.txt` | `inicio_janela` 30-NOV-26 22:08:08.107260 -03:00. `dba_errors` vazio. Spec e body VALID. 9 argumentos, sem overload e sem DEFAULT. Grant EXECUTE para STARTUP_KILL. `DBA_SOURCE`: ALVO_AUSENTE_NO_KILL 1 e ERRO_PRE_KILL 1, mais 4 linhas com `v_pode_encerrar`. `fim_parte2` 22:08:08.926626. | Limpo. |
| 4 | `p4_testes_v2.txt` | 21 passed, com todos os testes nomeados, inclusive o USUARIO_PROTEGIDO com o alvo aberto; 1 skipped, o T1 ("instalado é v2; este teste exige v1"); 0 failed. | Limpo. |
| 4 (T4) | `p4_t4_r2_A.txt`, `p4_t4_r2_B.txt`, `p4_t4_r2_C.txt` | Rodada 2. Controle `CI_ATIVO` com `NLS_COMP=LINGUISTIC` e `NLS_SORT=BINARY_CI`. O `program` foi definido como `"SQLPLUS.EXE"`, conferido antes da chamada, contra o observado `sqlplus.exe`. Resultado `p_status=ALVO_DIVERGENTE`; a sessão alvo (STARTUP_DIAG) respondeu `VIVA = 1`. Auditoria: ALVO_DIVERGENTE, `campos_divergentes = PROGRAM` e mensagem `esperado: program=SQLPLUS.EXE`. | **Provado:** a comparação de identidade é binária na sessão chamadora sem distinção de maiúsculas. Rodadas anteriores: ver os achados A1 e A2. |
| 5 | `p5_rollback.txt` | `SHOW ERRORS` sem erros. `dba_errors` vazio. Spec e body VALID, com DDL de 2026-12-01 12:26:11. 4 argumentos (`P_INST_ID`, `P_SID`, `P_SERIAL`, `P_STATUS`), sem overload e sem DEFAULT. Grant EXECUTE para STARTUP_KILL. | Limpo. O lembrete "git revert do commit Python" no fim do script vale só para um rollback real e não foi feito no ensaio. |
| 5b | `p5b_transicao_pkg_v1.txt` | 4 passed (os 2 de privilégio, T1 e T5-expr); 18 skipped por versão; 0 failed. | Limpo. O T1 provou que o Python v2 contra o v1 restaurado falha fechado. |
| 6 | `p6_v1_restaurada.txt` | Cópia `ede7525`: 6 passed, sem skipped. | Limpo. As colunas v2 da tabela não atrapalham o v1. |
| 7 | `p7_veredito.md` | "Ensaio limpo". | Os passos 3 e 5 estão limpos. |

**O kill v1 ficou indisponível no MODELO** de 2026-11-30 22:08:08, quando a parte 2 instalou o v2, até 2026-12-01 12:26:11, quando o rollback reinstalou o v1.

## Achados

- **A1. Rodada 1 do T4: a sessão alvo foi encerrada, mas o pacote acertou.** Arquivos: `p4_t4_nls_A.txt`, `p4_t4_nls_B3.txt`, `p4_t4_nls_C.txt`, `p4_t4_diag_B.txt` e `p4_t4_diag_C.txt`.
  - **O que houve:** no pedido do `program_com_maiusculas_trocadas` foi digitado `sqlplus.exe`, igual ao observado (`p4_t4_nls_B3.txt:40`; `DUMP` `73,71,6c,70,6c,75,73,2e,65,78,65` em `p4_t4_diag_C.txt:70`). Os demais campos também batiam, e o alvo STARTUP_DIAG não é protegido. O pacote encerrou a sessão (SID 301, serial 26785), e a auditoria registrou ENCERRADA com `campos_divergentes` nulo.
  - **Por que o pacote acertou:** com identidade exata, ENCERRADA é o comportamento correto. A sessão era a descartável que o roteiro prevê para esse caso.
  - **O diagnóstico só leu o banco:**
    - o controle direto `DECODE(UTL_RAW.CAST_TO_RAW('sqlplus.exe'), UTL_RAW.CAST_TO_RAW('SQLPLUS.EXE'), 0, 1)` deu `1`, com `CI_ATIVO` na mesma sessão;
    - o body instalado (DDL de 30/11 22:08:08, VALID) tem as 3 linhas `CAST_TO_RAW`, nas linhas 81 a 83.
  - **Efeito colateral útil:** esta rodada provou o caminho ENCERRADA do v2 com a identidade exata e as colunas `alvo_*` gravadas.
- **A2. O roteiro do T4 não tem ponto de conferência antes da chamada.** Um erro de digitação no `program` encerra o alvo. A rodada 2 usou `DEFINE` para os 7 valores e mostrou o `program` (`DEFINE program_com_maiusculas_trocadas`) antes do bloco.
  - **Proposta:** levar essa forma ao `roteiro_t4_nls.sql`, que hoje usa `&` com perguntas, e gravar cada janela num spool próprio (`_A`, `_B`, `_C`).
  - **Encaminhamento:** depende de plano e aprovação do responsável. Não foi feito neste commit.
- **A3. Desvios de operação na primeira tentativa do T4, sem chamada ao pacote.**
  - A janela A entrou como STARTUPADMIN, e o roteiro pede STARTUP_DIAG.
  - O `SPOOL OFF` da janela B veio antes do bloco, e o arquivo da janela A foi sobrescrito pela rodada 1.
  - O `p4_t4_nls_B.txt` guarda só as conferências dessa tentativa: `CI_ATIVO` e 9 argumentos.
  - Com STARTUPADMIN como alvo, uma comparação sem distinção de maiúsculas daria USUARIO_PROTEGIDO (`ops_kill_v2_migracao_parte2.sql:141-158`), então não haveria encerramento.
- **A4. O SQL*Plus lê como cp1252 os scripts gravados em UTF-8.** Os acentos dos comentários do PKG chegam corrompidos ao `DBA_SOURCE` (MODELO em WE8MSWIN1252). O código não tem caractere fora do ASCII, e a comparação do backup ignora os comentários.
  - **Proposta:** um item próprio antes da janela, com `NLS_LANG` ou `chcp` do cliente, ou scripts gravados em cp1252.
- **A5. Spool no Windows só grava no `SPOOL OFF`.** Os arquivos da rodada 1 pareciam vazios até o `SPOOL OFF`. O roteiro deve dizer para rodar `SPOOL OFF` em cada janela antes de trazer as saídas (vai junto com o A2).
- **A6. O terminal pode mostrar o resultado de uma rodada antiga.** No passo 5b, o resumo colado no chat era o do passo 4 (`23.12s`). Valeu o arquivo `p5b_transicao_pkg_v1.txt`, gravado às 12:28. Conferir sempre pelo arquivo, como diz a L47.

## Limpeza

- O `.env` copiado para a cópia de trabalho `ede7525` foi apagado sem ser aberto, e a cópia foi removida com `git worktree remove`.
- A pasta de metadados `.git/worktrees/v1` não saiu: "Permission denied", provavelmente porque o OneDrive segura algum arquivo. Ela só tem `logs`, `refs` e `ORIG_HEAD`, e o `git worktree list` não a mostra mais. Para tirá-la, basta um `git worktree prune` com a sincronização pausada.

## O que este ensaio não prova

- O observado NULL do T5, declarado não provável (P2).
- A conferência de que o banco é o MODELO, que ficou como residual (P5).
- A janela de produção: ela repete a parte 2 depois da parte C, a aprovação do texto.
