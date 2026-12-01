"""
Compara dois scripts SQL pela sequência de tokens, sem comentários e sem espaços.

Plano docs/plans/1.11-sqlv2-revisao-parte-c.md, K1 (base da prova do A4/D8 e do PASSO 1, S2).
Somente leitura: lê os dois arquivos e imprime o resultado. Não conecta a banco nem grava arquivo.

O que some: espaços entre tokens e comentários `--` até o fim da linha e `/* */`.
O que fica exato (caixa e espaços internos preservados):
- literais `'...'`, inclusive `''`;
- identificadores entre aspas duplas;
- linhas que começam por `PROMPT`/`PRO`/`REM`/`REMARK` (C7: uma linha `rem := 1;` dentro de PL/SQL não
  pode sumir; tratar a linha inteira como lexema exato dá, no máximo, falso alarme);
- dicas de otimizador `/*+ ... */` e `--+ ...`.

Falha fechada (código 2):
- arquivo que não é UTF-8;
- literal, identificador ou comentário de bloco sem fechamento;
- literal com prefixo `q'`/`Q'`/`nq'`/`NQ'` (não suportado);
- `--blocos-pkg` sem nenhum bloco de pacote;
- `--metadata` com dono diferente de OPS_OWNER.

Limite declarado: a estrutura de linhas do SQL*Plus não é comparada. `END; /` na mesma linha, linha em branco
dentro de um comando e quebras de linha diferentes dão IGUAIS, embora mudem a execução no SQL*Plus. Para isso
vale a conferência linha a linha do diff.

Uso:
  python -I tools/comparar_sql_tokens.py [--blocos-pkg] [--metadata] <a.sql> <b.sql>

  --blocos-pkg  compara só os blocos CREATE OR REPLACE [EDITIONABLE] PACKAGE [BODY] <nome> ... END <nome>;
  --metadata    (exige --blocos-pkg) normaliza só o cabeçalho que o DBMS_METADATA reescreve: tira
                EDITIONABLE/NONEDITIONABLE e o dono, que tem de ser OPS_OWNER (senão, ERRO), e põe o nome na
                forma canônica do Oracle (sem aspas: maiúsculas; com aspas: exato). O resto do bloco é exato.

Código de saída: 0 iguais, 1 diferentes, 2 erro.
"""
import argparse
import sys
from pathlib import Path
from typing import List, Tuple

IGUAIS, DIFERENTES, ERRO = 0, 1, 2

# Token: (tipo, texto). Tipos: "palavra", "literal", "ident", "linha_sqlplus", "dica", "simbolo"; no cabeçalho
# normalizado pelo --metadata, também "nome".
Token = Tuple[str, str]

_CARACTERES_PALAVRA = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_$#")


class ErroSql(Exception):
    """Entrada que a ferramenta não sabe comparar com segurança (falha fechada)."""


def _primeira_palavra(linha: str) -> str:
    partes = linha.strip().split(None, 1)
    return partes[0].upper() if partes else ""


