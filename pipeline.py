from dataclasses import dataclass, field
from typing import List, Optional

from analisador_semantico import AnalisadorSemantico, ErroSemantico
from ast_nodes import Programa
from lexer import ErroLexico, Lexer
from parser_java import ErroSintatico, Parser
from tokens import Token


@dataclass
class Resultado:
    lexer: Lexer
    tokens: List[Token]
    programa: Optional[Programa] = None
    erros_sintaticos: List[ErroSintatico] = field(default_factory=list)
    erros_semanticos: List[ErroSemantico] = field(default_factory=list)
    sintatica_executada: bool = False
    semantica_executada: bool = False

    @property
    def erros_lexicos(self) -> List[ErroLexico]:
        return self.lexer.erros

    @property
    def etapa_com_erro(self) -> Optional[str]:
        if self.erros_lexicos:
            return "léxica"
        if self.erros_sintaticos:
            return "sintática"
        if self.erros_semanticos:
            return "semântica"
        return None

    @property
    def sucesso(self) -> bool:
        return self.etapa_com_erro is None


def compilar(codigo: str) -> Resultado:
    lexer = Lexer(codigo)
    tokens = lexer.tokenizar()
    resultado = Resultado(lexer, tokens)
    if lexer.erros:
        return resultado

    parser = Parser(tokens)
    programa = parser.analisar()
    resultado.sintatica_executada = True
    resultado.erros_sintaticos = parser.erros
    if parser.erros:
        return resultado
    resultado.programa = programa

    analisador = AnalisadorSemantico(lexer.tabela)
    resultado.erros_semanticos = analisador.analisar(programa)
    resultado.semantica_executada = True
    return resultado
