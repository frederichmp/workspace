# C7: correções da sessão principal (claude-opus-5-5)

A conferência `conferencia_c7.md` (seguranca, claude-opus-5-5, effort high) deu NÃO CONFORME com 2 falhas, ambas em testes, e 4 residuais. Hash da fiação: `hash_fiacao_antes_c7.txt` = `hash_fiacao_depois_c7.txt` = `hash_fiacao_depois_c1b.txt`.

## N1: docstring do S6 no grep 3.2

- **Falha:** `tests/test_oracle_kill.py`, docstring do `test_s6_sandbox_sem_sql_de_sessao_nem_ambiente`, citava "alter session/system", e o grep 3.2 do PROCESSO §5 a achava.
- **Correção:** o texto passou a "nem ALTER seguido de SESSION ou SYSTEM, em qualquer caixa". A asserção não mudou.
- **Prova:** `git grep -n -i -E 'alter[[:space:]]+(system|session)' -- '*.py'` dava 1 linha e agora dá 0 (rc 1). A sessão principal rodou o comando, porque o guarda barrou o `git grep` no `seguranca`.

## N2: conexão no `assert` (L57)

- **Falha:** em 3 testes sandbox (T1, T3 e T5a), `assert _sessao_viva(conn_alvo, ...)`. Na falha, o pytest imprimiria o repr da conexão, com usuário e DSN.
- **Correção:** `viva = _sessao_viva(conn_alvo, ...)` seguido de `assert viva, "alvo não está vivo"`. A condição é a mesma.
- **Teste novo:** `test_s10_sandbox_sem_conexao_em_assert`.
  - O que examina: as funções `sandbox_only` e os helpers.
  - O que proíbe: `ast.Assert` que cite um nome começando com `conn`.
  - Escopo: um pouco maior que o proposto pela conferência, que cobria só as `sandbox_only`. Os helpers não tinham nenhum caso.
- **Controle negativo (`controle_negativo_c7.txt`):** o S10, rodado contra o arquivo de antes da correção, falha e acusa as 3 linhas (T1, T3 e T5a).
- **Mutante (`mut_k_c7.md`):** `M_SB21_CONEXAO_NO_ASSERT` devolve o `assert` antigo no T1. DETECTADO, 1/1.

## Mutantes e regressão depois das correções

- **`mut_k_testes_c7.md`:** os 21 mutantes do K, sobre o arquivo corrigido, deram 21/21 DETECTADAS. A coleta tem 279 testes, igual no projeto e na cópia.
- **Mutantes do fake:** o `tests/fakes_oracle.py` não mudou depois do `mut_k_fake.md` (2/2).
- **Regressão dos 235:** `regressao/resumo.txt` deu 235/235 em 49 conjuntos, rodada antes do C7. As correções do C7 tocam 3 linhas de testes `sandbox_only`, uma docstring e um teste estático novo.
  - **Âncoras:** `regressao/ancoras_pos_c7.txt` confirma que as âncoras dos 235 têm exatamente 1 ocorrência no arquivo corrigido.
  - **Por que não rodar de novo:** os testes `sandbox_only` são pulados sem `ORACLE_SANDBOX`, então nunca mataram mutante da regressão. O teste novo só pode aumentar a detecção. Rodar outra vez levaria cerca de 6,5 h e não mudaria o resultado. A decisão é declarada aqui e no GOVERNANCA_LOG.

## Contagens

- `tests/test_oracle_kill.py`: 257 passed e 22 skipped.
- Baseline novo da suíte: 1818 passed e 32 skipped. Eram 1770 e 16. Entraram 47 estáticos do K, mais o S10 do C7, e 16 testes sandbox novos, que contam como skipped.

## Residuais do C7

- **R1:** corrigido. A linha 6 do `roteiro_t4_nls.sql` passou a citar a redação completa do `roteiro_ensaio_4_1.md` (credenciais, usuário do Windows, organização, que a `machine` pode trazer, e e-mail).
- **R2, R3 e R4:** registrados como residuais, com o texto da conferência §5. O aceite é do responsável, na pausa do commit. Seguem valendo o P5 e o caso NULL × NULL do P2.