def tokens_sql(texto: str) -> List[Token]:
    """Sequência de tokens do texto SQL/SQL*Plus, sem comentários e sem espaços."""
    texto = texto.replace("\r\n", "\n")
    tokens: List[Token] = []
    i, n = 0, len(texto)
    inicio_de_linha = True
    while i < n:
        if inicio_de_linha:
            fim_linha = texto.find("\n", i)
            fim_linha = n if fim_linha < 0 else fim_linha
            linha = texto[i:fim_linha]
            primeira = _primeira_palavra(linha)
            if primeira in ("PROMPT", "PRO", "REM", "REMARK"):
                tokens.append(("linha_sqlplus", linha.strip()))
                i = fim_linha
                inicio_de_linha = False
                continue
            inicio_de_linha = False
        c = texto[i]
        prox = texto[i + 1] if i + 1 < n else ""
        if c == "\n":
            inicio_de_linha = True
            i += 1
        elif c.isspace():
            i += 1
        elif c == "-" and prox == "-":
            fim = texto.find("\n", i)
            fim = n if fim < 0 else fim
            if texto.startswith("--+", i):
                tokens.append(("dica", texto[i:fim].rstrip()))
            i = fim
        elif c == "/" and prox == "*":
            fim = texto.find("*/", i + 2)
            if fim < 0:
                raise ErroSql(f"comentário de bloco sem fechamento (posição {i})")
            if texto.startswith("/*+", i):
                tokens.append(("dica", texto[i:fim + 2]))
            i = fim + 2
        elif c == "'":
            j = i + 1
            while True:
                fim = texto.find("'", j)
                if fim < 0:
                    raise ErroSql(f"literal sem fechamento (posição {i})")
                if texto[fim + 1:fim + 2] == "'":
                    j = fim + 2
                    continue
                break
            tokens.append(("literal", texto[i:fim + 1]))
            i = fim + 1
        elif c == '"':
            fim = texto.find('"', i + 1)
            if fim < 0:
                raise ErroSql(f"identificador entre aspas sem fechamento (posição {i})")
            tokens.append(("ident", texto[i:fim + 1]))
            i = fim + 1
        elif c in _CARACTERES_PALAVRA:
            j = i
            while j < n and texto[j] in _CARACTERES_PALAVRA:
                j += 1
            if texto[i:j].upper() in ("Q", "NQ") and texto[j:j + 1] == "'":
                raise ErroSql(f"literal {texto[i:j]}'...' não suportado (posição {i})")
            tokens.append(("palavra", texto[i:j]))
            i = j
        else:
            tokens.append(("simbolo", c))
            i += 1
    return tokens


def _e_palavra(tok: Token, *valores: str) -> bool:
    return tok[0] == "palavra" and tok[1].upper() in valores


def _nome_simples(tok: Token) -> str:
    """Nome de objeto de um token palavra ou ident, em minúsculas (aspas removidas)."""
    return tok[1].strip('"').lower() if tok[0] in ("palavra", "ident") else ""


def _nome_canonico(tok: Token) -> str:
    """Nome como o Oracle o guarda: sem aspas, em maiúsculas; entre aspas, exato (C7, P5b)."""
    return tok[1][1:-1] if tok[0] == "ident" else tok[1].upper()


def _ler_nome(tokens: List[Token], k: int) -> Tuple[Token, Token, int]:
    """Lê nome, OWNER.nome ou "OWNER"."NOME" a partir de k; devolve (dono ou ("", ""), nome, índice seguinte)."""
    if k >= len(tokens) or tokens[k][0] not in ("palavra", "ident"):
        raise ErroSql("cabeçalho de pacote sem nome")
    dono, nome, k = ("", ""), tokens[k], k + 1
    if k + 1 < len(tokens) and tokens[k] == ("simbolo", ".") and tokens[k + 1][0] in ("palavra", "ident"):
        dono, nome, k = nome, tokens[k + 1], k + 2
    return dono, nome, k


def blocos_pkg(tokens: List[Token], metadata: bool = False) -> List[List[Token]]:
    """Blocos CREATE OR REPLACE [EDITIONABLE|NONEDITIONABLE] PACKAGE [BODY] <nome> ... END <nome>; na ordem.

    Com metadata=True, o cabeçalho vira (CREATE, OR, REPLACE, PACKAGE, [BODY], <nome canônico>), e um dono
    diferente de OPS_OWNER é ERRO; sem ela, o cabeçalho fica como no arquivo. O corpo nunca é normalizado."""
    blocos: List[List[Token]] = []
    k = 0
    while k < len(tokens):
        if not (_e_palavra(tokens[k], "CREATE") and k + 2 < len(tokens)
                and _e_palavra(tokens[k + 1], "OR") and _e_palavra(tokens[k + 2], "REPLACE")):
            k += 1
            continue
        j = k + 3
        editionable = j < len(tokens) and _e_palavra(tokens[j], "EDITIONABLE", "NONEDITIONABLE")
        if editionable:
            j += 1
        if not (j < len(tokens) and _e_palavra(tokens[j], "PACKAGE")):
            k += 1
            continue
        j += 1
        body = j < len(tokens) and _e_palavra(tokens[j], "BODY")
        if body:
            j += 1
        dono_tok, nome_tok, corpo_ini = _ler_nome(tokens, j)
        nome = _nome_simples(nome_tok)
        fim = None
        m = corpo_ini
        while m + 2 < len(tokens):
            if (_e_palavra(tokens[m], "END") and _nome_simples(tokens[m + 1]) == nome
                    and tokens[m + 2] == ("simbolo", ";")):
                fim = m + 3
                break
            m += 1
        if fim is None:
            raise ErroSql(f"pacote {nome} sem END {nome};")
        if metadata:
            if dono_tok != ("", "") and _nome_canonico(dono_tok) != "OPS_OWNER":
                raise ErroSql(f"--metadata: dono {dono_tok[1]} diferente de OPS_OWNER")
            cabecalho = [("palavra", "CREATE"), ("palavra", "OR"), ("palavra", "REPLACE"), ("palavra", "PACKAGE")]
            if body:
                cabecalho.append(("palavra", "BODY"))
            cabecalho.append(("nome", _nome_canonico(nome_tok)))
        else:
            cabecalho = tokens[k:corpo_ini]
        blocos.append(cabecalho + tokens[corpo_ini:fim])
        k = fim
    return blocos


