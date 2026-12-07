# Inventário de callbacks e fragments do `app.py` (plano `1.11-b7`, emenda E1, E1.1)

> Sessão principal, claude-opus-5-5, em 2026-12-07, em `a3b62ad`. Só leitura, com busca por `on_click`, `on_change`, `on_submit`, `args=`, `kwargs=`, `st.fragment`, `experimental_fragment`, `@st.`, `st.dialog`, `st.form`, `st.cache*` e pelos widgets interativos no `app.py`. Também foi conferido se `src/` e `tools/` importam `streamlit`.

## Resultado

**[C] Nenhum callback e nenhum fragment.** O `app.py` não tem `on_click`, `on_change`, `on_submit`, `args`/`kwargs` de widget, `@st.fragment`, `st.experimental_fragment`, `st.dialog`, `st.form` nem `st.cache_*`. **[C]** Só o `app.py` importa o `streamlit`; nada em `src/` nem em `tools/`.

**Widgets interativos:** todos são tratados pelo valor de retorno, **no corpo do script**, depois do ponto da checagem.

| Linha | Widget | Caminho | Efeito |
|---|---|---|---|
| 796 | `st.button("🔄 Atualizar")` | barra lateral | rerun |
| 799 | `st.button("🗑️ Limpar Chat")` | barra lateral | limpa o histórico da sessão |
| 935 | `st.text_input(key="input_hitl_aprovador")` | HITL | valor lido no corpo |
| 941 | `st.button(key="btn_hitl_approve")` | **HITL** | chama `processar_decisao_hitl(aprovado=True, ...)` no corpo |
| 954 | `st.button(key="btn_hitl_abort")` | **HITL** | chama `processar_decisao_hitl(aprovado=False, ...)` no corpo |
| 965 | `st.chat_input` | **chat** | prompt tratado no corpo |

## Conclusão para o E1.2

- **[F] Não há callback nem fragment no caminho do HITL, das ferramentas ou do chat.** O E1.2 não dá PARE.
- **Valores de widget enviados pelo cliente:** uma sessão retomada pode mandar, no `rerun_script`, um `widget_states` com o botão do HITL marcado. O Streamlit grava esses valores no estado do widget antes do script, mas sem callback não executa nada. O efeito só acontece pelo `if st.button(...)` no corpo, que fica depois da checagem do topo. Se a checagem parar, nada roda.
  - O teste de regressão do ataque do P2' (E1.4) manda esse `widget_states` e confirma que `processar_decisao_hitl` não é chamada.
