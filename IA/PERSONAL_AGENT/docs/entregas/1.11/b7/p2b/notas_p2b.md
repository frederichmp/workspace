# P2'' do plano 1.11-b7: emenda E2' (checagem da entrada antes da carga do .env)

Feito pela sessão principal (claude-opus-5-5) em 2026-12-08, sobre `1d76cf8`. Decisões: C008, C009 e C010 (plano §9).

## O que mudou

- **`app.py`:**
  - os blocos `entrada-web` e `checagem-entrada-web` foram deslocados para antes do `# >>> carga-env`, logo depois dos imports de terceiros. O código ficou igual e só os comentários mudaram (`prova_deslocamento.txt`);
  - o carga-env ficou igual byte a byte (PARE1);
  - a ordem nova é: imports de terceiros, entrada-web, checagem, carga-env, `basicConfig`, imports do projeto, `set_page_config`.
- **`tests/test_fluxo_web.py`, asserção antiga trocada com autorização (C010, DEC1 "OPC_1 (Recomendado)", E2'.8):**
  - o `montar_web` ganhou `espera_carga`, por cena, com padrão True;
  - o teardown afirma nos dois ramos. Com True, `len(amb.cargas) >= 1`, com o texto de antes. Com False, `amb.cargas == []`.
- **`tests/test_entrada_web.py`:**
  - as 25 cenas de recusa passam `espera_carga=False`, e o `_parou` ganha `amb.cargas == []`;
  - 5 testes novos da E2' (D011, OBS4).
- **Harness, mudança declarada:**
  - **`tests/test_carga_env_entrada.py`:** `conexao_web` (`operador`, `hostil` ou `sem_k`) e o campo `erro_tela`;
  - **`tests/_entrada_web.py`:** `cabecalhos_hostis`.
- **`docs/plans/1.11-b7.md`:** §7 (E1.3) e §9.

## Provas

| Item | Resultado | Arquivo |
|---|---|---|
| Deslocamento puro | [C] | `prova_deslocamento.txt` |
| Os blocos não dependem do carga-env nem do `basicConfig` | [C]: só os/re/sys/threading/hmac/Path/st | `prova_dependencias.txt` |
| Prova viva (cópia, portas 8593 a 8596, lançador real, sem VPN nem MODELO) | [C]: a recusada recebe só a recusa, sem traceback no servidor e sem criar o `auditoria_oracle.log`; o operador vê a mensagem inteira | `viva/` |
| Controle negativo (app.py de `1d76cf8`) | 5/5 testes novos failed | `controle_negativo.txt` |
| Mutantes do `app.py` | m0 OK; 3/3 DETECTADA | `mut_app.md` |
| Mutante do E2'.9 (`espera_carga=False` na cena que autentica) | m0 OK; DETECTADA pelo teardown | `mut_e29.md` |
| C7 do `seguranca` | CONFORME | `conferencia_p2b.md` |
| Hash da fiação antes e depois da C7 | igual | `hash_fiacao_antes_c7.txt`, `hash_fiacao_depois_c7.txt` |
| Suíte inteira | 2134 passed, 32 skipped (baseline), 0 failed, 0 errors, 504,36 s | `pytest_p2b_final.txt` |
| Greps do PROCESSO §5 | iguais aos do P2', salvo o número de linha do `load_dotenv` no `app.py` | `greps.txt` |

**Regra de detecção do E2'.9, declarada:** o runner de cópia manual (L115) só aceitava DETECTADA com teste FAILED. Este mutante cai por ERROR no teardown, então a regra ganhou um ramo próprio. Ele vale só para mutação com `erro_esperado` no JSON e exige três condições:
- rc 1;
- "N error" no resumo;
- a mensagem exata do teardown na saída.

## ACH1 do C010: duração da suíte

- **A E2' não pesa [C].** Rodei a suíte inteira com `--durations=20` em duas cópias, em sequência, na mesma máquina: `1d76cf8` levou 489,63 s e o P2'' levou 490,32 s (`duracoes_ach1.txt`). Os 20 testes mais lentos são os mesmos nas duas, com tempos equivalentes: o `test_rag_offline` e o `[web]` do `test_carga_env_entrada`.
- **Falhas das cópias:** as duas tiveram as mesmas 8 falhas. São testes que dependem do repositório real (hash do `registry/`, arquivos de `db/` e guarda por caminho) e passam no repositório.
- **No repositório:** 504,36 s, 56% do teto de 900 s.
- **Os 648,52 s do D011 não se repetiram.** Como o código é o mesmo, o código não explica a diferença [C]. A causa provável é carga concorrente na máquina naquela hora [H].
- **Os 417,57 s do P2':** foi medição de outro dia. Hoje, o próprio `1d76cf8` leva cerca de 490 s, então a diferença é variação da máquina, não do código.

## Para o coordenador

- **O1 da C7 [I], para decisão:** a leitura do token agora vem antes do `load_dotenv(override=False)`.
  - Um `AGENTDBA_WEB_TOKEN` posto no `.env` entra no `os.environ` depois do `pop` e passa aos processos filhos.
  - Não autentica ninguém. O valor é estático e não é o do lançador, e o OPERACAO proíbe pôr o token no `.env`.
  - Fechar isso exige código do §2: um `pop` depois do carga-env, mais um teste em subprocesso.
- **O2 da C7 [I]:** a prova em subprocesso cobre a recusa com a carga falhando. A recusa com a carga sã fica coberta pela ordem estática e pelas 25 cenas.
- **Residual novo:** o `main_script_path` (plano §9).
- **Backlog:** B13.
