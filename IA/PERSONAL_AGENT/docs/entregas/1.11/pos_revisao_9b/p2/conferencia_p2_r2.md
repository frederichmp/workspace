# C7 restrita do P2, reconferência (regra do P5): CONFORME

- Conferente: `seguranca`, `claude-opus-5-5`. Data: 2026-12-06. Base: `main`, HEAD `de90808`.
- Objeto: a correção do NÃO CONFORME da `conferencia_p2.md` (seção 2). Só o diff da correção foi conferido.

## Verificado agora

| Ponto | Evidência | Veredito |
|---|---|---|
| O texto da l.137 é igual, palavra por palavra, ao proposto: último `@` da única linha `CONNECT`; "(única exceção ...)" mantido; só o trecho casado; sem casamento, sem `@` ou com mais de uma `CONNECT`, não mostra nada e conta como não dar para conferir; a falha fechada "não abre" vem em seguida | `git diff` de `roteiro_janela.md` | OK |
| O teste troca o 2º trecho pelo reforçado e acrescenta o trecho do filtro, os dois com `restricao.count == 1 and par.count == 1`. Nenhuma outra linha muda; o diff do arquivo só acrescenta (`@@ -1824,0 +1825,40`) | `git diff -U0` de `tests/test_roteiros_janela.py` | OK, reforço |
| As contagens de "MODELO" (3) e "produção" (1) e as vedações seguem iguais; o texto novo não traz "chat" nem termo de `_PERMISSOES_PROIBIDAS` | teste l.1851-1856; texto da l.137 | OK |
| Suíte do arquivo | `C:\AgentDBA\pos_revisao_9b\p2\p2b_pytest.txt`: 146 passed | OK |
| Mutantes: 10/10 DETECTADAS, inclusive `M_A1_PRIMEIRO_ARROBA`, `M_A1_SEM_CASAMENTO_MOSTRA` e `M_A1_SEM_EXCECAO_UNICA`, que sobrevivia antes | `mut_p2_a1b.md`, l.16-22 | OK |

Os dois caminhos de vazamento medidos na sonda da `conferencia_p2.md` (corte no primeiro `@` e resto de substituição sem `@`) agora contrariam o texto, e um teste que já se mostrou capaz de cair os protege.

## Residuais (sem mudança aqui; PENDENTE APROVAÇÃO do responsável)
- R1: a conferência compara o alias, não o banco a que ele resolve. Fechar exige ler o `DB_NAME` depois de conectar.
- R2: o identificador de referência do MODELO não está escrito no roteiro.

Não li o `conn_startup_diag.sql` nem o `.env`, não conectei ao Oracle e não rodei pytest. Os números vêm das evidências citadas.
