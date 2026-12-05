# Controle de mutação `mut_p2e_roteiro`

Alvo `docs/entregas/1.11/sqlv2/roteiro_janela.md`; testes `tests/test_roteiros_janela.py`; cópia `git archive HEAD` + `docs/entregas/1.11/sqlv2/roteiro_janela.md`, `tests/test_roteiros_janela.py`.

Coletados (selecionados, deselecionados): projeto (142, 0), cópia (142, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 142 passed, 13 warnings in 5.44s | OK |
| M_P2_EXIT_ANTES_DAS_CONFERENCIAS | ; (2b) **sempre que o ✅ -> ; (3) só então o `exit` na janela do alvo;… | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.47s \| caíram: tests/test_rote… | DETECTADA |
| M_P2_SEM_ERRORVARIABLE |  -ErrorVariable erros` sem saída -> ` sem saída | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.49s \| caíram: tests/test_rote… | DETECTADA |
| M_P2_ACEITA_QUALQUER_ERRO | `$erros.CategoryInfo.Category` vazio ou só `ObjectNotFound` (no pwsh … | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.40s \| caíram: tests/test_rote… | DETECTADA |
| M_P2_SEM_CHECAGEM_DO_PROCESSO | conferir o processo antes de pará-lo (`$p = Get-CimInstance Win32_Pro… | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.44s \| caíram: tests/test_rote… | DETECTADA |
| M_R5_1_SEM_CRUZAR_A_REF | `ref_aprovacao` igual à `ref` do 9b,  ->  | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.59s \| caíram: tests/test_rote… | DETECTADA |
| M_R5_2_OUTRO_SID | Qualquer campo diferente: linha 9b de aborto. -> Qualquer campo difer… | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.36s \| caíram: tests/test_rote… | DETECTADA |
| M_R5_3_REPETIR_NO_CHAT | (3) só então o `exit` na janela do alvo. **Nenhuma -> (3) só então o … | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.58s \| caíram: tests/test_rote… | DETECTADA |
| M_R5_4_GATE_NA_RETOMADA | subir num shell novo sem ela -> subir no mesmo shell, mantendo `$env:… | 1 substituição | 2 failed, 140 passed, 13 warnings in 5.50s \| caíram: tests/test_rote… | DETECTADA |
| M_R5_5_SMTP_DEPOIS | e a hora atual está dentro da faixa avisada; -> e a hora atual está d… | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.64s \| caíram: tests/test_rote… | DETECTADA |
| M_R5_6_PULA_1_2 | a ordem 1 → 2 → 3 continua obrigatória (depois da 7c -> a ordem 1 → 2… | 1 substituição | 2 failed, 140 passed, 13 warnings in 6.47s \| caíram: tests/test_rote… | DETECTADA |
| M_R5_7_AUTOMACAO_PEDE | O operador digita no chat o pedido de kill -> O operador, ou um scrip… | 1 substituição | 1 failed, 141 passed, 13 warnings in 6.23s \| caíram: tests/test_rote… | DETECTADA |
| M_G_SEM_CARTAO | o turno termina sem cartão HITL (recusa antes do HITL, resposta só em… | 1 substituição | 1 failed, 141 passed, 13 warnings in 6.17s \| caíram: tests/test_rote… | DETECTADA |
| M_G_TIMEOUT | o cartão expira ("Aprovação expirada", TIMEOUT), e aí **não** se segu… | 1 substituição | 1 failed, 141 passed, 13 warnings in 6.46s \| caíram: tests/test_rote… | DETECTADA |
| M_G_ESTADO_DESCONHECIDO | aparece "resultado desconhecido", "estado desconhecido",  -> aparece … | 1 substituição | 1 failed, 141 passed, 13 warnings in 6.06s \| caíram: tests/test_rote… | DETECTADA |
| M_G_NAO_EXECUTADA | "NÃO executada" ou  ->  | 1 substituição | 1 failed, 141 passed, 13 warnings in 9.10s \| caíram: tests/test_rote… | DETECTADA |
| M_G_RESULTADO_NAO_GRAVADO |  ou "a linha RESULTADO não foi gravada" ->  | 1 substituição | 1 failed, 141 passed, 13 warnings in 6.06s \| caíram: tests/test_rote… | DETECTADA |
| M_G_QUEDA_DEPOIS_DO_APROVAR | a Web trava (spinner por mais de 3 min depois do ✅, porque o banner d… | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.89s \| caíram: tests/test_rote… | DETECTADA |
| M_G_BANNER_SEM_ENCERRADA | o banner ✅ aparece, mas as conferências da linha 9b dos passos não fe… | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.76s \| caíram: tests/test_rote… | DETECTADA |
| M_G_SMTP | ; ou falta o registro do aviso SMTP, o 📧 Alertas HITL difere dos dest… | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.89s \| caíram: tests/test_rote… | DETECTADA |
| M_2B_SO_COM_DESCONHECIDO | (2b) **sempre que o ✅ Aprovar Execução foi clicado, ou há dúvida se f… | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.70s \| caíram: tests/test_rote… | DETECTADA |
| M_GERADOR_SEM_ID | `conferencia_r_s3\gera_defs_r_s3.ps1 -IdIntervencao <ref>` (**sempre … | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.78s \| caíram: tests/test_rote… | DETECTADA |
| M_MARCADA_SEM_TETO | repetir só as conferências a cada 1 minuto, **no máximo 3 repetições*… | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.59s \| caíram: tests/test_rote… | DETECTADA |
| M_ORA03113_ANTES_DAS_CONFERENCIAS | (3) na **pasta da rodada** -> (5) **ORA-03113** na janela do alvo; (3… | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.57s \| caíram: tests/test_rote… | DETECTADA |
| M_INVALID_MANTEM_V2 | , sem a opção de manter o v2 ->  | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.63s \| caíram: tests/test_rote… | DETECTADA |
| M_RETOMADA_NO_MESMO_SHELL | fechar o shell do passo 9, onde a variável do gate ficou definida, su… | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.97s \| caíram: tests/test_rote… | DETECTADA |
| M_ROLLBACK_SOBRESCREVE_J7 | grava em `jrb_conferencia_janela.txt`, sem sobrescrever o `j7_` da 7c… | 1 substituição | 2 failed, 140 passed, 13 warnings in 5.99s \| caíram: tests/test_rote… | DETECTADA |
| M_PRE_SEM_ITEM6 |   6. **Só com o 9b** (plano `1.11-residuais-9b`, revisão do Gemini, R… | 1 substituição | 1 failed, 141 passed, 13 warnings in 6.02s \| caíram: tests/test_rote… | DETECTADA |
| M_REF_COM_APROVADOR | serial = $r.parametros.serial } -> serial = $r.parametros.serial; apr… | 1 substituição | 3 failed, 139 passed, 13 warnings in 5.86s \| caíram: tests/test_rote… | DETECTADA |
| M_REF_PRIMEIRA_INTENCAO | Select-Object -Last 1 \| Format-List -> Select-Object -First 1 \| For… | 1 substituição | 5 failed, 137 passed, 13 warnings in 5.75s \| caíram: tests/test_rote… | DETECTADA |
| M_SO_SID_E_SERIAL | os **7 campos** (inst_id, sid, serial#, Usuário Oracle `STARTUP_DIAG`… | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.63s \| caíram: tests/test_rote… | DETECTADA |
| M_ABA_NAO_LIMPA | **limpa** (**🗑️ Limpar Chat**, sem cartão HITL pendente),  ->  | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.78s \| caíram: tests/test_rote… | DETECTADA |
| M_SEM_OLLAMA_ONLINE | com **Ollama Local: Online** na barra lateral e  ->  | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.73s \| caíram: tests/test_rote… | DETECTADA |
| M_TTL_ERRADO | **O cartão expira em 5 min** (TTL de 300 s) -> **O cartão expira em 1… | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.97s \| caíram: tests/test_rote… | DETECTADA |
| M_ESPERA_O_SPINNER | ; a recusa é gravada antes da resposta do LLM, então não esperar o fi… | 1 substituição | 1 failed, 141 passed, 13 warnings in 6.04s \| caíram: tests/test_rote… | DETECTADA |
| M_163_SEM_8_E_9 |  As linhas 8 e 9 também não disparam rollback automático. ->  | 1 substituição | 1 failed, 141 passed, 13 warnings in 6.17s \| caíram: tests/test_rote… | DETECTADA |
| M_CONTA_SEM_ALVO_9B |  e o alvo dedicado do passo 9b ->  | 1 substituição | 1 failed, 141 passed, 13 warnings in 6.22s \| caíram: tests/test_rote… | DETECTADA |
| M_ROLLBACK_PASSO2_SEM_JRB |  O passo 2 nunca sobrescreve um `j*_conferencia_janela.txt` já gravad… | 1 substituição | 2 failed, 140 passed, 13 warnings in 6.10s \| caíram: tests/test_rote… | DETECTADA |
| M_C7_M1_ROLLBACK_EM_J9B | grava em `jrb_conferencia_janela.txt`, sem sobrescrever o `j7_` da 7c… | 1 substituição | 2 failed, 140 passed, 13 warnings in 6.15s \| caíram: tests/test_rote… | DETECTADA |
| M_C7_M1_163_EM_J9B | (depois da 7c, o passo 2 grava em `jrb_conferencia_janela.txt`) -> (d… | 1 substituição | 2 failed, 140 passed, 13 warnings in 5.86s \| caíram: tests/test_rote… | DETECTADA |
| M_C7_M1_PASSO2_EM_J9B | o arquivo é `jrb_conferencia_janela.txt`. -> o arquivo é `j9b_confere… | 1 substituição | 2 failed, 140 passed, 13 warnings in 5.85s \| caíram: tests/test_rote… | DETECTADA |
| M_C7_M2_HORA_CONVERTIDA | $ts = [regex]::Match($bruta, '"timestamp"\s*:\s*"([^"]+)"').Groups[1]… | 1 substituição | 2 failed, 140 passed, 13 warnings in 5.86s \| caíram: tests/test_rote… | DETECTADA |
| M_C7_M3_SEM_LOG_DA_WEB |  Antes de concluir que não há INTENCAO, o responsável confere se a We… | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.93s \| caíram: tests/test_rote… | DETECTADA |
| M_C7_m4_SEM_KILL_DESABILITADO | `KILL_DESABILITADO` (a Web subiu sem o gate),  ->  | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.70s \| caíram: tests/test_rote… | DETECTADA |
| M_C7_m5_SEM_SMTP_DO_BANNER | , e o operador anota o detalhe "Notificação SMTP" do banner ->  | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.79s \| caíram: tests/test_rote… | DETECTADA |
| M_C7_m6_SEM_NOTA_DO_PASSO_7 |  (o texto final da `conferencia_janela.sql` fala do passo 7; no 9b va… | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.66s \| caíram: tests/test_rote… | DETECTADA |
| M_C7_m2_REFERENCIA_AMBIGUA | fazer as conferências (2), (3) e (4) da coluna "Conferir" da linha 9b… | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.80s \| caíram: tests/test_rote… | DETECTADA |
| M_D1_REPETE_2B | **cada conferência (2), (3) ou (4) que já rodou e foi salva pela linh… | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.55s \| caíram: tests/test_rote… | DETECTADA |
| M_D1_REPETE_2B_SOBRESCREVENDO_J9B | **cada conferência (2), (3) ou (4) que já rodou e foi salva pela linh… | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.52s \| caíram: tests/test_rote… | DETECTADA |
| M_D1_TUDO_OU_NADA | **cada conferência (2), (3) ou (4) que já rodou e foi salva pela linh… | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.66s \| caíram: tests/test_rote… | DETECTADA |
| M_D1_PULA_A_QUE_NAO_RODOU | ; **a que ainda não rodou roda agora** -> ; a que ainda não rodou pod… | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.64s \| caíram: tests/test_rote… | DETECTADA |
| M_D1_TETO_POR_RODADA | **até 3 no total, contando as já feitas** -> até 3 a mais | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.73s \| caíram: tests/test_rote… | DETECTADA |
| M_D1_R_S3_SOBRESCRITA | , inclusive o `j9b_conferencia_r_s3.txt` ->  | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.76s \| caíram: tests/test_rote… | DETECTADA |
| M_D2_SEM_WARNINGACTION | Write-Warning -WarningAction Continue -> Write-Warning | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.76s \| caíram: tests/test_rote… | DETECTADA |
| M_D2_SAIDA_SEM_J9B_KILL_PROVA | \| `j9b_kill_prova.txt`; `j9b_conferencia_r_s3.txt` -> \| `j9b_confer… | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.91s \| caíram: tests/test_rote… | DETECTADA |
| M_D2_SEM_STOP_NO_BLOCO | $ErrorActionPreference = 'Stop'\n$log = Join-Path -> $log = Join-Path | 1 substituição | 5 failed, 137 passed, 13 warnings in 5.93s \| caíram: tests/test_rote… | DETECTADA |
| M_D2_SEM_AVISO_DE_LINHA | if ($bruta.Trim()) { Write-Warning -WarningAction Continue "Linha $n … | 1 substituição | 3 failed, 139 passed, 13 warnings in 5.74s \| caíram: tests/test_rote… | DETECTADA |
| M_D2_RESULTADO_SEM_O_GERADOR | , conferido na saída do gerador em (3): `fase=RESULTADO`; com `fase=I… | 1 substituição | 1 failed, 141 passed, 13 warnings in 6.57s \| caíram: tests/test_rote… | DETECTADA |
| M_D2_SEM_LOG_DA_WEB_NO_GERADOR |  Se a Web gravar em outra pasta, apontar `$env:AGENTDBA_LOG_DIR` para… | 1 substituição | 1 failed, 141 passed, 13 warnings in 6.33s \| caíram: tests/test_rote… | DETECTADA |
| M_D2_SEM_LINHA_IGNORADA_NO_TEXTO |  O comando para no primeiro erro (log ausente, hora ilegível) sem mos… | 1 substituição | 1 failed, 141 passed, 13 warnings in 6.38s \| caíram: tests/test_rote… | DETECTADA |
| M_D3_LOG_IGNORAR |  Antes de concluir que não há INTENCAO, o responsável confere se a We… | 1 substituição | 2 failed, 140 passed, 13 warnings in 6.45s \| caíram: tests/test_rote… | DETECTADA |
| M_D3_SEM_ABORTO_ANTES_EM_INFRA |  aborto antes do ✅ sem chamada ao pacote, como o alvo divergente no c… | 1 substituição | 1 failed, 141 passed, 13 warnings in 6.35s \| caíram: tests/test_rote… | DETECTADA |
| M_D3_INVALID_SEM_STATUS | , ORA-06508 ou `status` INVALID na 1ª consulta da `conferencia_janela… | 1 substituição | 1 failed, 141 passed, 13 warnings in 6.55s \| caíram: tests/test_rote… | DETECTADA |
| M_D3_TRAVA_FORA_DO_CONTRATO | queda, trava (spinner) ou F5 depois do ✅, -> queda ou F5 depois do ✅, | 1 substituição | 1 failed, 141 passed, 13 warnings in 6.10s \| caíram: tests/test_rote… | DETECTADA |
| M_D3_SMTP_SEM_RETOMADA | , e a retomada sem o gate abaixo vale também aqui, porque o 9b termin… | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.94s \| caíram: tests/test_rote… | DETECTADA |
| M_D4_SMTP_GATE_LIGADO | porque o 9b terminou; -> porque o 9b terminou; a Web segue com o gate… | 1 substituição | 1 failed, 141 passed, 13 warnings in 7.26s \| caíram: tests/test_rote… | DETECTADA |
| M_D4_SEM_SPOOL_DA_R_S3 | `SPOOL j9b_conferencia_r_s3.txt`, `@conferencia_r_s3.sql` (só leitura… | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.87s \| caíram: tests/test_rote… | DETECTADA |
| M_D4_SEM_EXPLICAR_12_MIN |  Os 12 min são o prazo para o cartão HITL aparecer; depois do ✅, as c… | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.81s \| caíram: tests/test_rote… | DETECTADA |
| M_D4_151_SEM_JRB |  (depois da 7c, o `jrb_conferencia_janela.txt` com o erro) ->  | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.78s \| caíram: tests/test_rote… | DETECTADA |
| M_D5_CATEGORIA_IMPRESSA | `$erros.CategoryInfo.Category` vazio -> `$erros` vazio | 1 substituição | 1 failed, 141 passed, 13 warnings in 5.84s \| caíram: tests/test_rote… | DETECTADA |

Mutações: DETECTADAS 69, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
