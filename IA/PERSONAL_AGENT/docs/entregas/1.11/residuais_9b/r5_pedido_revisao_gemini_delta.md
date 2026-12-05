# Pedido de revisão adversarial (delta): passo 9b do roteiro da janela, depois das correções

Plano `1.11-residuais-9b`, passo 2 com a emenda E1. O 9b é um kill de prova pelo agente, pela Web, depois da janela. A notificação SMTP é real e vai para os destinatários de produção.

Sua revisão anterior (`docs/entregas/1.11/residuais_9b/r5_revisao_gemini.md`, base `85d303f`) trouxe os achados R5-01 a R5-11. A triagem deles está em `p3_triagem_gemini.md`. Esta revisão confere **só o texto novo**. A janela com o 9b só começa se esta revisão não tiver achado bloqueante aberto.

## Escopo (somente leitura)

- **Texto:** `docs/entregas/1.11/sqlv2/roteiro_janela.md`, no commit indicado pelo responsável ao enviar este pedido:
  - linha 15: pré-requisito 6, o aviso SMTP registrado antes do ▶;
  - linha 46: a conta STARTUP_DIAG também para o alvo do 9b;
  - linhas 101 a 108: "Achar a `ref` de uma intervenção da Web pelo log", com o comando PowerShell;
  - linha 129: o passo 9b, nas colunas "O que", "Conferir" e "Saída";
  - linha 146: o `SPOOL` da conferência antes do rollback, com o `jrb_` depois da 7c;
  - linhas 170 e 171: os critérios do 9b, com os gatilhos, a ordem do aborto e o D1;
  - linha 173: a linha 163 antiga, sobre o sem rollback automático nos passos 8, 9 e 9b;
  - linha 183: o Rollback passo 2 e o arquivo `jrb_`.
- **Comparação:** `git diff e9afcb9 -- docs/entregas/1.11/sqlv2/roteiro_janela.md`.
- **Testes do texto:**
  - `tests/test_roteiros_janela.py`: `test_c7_c1_*`, `test_r5_*` e `test_c7p2_*`;
  - `tests/test_web_loopback.py`: `test_r5_06_*`.
- **Conferência interna já feita:** `docs/entregas/1.11/residuais_9b/p2/conferencia_p2.md` e `conferencia_p2_restrita.md`, as C7 do `seguranca`. Os achados M1, M2, m1 a m6, n1 e n2 já foram corrigidos.
- **Código citado pelo texto** (para conferir rótulos e comportamento):
  - `app.py`;
  - `src/tools/oracle_dba.py`;
  - `docs/entregas/1.11/sqlv2/conferencia_r_s3/gera_defs_r_s3.ps1`, `conferencia_r_s3.sql` e `conferencia_janela.sql`.

## Perguntas

1. Cada achado R5-01 a R5-11 ficou fechado no texto novo? Se algum ficou só em parte, diga o que falta, com a linha.
2. O texto novo criou um caminho novo para:
   - um kill fora do alvo dedicado;
   - uma aprovação que não seja humana;
   - uma segunda tentativa;
   - um falso ENCERRADA na evidência?
3. O comando "Achar a `ref`" escolhe a INTENCAO certa e mostra a hora certa no PowerShell 7 e no 5.1? A falha dele, por exemplo com o log em outra pasta ou com uma linha truncada, leva a parar, nunca a escolher outra intervenção?
4. Os gatilhos de aborto (linha 170) e a classificação D1 (linha 171) cobrem todo desfecho que a Web pode mostrar depois do pedido e do ✅? Algum deles leva a uma ação contraditória?
5. A ordem "conferências com o alvo aberto, depois `exit`", com até 3 repetições, termina sempre num estado definido dentro do orçamento de cerca de 12 min?
6. Os nomes de arquivo de evidência (`j7_`, `j9b_`, `jrb_`) evitam sobrescrever qualquer prova, inclusive num rollback depois dos passos 8, 9 ou 9b?

## Regras

- **Somente leitura:** nenhuma conexão a banco, nenhuma alteração no repositório, sem ler o `.env`.
- **Mutantes:** se rodar algum, use uma cópia temporária apagada ao final e informe o `rc` e a contagem.
- **Saída:** um relatório em `docs/entregas/1.11/residuais_9b/r5_revisao_gemini_delta.md`, não versionado até a triagem. Para cada achado, informe:
  - severidade: bloqueante, maior ou menor;
  - linha;
  - cenário concreto;
  - correção sugerida.
