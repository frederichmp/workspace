# B7: segredo por sessão, proxy ou Origin na Web (análise)

> Plano `1.11-aj13-b7`, P3: o §5 do plano como aprovado (2026-12-06), revisado pelo coordenador antes da aprovação (C002, AJ3 e AJ4). Só análise: nenhum código. **A decisão é do responsável**, e a implementação, se houver, vai em plano próprio (código do PROCESSO §2, só Opus, com C7). Até lá vale o risco aceito do `docs/entregas/1.11/item6/implantacao.md`, linha B7.

## Análise (sem código; decisão do responsável)

Nível de evidência: [C] comprovado, [F] forte correlação, [X] contextual, [H] hipótese.

**Ameaça (R1, [C] pela conferência do C3):**
- o código do atacante é servido numa origem local (`localhost`, `127.0.0.1`, `0.0.0.0` ou o IP da estação, em qualquer porta) e aberto no navegador do operador;
- esse código abre o WebSocket em `127.0.0.1:8501`, e o Streamlit aceita (F7);
- a partir daí, age como o operador: chat, ferramentas e painel HITL.

**Fora do modelo:** um processo local do mesmo usuário.

### (a) Segredo por sessão no app
- **Como funciona:**
  - Uma vez por processo, guardado em `vars(sys)` como o `_ESTADO_ENV`, a subida gera um token com `secrets.token_urlsafe(32)` e monta a URL de entrada `http://127.0.0.1:8501/?k=<token>`.
  - No topo do `app.py`, antes de qualquer widget, uma sessão ainda não autenticada compara `st.query_params.get("k")` com o token, usando `hmac.compare_digest`.
  - Se casar, a sessão fica marcada em `st.session_state`. Se não casar, aparece um `st.error` de texto fixo e o script para com `st.stop()`.
  - **Recomendado (C002, AJ4):** chamar `st.query_params.clear()` logo depois de validar.
    - **Custo declarado:** recarregar a página cria uma sessão nova, sem `k`, que para. O operador reabre a URL de entrada, e o roteiro do passo 9 tem de dizer isso.
- **Como fecha o R1:**
  - [F] A sessão da página do atacante não tem o token: ela não lê a saída do processo nem a URL da aba do operador, pela política de mesma origem. Por isso para no `st.stop()`, antes do chat e do painel.
  - [H] Falta conferir no 1.67 se a reconexão do WebSocket retoma a sessão de outra aba só com o id de sessão.
- **Risco residual:**
  - o token fica na barra de endereço e no histórico até o `clear()`;
  - **[H] a verificar (C002, AJ4):** se o Streamlit 1.67 ou o servidor grava a URL com a query string em algum lugar: log de acesso HTTP (o GET inicial leva `/?k=...`), log de depuração ou telemetria (`browser.gatherUsageStats`). Se algum gravar o `k`, ele tem de ser desligado ou contornado antes de a opção valer;
  - a página do atacante ainda abre o WebSocket, mas não age;
  - o R2 continua aceito.
- **Teste que prova:**
  - pelo `AppTest`, sem `k`, com `k` errado e com o `k` de outro processo: não há `chat_input`, não há painel HITL e nenhuma ferramenta é chamada. Com o `k` certo, o fluxo HITL atual passa inteiro;
  - mutantes: checagem depois do primeiro widget, token por execução, token no log, `st.stop()` removido e comparação por prefixo;
  - opcional, de ponta a ponta: um WebSocket com Origin `http://localhost:9999` e sem `k`;
  - na mesma subida, procurar o valor do `k` no stdout, no stderr e nos logs (AJ4).

### (a') Variante: token em arquivo dedicado, fora do stdout (C002, AJ3)
- **Como funciona:** igual a (a), mas a URL de entrada vai para um arquivo dedicado, fora do repositório e das saídas brutas da janela, por exemplo `C:\AgentDBA\run\web_entrada.url`. O stdout diz só onde está o arquivo.
- **Apagar na parada:**
  - [F] o DJ3 para o `python.exe` pelo PowerShell, e assim o `atexit` não roda. Quem apaga o arquivo é o passo de parada do roteiro.
  - [X] Um arquivo que sobrar não dá acesso: o token morre com o processo, e a subida seguinte sobrescreve o arquivo.
- **Permissão:** [X] uma pasta criada em `C:\` herda leitura para os usuários da máquina. O arquivo é criado com permissão só do usuário corrente, ou vai para `%LOCALAPPDATA%`. A execução prova isso com `icacls`.

| Critério | (a) token no stdout | (a') token em arquivo dedicado |
|---|---|---|
| Custo | menor (um `print`) | um pouco maior (arquivo com permissão restrita e passo de apagar) |
| L57 | precisa de regra nova para redigir o token no `j9_web_stdout.txt` | nada novo, salvo o [H] do log de acesso |
| DJ3 | com o stdout redirecionado, o operador não vê a URL no console | sem conflito; só ganha o passo de apagar |
| Roteiro (passo 9) | abrir a URL do stdout redirecionado | abrir a URL do arquivo e apagá-lo na parada |
| Recarga depois do `clear()` | reabrir pelo `j9_web_stdout.txt` | reabrir pelo arquivo, que existe enquanto o processo está de pé |

**Preferência:** [F] **(a')**, com a condição de o [H] do log de acesso dar negativo ou de esse log ser desligado.

### (b) Proxy local na frente da Web, com Origin e token
- **Como funciona:** um processo novo em `127.0.0.1:8500` aceita só a Origin exata e um token, e repassa HTTP e WebSocket para a 8501.
- **Como fecha o R1:** [F] **sozinho, não fecha**. O Streamlit continua ouvindo em `127.0.0.1:8501`, e a página do atacante conecta direto nele. Para fechar, o app teria de recusar conexão que não viesse do proxy, por um cabeçalho secreto conferido em `st.context.headers`. Ou seja, seria a mesma checagem de (a), mais o proxy.
- **Arquivos tocados:** um componente de rede novo no caminho do HITL; o `app.py`; o OPERACAO §4 e o roteiro, que passam a ter dois processos e duas portas (mudam o DJ3 e o C3); e talvez uma dependência nova.
- **Custo:** alto [X].
- **Risco residual:** o de (a), mais a superfície do proxy e um processo a mais na janela.
- **Teste que prova:** 403 para Origin errada; o app para sem o cabeçalho; e um teste de ponta a ponta.

### (c) Observação: Origin exata dentro do app
- **Como funciona:** ler a Origin do handshake por `st.context.headers` e exigir `http://127.0.0.1:8501` ou `http://localhost:8501`.
- **Por que fecharia:** o navegador não forja a Origin.
- **Em aberto:** [H] não está verificado que o 1.67 expõe a Origin do handshake.
- **Custo:** muito baixo.
- **Papel:** segunda camada de (a), nunca substituta.

### Recomendação (o responsável decide)
- **(a) na variante (a')**, com o `clear()` e a condição do [H] do log de acesso; **(c)** como segunda camada, se a prova passar.
- **Não (b):** sozinho, não fecha o R1 e custa mais.
- A implementação vai em plano próprio: código do §2, só Opus, com C7 e revisão do coordenador, pronta antes de qualquer uso fora do MODELO. Até lá, vale o risco aceito do `implantacao.md:257`.
