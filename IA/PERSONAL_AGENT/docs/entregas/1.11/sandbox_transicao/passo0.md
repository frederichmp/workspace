# P0 do plano `1.11-sandbox-transicao` (só leitura, sem conexão)

- **Autor:** sessão principal (claude-opus-5-5), 2026-11-26.
- **Fontes:**
  - `tests/conftest.py:34-47` (`CHAVES_ENV_SANDBOX`);
  - `tests/test_oracle_kill.py:1871-2056` (os 6 testes sandbox atuais);
  - `docs/entregas/1.11/item6/implantacao.md` §7.3 e §7.6 (privilégios e estado do MODELO);
  - `python-oracledb` 26.1.0 instalado, modo thin: não há `init_oracle_client` em `src/tools/oracle_dba.py`.

## 1. Estado do MODELO que afeta o ensaio

- **A parte 1 já foi aplicada em 2026-11-17** (`implantacao.md` §7.6): as 3 colunas v2 existem e o PKG é o v1, VALID. Rodar de novo o passo 2 da parte 1 dá ORA-01430 e aborta o script. O ensaio e a janela rodam só os passos 0 e 1 (leituras e backup) e conferem as colunas em `DBA_TAB_COLUMNS`.
- **O MODELO é a base de teste**, acessível só com a VPN (informado em 2026-11-26). Ensaio e janela usam a mesma base.

## 2. Contas e o que cada uma enxerga (implantacao §7.3 e §7.6)

| Conta (chave do `conftest`) | Privilégio efetivo | Serve para |
|---|---|---|
| KILL (`ORACLE_USER_KILL`) | CREATE SESSION + EXECUTE em `PKG_OPS_KILL` | chamar o PKG; ler `ALL_ARGUMENTS` do PKG (o EXECUTE o torna visível), e assim provar a versão instalada **antes** de chamar |
| DIAG (`ORACLE_USER_DIAG`) | CREATE SESSION + `SELECT_CATALOG_ROLE` | sessão alvo descartável; `GV$SESSION`, `DBA_ARGUMENTS`. **Não** lê `OPS_OWNER.OPS_KILL_AUDIT` (tabela de schema, não de dicionário) |
| MUT (`ORACLE_USER_MUT` = `startupadmin`, DBA) | DBA | é a única conta da lista fechada que lê `OPS_KILL_AUDIT`. Usá-la num teste é decisão do C1 (risco aceito da decisão 4, escopo MODELO) |

Sem grant novo (S2): contar linhas em `OPS_KILL_AUDIT` precisa da conta MUT ou de uma consulta do operador antes e depois.

## 3. O que cada T precisa

| T | Viável em pytest? | Pré-condição obrigatória | Ponto para o C1 |
|---|---|---|---|
| T1 Python v2 × PKG v1 | sim, via `matar_sessao_oracle` com `OPS_KILL_PKG_VERSAO=2` | `ALL_ARGUMENTS` do `KILL_SESSION` = 4 (v1), lida pela conta KILL; senão skip | como os 6 sandbox atuais (que exigem só a variável) se comportam com o PKG v1: hoje dariam falha, não skip |
| T2 bloco v1 × PKG v2 | sim: `cursor.execute` de um bloco PL/SQL com 4 associações pela conta KILL. Não é `ALTER SYSTEM` nem SQL de sessão | `ALL_ARGUMENTS` = 9 (v2), **imediatamente antes** da chamada. Contra um v1, esse bloco **encerra o alvo** | se a prova da versão basta; se o alvo deve ser só a sessão DIAG descartável |
| T3 divergência | sim, via `matar_sessao_oracle` com `program` ou `logon_time` errado | PKG v2 (9) | auditoria (`campos_divergentes`) pela conta MUT ou pelo operador |
| T4 NLS linguístico | **não em pytest**: a sessão chamadora é a conexão KILL aberta dentro do `matar_sessao_oracle`; o NLS só muda por `ALTER SESSION`, que o Python não pode emitir, e o modo thin não lê `NLS_*` do ambiente | — | roteiro SQL do operador (SQL*Plus como STARTUP_KILL, `ALTER SESSION` e o bloco de 9 argumentos contra a sessão DIAG descartável), ou declarar não provável |
| T5 null-safe | provável: `oracledb.connect(..., program="")` existe no modo thin. **Não verificado** que isso deixa `GV$SESSION.PROGRAM` nulo | o teste confere o observado nulo antes de chamar; se não for nulo, falha declarada (não skip silencioso) | aceitar a dependência do comportamento do driver |
| T6 PARAM_INVALIDO | sim: `matar_sessao_oracle` valida antes do banco (`test_identidade_obrigatoria_param_invalido`). Para chegar ao PKG, chamar o bloco de 9 argumentos direto pela conta KILL | PKG v2 (9) | onde testar: no Python (já coberto sem conexão) ou no PKG (bloco direto) |

## 4. Resumo para o C1

1. Prova da versão instalada por `ALL_ARGUMENTS` na conta KILL, antes de qualquer chamada ao PKG, em todos os sandbox de kill (os 4 atuais e os novos).
2. Leitura da auditoria: conta MUT no teste ou consulta do operador.
3. T4 fora do pytest.
4. T5 depende do driver.
5. T6 no PKG exige bloco PL/SQL direto pela conta KILL.

O que fica fora do escopo aprovado e voltaria ao plano: mudar `conftest.py` (lista de chaves), `oracle_dba.py` ou criar grant.