def _plano(blocos: List[List[Token]]) -> List[Token]:
    saida: List[Token] = []
    for n, bloco in enumerate(blocos):
        saida.append(("bloco", str(n)))
        saida.extend(bloco)
    return saida


def primeira_diferenca(a: List[Token], b: List[Token]) -> int:
    """Índice do primeiro token diferente; -1 se as sequências forem iguais."""
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return i
    return -1 if len(a) == len(b) else min(len(a), len(b))


def ler_sql(caminho: Path) -> str:
    try:
        return caminho.read_bytes().decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ErroSql(f"{caminho.name}: não é UTF-8 ({exc.reason}, byte {exc.start})") from None


def sequencia(texto: str, blocos: bool, metadata: bool) -> List[Token]:
    toks = tokens_sql(texto)
    if not blocos:
        return toks
    bl = blocos_pkg(toks, metadata=metadata)
    if not bl:
        raise ErroSql("nenhum bloco CREATE OR REPLACE PACKAGE encontrado")
    return _plano(bl)


def _trecho(toks: List[Token], i: int) -> str:
    return " ".join(t[1] for t in toks[max(0, i - 6):i + 6])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Compara dois SQL por tokens, sem comentários e sem espaços.")
    ap.add_argument("--blocos-pkg", action="store_true", help="compara só os blocos de pacote")
    ap.add_argument("--metadata", action="store_true", help="normaliza o cabeçalho do DBMS_METADATA (exige --blocos-pkg)")
    ap.add_argument("a")
    ap.add_argument("b")
    args = ap.parse_args(argv)
    if args.metadata and not args.blocos_pkg:
        print("ERRO: --metadata exige --blocos-pkg")
        return ERRO
    try:
        seq_a = sequencia(ler_sql(Path(args.a)), args.blocos_pkg, args.metadata)
        seq_b = sequencia(ler_sql(Path(args.b)), args.blocos_pkg, args.metadata)
    except (ErroSql, OSError) as exc:
        print(f"ERRO: {exc}")
        return ERRO
    i = primeira_diferenca(seq_a, seq_b)
    modo = ("blocos de pacote" + (", cabeçalho DBMS_METADATA normalizado" if args.metadata else "")) if args.blocos_pkg else "arquivo inteiro"
    if i < 0:
        print(f"IGUAIS ({modo}): {len(seq_a)} lexemas")
        return IGUAIS
    print(f"DIFERENTES ({modo}): {len(seq_a)} x {len(seq_b)} lexemas; primeira diferença no lexema {i}")
    print(f"  a: {_trecho(seq_a, i)}")
    print(f"  b: {_trecho(seq_b, i)}")
    return DIFERENTES


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except BaseException as exc:  # falha fechada: qualquer erro inesperado vira código 2
        print(f"ERRO inesperado: {type(exc).__name__}")
        sys.exit(ERRO)
