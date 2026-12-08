# Provas no AppTest (Streamlit 1.67.0), scratchpad, sem tocar no repositório

Interpretador por caminho completo (L1), `-I`, sem ORACLE_SANDBOX nem STREAMLIT_*; cwd = pasta com o `.streamlit/config.toml` de cada caso.

## Redação por valor (app que levanta RuntimeError no topo)

```python
import streamlit as st
raise RuntimeError("Carga do .env falhou nesta subida (PermissionError); Corrija o .env e reinicie o processo.")
```

Saída (caminhos do scratchpad redigidos pela L57):

```
{"opcao": "full", "excecoes": [{"value": "Carga do .env falhou nesta subida (PermissionError); Corrija o .env e reinicie o processo.", "type": "RuntimeError", "trace": ["File \"<redigido L57>", line 2, in <module>\n   
 <- caso AUSENTE
{"opcao": "full", "excecoes": [{"value": "Carga do .env falhou nesta subida (PermissionError); Corrija o .env e reinicie o processo.", "type": "RuntimeError", "trace": ["File \"<redigido L57>", line 2, in <module>\n    ra
 <- caso full
{"opcao": "type", "excecoes": [{"value": "This app has encountered an error. The original error message is redacted to prevent data leaks. Full error details have been recorded in the logs (if you're on Streamlit Cloud, click on 'Manage app' in the lower right of your app).", "type": "RuntimeError", "trace": []}]}
 <- caso type
{"opcao": "none", "excecoes": [{"value": "This app has encountered an error. The original error message is redacted to prevent data leaks. Full error details have been recorded in the logs (if you're on Streamlit Cloud, click on 'Manage app' in the lower right of your app).", "type": "", "trace": []}]}
 <- caso none
```

## Ordem: st.error + st.stop antes do set_page_config

```python
import streamlit as st
if st.query_params.get("modo") == "para":
    st.error("recusada"); st.stop()
st.info("antes")
st.set_page_config(page_title="X", layout="wide")
st.success("depois")
```

```
{"para": {"exc": [], "err": ["recusada"], "info": [], "ok": []}, "segue": {"exc": [], "err": [], "info": ["antes"], "ok": ["depois"]}}
```
