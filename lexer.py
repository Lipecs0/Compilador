import re
from dataclasses import dataclass
from typing import List, Optional

from tabela_simbolos import TabelaSimbolos
from tokens import (DELIMITADORES, LITERAIS, OPERADORES, PALAVRAS_RESERVADAS, Token, TipoToken)

RE_HEX = re.compile(r"0[xX][0-9a-fA-F_]+[lL]?")
RE_BIN = re.compile(r"0[bB][01_]+[lL]?")
RE_DECIMAL = re.compile(
    r"(\d[\d_]*\.\d*|\.\d[\d_]*)([eE][+-]?\d+)?[fFdD]?"
    r"|\d[\d_]*[eE][+-]?\d+[fFdD]?"
    r"|\d[\d_]*[fFdD]"
)
RE_INTEIRO = re.compile(r"\d[\d_]*[lL]?")
RE_CHAR = re.compile(r"'(\\u[0-9a-fA-F]{4}|\\[btnfr\"'\\0-7]|[^\\'\n])'")

TIPOS_PRIMITIVOS = {"int", "double", "float", "long", "short", "byte", "char", "boolean", "void"}

@dataclass
class ErroLexico:
    mensagem: str
    linha: int
    coluna: int

    def __str__(self) -> str:
        return f"Erro léxico [{self.linha}:{self.coluna}]: {self.mensagem}"


class Lexer:
    def __init__(self, codigo: str) -> None:
        self.src = codigo
        self.pos = 0
        self.linha = 1
        self.coluna = 1
        self.tokens: List[Token] = []
        self.erros: List[ErroLexico] = []
        self.tabela = TabelaSimbolos()

    def _atual(self, deslocamento: int = 0) -> str:
        i = self.pos + deslocamento
        return self.src[i] if i < len(self.src) else ""

    def _avancar(self) -> str:
        c = self.src[self.pos]
        self.pos += 1
        if c == "\n":
            self.linha += 1
            self.coluna = 1
        else:
            self.coluna += 1
        return c

    def _avancar_n(self, n: int) -> None:
        for _ in range(n):
            self._avancar()

    def _add(self, tipo: TipoToken, lexema: str, linha: int, col: int) -> None:
        self.tokens.append(Token(tipo, lexema, linha, col))

    def _erro(self, msg: str, lexema: str, linha: int, col: int) -> None:
        self.erros.append(ErroLexico(msg, linha, col))
        self._add(TipoToken.ERRO, lexema, linha, col)


    def tokenizar(self) -> List[Token]:
        while self.pos < len(self.src):
            c = self._atual()

            if c.isspace():
                self._avancar()
            elif c == "/" and self._atual(1) == "/":
                self._comentario_linha()
            elif c == "/" and self._atual(1) == "*":
                self._comentario_bloco()
            elif c.isalpha() or c in "_$":
                self._identificador()
            elif c.isdigit() or (c == "." and self._atual(1).isdigit()):
                self._numero()
            elif c == '"':
                self._string()
            elif c == "'":
                self._caractere()
            else:
                self._simbolo()
        self._add(TipoToken.EOF, "", self.linha, self.coluna)
        return self.tokens

    def _comentario_linha(self) -> None:
        while self.pos < len(self.src) and self._atual() != "\n":
            self._avancar()

    def _comentario_bloco(self) -> None:
        linha, col = self.linha, self.coluna
        self._avancar_n(2)
        while self.pos < len(self.src):
            if self._atual() == "*" and self._atual(1) == "/":
                self._avancar_n(2)
                return
            self._avancar()
        self._erro("comentario de bloco não fechado", "/*", linha, col)


    def _identificador(self) -> None:
        linha, col, ini = self.linha, self.coluna, self.pos
        while self._atual() != "" and (self._atual().isalnum()
                                       or self._atual() in "_$"):
            self._avancar()
        lexema = self.src[ini:self.pos]

        if lexema in PALAVRAS_RESERVADAS:
            self._add(TipoToken.PALAVRA_RESERVADA, lexema, linha, col)
        elif lexema in LITERAIS:
            self._add(TipoToken.LITERAL, lexema, linha, col)
        else:
            tipo_decl = self._tipo_declarado_anterior()
            indice = self.tabela.registrar(lexema, linha, col, tipo_decl)
            self.tokens.append(
                Token(TipoToken.IDENTIFICADOR, lexema, linha, col, indice))

    def _tipo_declarado_anterior(self) -> Optional[str]:
        if not self.tokens:
            return None
        ant = self.tokens[-1]
        if ant.tipo == TipoToken.PALAVRA_RESERVADA and (
                ant.lexema in TIPOS_PRIMITIVOS
                or ant.lexema in ("class", "interface", "enum")):
            return ant.lexema
        if ant.tipo == TipoToken.IDENTIFICADOR and ant.lexema[0].isupper():
            return ant.lexema
        return None

    def _numero(self) -> None:
        linha, col = self.linha, self.coluna
        resto = self.src[self.pos:]

        if (m := RE_HEX.match(resto)) or (m := RE_BIN.match(resto)):
            tipo = TipoToken.NUMERO_INTEIRO
        elif m := RE_DECIMAL.match(resto):
            tipo = TipoToken.NUMERO_DECIMAL
        elif m := RE_INTEIRO.match(resto):
            tipo = TipoToken.NUMERO_INTEIRO
        else:  # inalcançável na prática, mas por segurança
            self._erro("número inválido", self._atual(), linha, col)
            self._avancar()
            return

        self._avancar_n(len(m.group()))

        if self._atual().isalnum() or self._atual() == "_":
            ini = self.pos - len(m.group())
            while self._atual().isalnum() or self._atual() == "_":
                self._avancar()
            lexema = self.src[ini:self.pos]
            self._erro(f"número malformado '{lexema}'", lexema, linha, col)
            return

        self._add(tipo, m.group(), linha, col)

    def _string(self) -> None:
        linha, col, ini = self.linha, self.coluna, self.pos
        self._avancar()
        while True:
            c = self._atual()
            if c == "" or c == "\n":
                lexema = self.src[ini:self.pos]
                self._erro("string não fechada", lexema, linha, col)
                return
            if c == "\\":
                self._avancar()
                if self._atual() not in ("", "\n"):
                    self._avancar()
                continue
            self._avancar()
            if c == '"':
                self._add(TipoToken.STRING, self.src[ini:self.pos], linha, col)
                return

    def _caractere(self) -> None:
        linha, col = self.linha, self.coluna
        m = RE_CHAR.match(self.src, self.pos)
        if m:
            self._avancar_n(len(m.group()))
            self._add(TipoToken.CARACTERE, m.group(), linha, col)
            return
        ini = self.pos
        self._avancar()
        while self._atual() not in ("", "\n", "'"):
            self._avancar()
        if self._atual() == "'":
            self._avancar()
        lexema = self.src[ini:self.pos]
        self._erro(f"literal de caractere inválido {lexema}", lexema, linha, col)

    def _simbolo(self) -> None:
        linha, col = self.linha, self.coluna
        for op in OPERADORES:
           if self.src.startswith(op, self.pos):
                self._avancar_n(len(op))
                self._add(TipoToken.OPERADOR, op, linha, col)
                return
        c = self._atual()
        if c in DELIMITADORES:
            self._avancar()
            self._add(TipoToken.DELIMITADOR, c, linha, col)
            return
        self._avancar()
        self._erro(f"caractere inválido '{c}'", c, linha, col)
