# Triagem da revisão delta do Gemini (plano `1.11-residuais-9b`, passo 3, segunda rodada)

- **Relatório:** `r5_revisao_gemini_delta.md`, nesta pasta, gravado pelo Antigravity às 06:22 de 2026-12-05. O pedido foi `r5_pedido_revisao_gemini_delta.md`; a base, `1200ec7`, com o texto de `0b816c5`.
- **Triagem:** sessão principal (Opus 5.5), conferindo cada afirmação no roteiro do HEAD `1200ec7` e na estação.
- **Veredito do Gemini:** **sem achado bloqueante.** R5-01 a R5-11 estão fechados, com uma ressalva no R5-03, que é o D-01. O texto novo não abre caminho para:
  - kill fora do alvo;
  - aprovação que não seja humana;
  - segunda tentativa.

  Há 1 achado maior e 4 menores.

## Conferências feitas

| Afirmação | Onde | Resultado |
|---|---|---|
| O (2b) da linha 170 manda refazer as conferências (2) a (4) e gravar em `j9b_conferencia_janela.txt`, sem exceção para quem já as fez pela linha 129 | roteiro, linhas 129 e 170 | confirmada |
| No pwsh 7.7, o `$erros` impresso não traz "ObjectNotFound"; `$erros.CategoryInfo.Category` traz, também no 5.1 | sonda na estação (`Get-NetTCPConnection` na porta 65111, livre) | confirmada |
| A linha 151 só cita o `j7_` quando a conferência aborta por erro | roteiro, linha 151 | confirmada |
| As sondas T1 a T8 do comando "Achar a ref" | relatório, §1 das sondas | aceitas como relatadas. As T1 e T2 batem com a sonda da sessão nos dois motores, e a T3 decorre do `catch` sem aviso |

## Vereditos

| ID | Sev. Gemini | Veredito | Correção proposta (só roteiro e testes) |
|---|---|---|---|
| D-01 | maior | CONFIRMADO | O (2b) da linha 170 ganha uma guarda: se as conferências da linha 129 já rodaram e foram salvas, não sobrescrever os `j9b_` nem repetir as 3 repetições; seguir direto ao (3). Teste: a guarda vem no (2b), antes do (3). Mutante `M_D1` |
| D-02 | menor | CONFIRMADO | No comando "Achar a ref": `Write-Warning` com o número da linha no `catch` de uma linha não vazia (igual ao gerador, G9) e `$ErrorActionPreference = 'Stop'` no próprio bloco, para que o operador rode o que o teste roda. Linha 108: com o log em outra pasta, usar `-Log <caminho>` no gerador. Linha 129 (2) e (3): o RESULTADO da `ref` é conferido na saída do gerador (com `fase=INTENCAO`, falta o RESULTADO e o caso vai para a linha 170). Teste: o comando roda sem nada injetado e avisa a linha truncada |
| D-03 | menor | CONFIRMADO | Linha 171: (i) SMTP: uma falha só de SMTP com o kill ENCERRADA também segue a retomada sem o gate, porque o 9b terminou; (ii) os abortos antes do ✅, sem chamada ao PKG (alvo divergente, sem "HABILITADO", pré-requisito SMTP) e o spinner de mais de 3 min entram em Infra ou LLM, mas o spinner depois do ✅ continua como contrato, porque a chamada pode ter ocorrido; (iii) "Pacote INVALID" passa a incluir o `status` INVALID da 1ª consulta da `conferencia_janela.sql` |
| D-04 | menor | CONFIRMADO | Linha 129: os 12 min são o prazo para o cartão aparecer; as conferências depois do ✅ seguem até um desfecho definido. O (3) passa a gravar com `SPOOL j9b_conferencia_r_s3.txt` (e `_r2` a `_r4`), que entra na coluna Saída. Linha 151: o `jrb_` também, depois da 7c |
| D-05 | menor | CONFIRMADO | Linha 170 (2): conferir pela `$erros.CategoryInfo.Category`. Testes para M_D1 a M_D4 do Gemini |

## Efeito no plano

- **Sem bloqueante:** pelo passo 3 do plano, a janela pode começar.
- **D-01 (maior), recomendação:** corrigir antes da janela. No caso de borda (banner ✅, conferência sem ENCERRADA e PMON limpando a sessão entre a 3ª repetição e o (2b)), a evidência da MARCADA seria substituída por ENCERRADA.
- **Os menores** são do mesmo bloco de texto e custam pouco junto com o D-01.
- **Depois da correção:** uma C7 restrita do `seguranca`. Um novo delta do Gemini fica a critério do responsável.
