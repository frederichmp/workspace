"""App de sonda do P1 do plano 1.11-b7: registra a Origin do handshake (H1), a retomada de sessão (H2)
e se o k confere com AGENTDBA_WEB_TOKEN (lançador). Grava só nomes de cabeçalho, a Origin e booleanos."""
import hmac
import json
import os
from pathlib import Path

import streamlit as st

saida = Path(__file__).with_name("sonda_registro.jsonl")
token = os.environ.get("AGENTDBA_WEB_TOKEN", "")
ks = st.query_params.get_all("k")
confere = len(ks) == 1 and bool(token) and hmac.compare_digest(ks[0].encode(), token.encode())
antes = bool(st.session_state.get("_b7_sonda_aut", False))
if confere:
    st.session_state["_b7_sonda_aut"] = True
h = st.context.headers
registro = {
    "origin": h.get("Origin"),
    "nomes_cabecalhos": sorted(h.keys()),
    "n_k": len(ks),
    "k_confere": confere,
    "autenticada_antes": antes,
    "token_presente": bool(token),
}
with saida.open("a", encoding="utf-8") as f:
    f.write(json.dumps(registro) + "\n")
st.write("ESTADO_AUT" if st.session_state.get("_b7_sonda_aut") else "ESTADO_NAO")
