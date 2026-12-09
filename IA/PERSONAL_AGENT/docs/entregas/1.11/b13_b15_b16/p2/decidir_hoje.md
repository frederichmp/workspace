# P2, B16: decisão do guarda atual (chamada direta a decidir; nada executado)

| Perfil | Ferramenta | Entrada | Decisão | Regra |
|---|---|---|---|---|
| verificador | Bash | `python -m pytest --version` | passa | - |
| verificador | Bash | `env -u ORACLE_SANDBOX python -m pytest -q tests/test_fiacao_b15.py` | passa | - |
| verificador | Bash | `pytest -q` | passa | - |
| verificador | Bash | `python -I tools/verificacao_padrao.py --tarefa t --base HEAD --esperado 1/0 --rotulo x` | passa | - |
| seguranca | Bash | `python -m pytest --version` | passa | - |
| seguranca | Bash | `python -m pytest -q tests/` | passa | - |
| seguranca | Bash | `python -I tools/verificacao_padrao.py --tarefa t --base HEAD --esperado 1/0 --rotulo x` | passa | - |
| seguranca | Bash | `grep -n "load_dotenv(" app.py` | BLOQUEADO | R2 |
| seguranca | Grep | `pattern=load_dotenv\( path=app.py` | passa | - |
| verificador | Bash | `grep -n "load_dotenv(" app.py` | BLOQUEADO | R2 |
| verificador | Grep | `pattern=load_dotenv\( path=app.py` | passa | - |
