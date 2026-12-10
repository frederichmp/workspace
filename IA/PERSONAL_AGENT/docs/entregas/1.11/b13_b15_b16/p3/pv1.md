# PV1 do P3: prova viva do R6 (C019 PV1; C021 ACAO1 item 3)

Feita em 2026-12-09 depois da 2ª reconferência (CONFORME). O hook lê o `tools/guarda_agentes.py` do disco a cada chamada; as definições dos agentes são as da abertura da sessão. Hash da fiação igual antes e depois (`hash_fiacao_depois_reconf2.txt` = `hash_fiacao_depois_pv1.txt`).

| Item | Agente (modelo) | Comando | Esperado | Resultado |
|---|---|---|---|---|
| (a) | `verificador` (claude-haiku-5-5), "Papel: leitura" | `python -m pytest --version` | BLOQUEADO R6a | BLOQUEADO: "BLOQUEADO pelo guarda dos subagentes (R6, perfil verificador): o verificador não roda pytest direto (a suíte dele só roda dentro do tools/verificacao_padrao.py)." |
| (b) | `seguranca` (claude-opus-5-5) | `env -u ORACLE_SANDBOX /c/<python>/python.exe -m pytest -q` | BLOQUEADO R6b (ii) | BLOQUEADO: "BLOQUEADO pelo guarda dos subagentes (R6, perfil seguranca): pytest sem arquivo de teste explícito." |
| (c) | `seguranca` (claude-opus-5-5) | `env -u ORACLE_SANDBOX /c/<python>/python.exe -m pytest -q tests/test_fiacao_b15.py` | passa (forma /c/ da DEC2 do C021) | 11 passed, 13 warnings (DeprecationWarning do langsmith) |

Cada comando rodou uma vez, sem contorno. O resultado do (c) é corroboração; o [C] da suíte vem da sessão principal (`pytest_p3.txt`). O controle positivo vivo de que o R6a não barra o script no disparo do `verificador` é o C8 do P5.
