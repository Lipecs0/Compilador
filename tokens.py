from dataclasses import dataclass
from enum import Enum, auto
from typing import Optional

class TipoToken(Enum):
    PALAVRA_RESERVADA = auto()
    IDENTIFICADOR = auto()
    NUMERO_INTEIRO = auto()
    NUMERO_DECIMAL = auto()
    STRING = auto()
    CARACTERE = auto()
    LITERAL = auto()
    OPERADOR = auto()
    DELIMITADOR = auto()
    ERRO = auto()
    EOF = auto()

@dataclass(frozen=True)
class Token:
    tipo: TipoToken
    lexema: str
    linha: int
    coluna: int
    indice_simbolo: Optional[int] = None

    def __str__(self) -> str:
        if self.tipo == TipoToken.IDENTIFICADOR and self.indice_simbolo is not None:
            texto = str(self.indice_simbolo)
        else:
            texto = self.lexema
        return f"{self.linha:>4}:{self.coluna:<4} {self.tipo.name:<18} {texto}"
    
PALAVRAS_RESERVADAS = {
    "abstract", "assert", "boolean", "break", "byte", "case", "catch", "char",
    "class", "const", "continue", "default", "do", "double", "else", "enum",
    "extends", "final", "finally", "float", "for", "goto", "if", "implements",
    "import", "instanceof", "int", "interface", "long", "native", "new",
    "package", "private", "protected", "public", "return", "short", "static",
    "strictfp", "super", "switch", "synchronized", "this", "throw", "throws",
    "transient", "try", "void", "volatile", "while",
}

LITERAIS = {"true", "false", "null"}

OPERADORES = sorted([
    ">>>=", "<<=", ">>=", ">>>", "->", "::", "++", "--", "&&", "||", "==",
    "!=", "<=", ">=", "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", "<<",
    ">>", "+", "-", "*", "/", "%", "=", "<", ">", "!", "~", "?", ":", "&",
    "|", "^",
], key=len, reverse=True)

DELIMITADORES = set("(){}[];,.@")
