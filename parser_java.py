from typing import Callable, List, Optional, Tuple

from ast_nodes import (AcessoMembro, Atribuicao, Bloco, Chamada, Classe,
                       Declaracao, ExpressaoBinaria, ExpressaoComando, For,
                       Identificador, If, Indice, Literal, Metodo, No, Numero,
                       Parametro, Programa, Return, Unario, While)
from tokens import Token, TipoToken

TIPOS_PRIMITIVOS = {"int", "long", "float", "double", "char", "boolean",
                    "byte", "short"}
MODIFICADORES = {"public", "private", "protected", "static", "final", "abstract"}
OPERADORES_ATRIBUICAO = {"=", "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=",
                         "<<=", ">>=", ">>>="}
OPERADORES_UNARIOS = {"!", "-", "+", "++", "--"}

NIVEIS_BINARIOS = [
    {"||"},
    {"&&"},
    {"==", "!="},
    {"<", ">", "<=", ">="},
    {"+", "-"},
    {"*", "/", "%"},
]


class ErroSintatico(Exception):
    def __init__(self, mensagem: str, token: Token) -> None:
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.token = token

    def __str__(self) -> str:
        return (f"Erro sintático [{self.token.linha}:{self.token.coluna}]: "
                f"{self.mensagem}")


class Parser:
    def __init__(self, tokens: List[Token]) -> None:
        self.tokens = tokens
        self.pos = 0
        self.erros: List[ErroSintatico] = []

    def _atual(self) -> Token:
        return self.tokens[self.pos]

    def _espiar(self, k: int = 1) -> Token:
        """Olha k tokens à frente sem consumir (lookahead)."""
        return self.tokens[min(self.pos + k, len(self.tokens) - 1)]

    def _avancar(self) -> Token:
        token = self.tokens[self.pos]
        if token.tipo != TipoToken.EOF:
            self.pos += 1
        return token

    @staticmethod
    def _eh(token: Token, tipo: TipoToken, lexema: Optional[str] = None) -> bool:
        return token.tipo == tipo and (lexema is None or token.lexema == lexema)

    def _casa(self, tipo: TipoToken, lexema: Optional[str] = None) -> bool:
        return self._eh(self._atual(), tipo, lexema)

    def _consumir(self, tipo: TipoToken, lexema: Optional[str],
                  esperado: str) -> Token:
        if self._casa(tipo, lexema):
            return self._avancar()
        raise ErroSintatico(
            f"esperado {esperado}, encontrado {self._descrever(self._atual())}",
            self._atual())

    @staticmethod
    def _descrever(token: Token) -> str:
        return "fim do arquivo" if token.tipo == TipoToken.EOF else f"'{token.lexema}'"

    def _sincronizar_comando(self) -> None:

        while self._atual().tipo != TipoToken.EOF:
            if self._casa(TipoToken.DELIMITADOR, ";"):
                self._avancar()
                return
            if self._casa(TipoToken.DELIMITADOR, "{") or self._casa(TipoToken.DELIMITADOR, "}"):
                return
            self._avancar()

    def _sincronizar_membro(self) -> None:

        while self._atual().tipo != TipoToken.EOF:
            if self._casa(TipoToken.DELIMITADOR, ";"):
                self._avancar()
                return
            if self._casa(TipoToken.DELIMITADOR, "}"):
                return
            if self._casa(TipoToken.DELIMITADOR, "{"):
                self._pular_bloco()
                return
            self._avancar()

    def _pular_bloco(self) -> None:
        profundidade = 0
        while self._atual().tipo != TipoToken.EOF:
            t = self._avancar()
            if self._eh(t, TipoToken.DELIMITADOR, "{"):
                profundidade += 1
            elif self._eh(t, TipoToken.DELIMITADOR, "}"):
                profundidade -= 1
                if profundidade == 0:
                    return

    def _registrar_erro(self, erro: ErroSintatico, pos_antes: int,
                        sincronizar: Callable[[], None]) -> None:
        self.erros.append(erro)
        sincronizar()
        if self.pos == pos_antes:
            self._avancar()


    def analisar(self) -> Programa:

        itens: List[No] = []
        while self._atual().tipo != TipoToken.EOF:
            pos_antes = self.pos
            try:
                itens.append(self._classe() if self._inicio_de_classe()
                             else self._comando())
            except ErroSintatico as erro:
                self._registrar_erro(erro, pos_antes, self._sincronizar_comando)
        return Programa(itens)

    def _modificadores(self) -> List[str]:
        mods: List[str] = []
        while (self._atual().tipo == TipoToken.PALAVRA_RESERVADA
               and self._atual().lexema in MODIFICADORES):
            mods.append(self._avancar().lexema)
        return mods

    def _inicio_de_classe(self) -> bool:
        k = 0
        while (self._espiar(k).tipo == TipoToken.PALAVRA_RESERVADA
               and self._espiar(k).lexema in MODIFICADORES):
            k += 1
        return self._eh(self._espiar(k), TipoToken.PALAVRA_RESERVADA, "class")

    def _classe(self) -> Classe:
        mods = self._modificadores()
        self._consumir(TipoToken.PALAVRA_RESERVADA, "class", "'class'")
        nome = self._consumir(TipoToken.IDENTIFICADOR, None, "identificador")
        self._consumir(TipoToken.DELIMITADOR, "{", "'{'")
        membros: List[No] = []
        while not self._casa(TipoToken.DELIMITADOR, "}") and self._atual().tipo != TipoToken.EOF:
            pos_antes = self.pos
            try:
                membros.append(self._membro())
            except ErroSintatico as erro:
                self._registrar_erro(erro, pos_antes, self._sincronizar_membro)
        self._consumir(TipoToken.DELIMITADOR, "}", "'}'")
        return Classe(mods, Identificador(nome.lexema, nome.linha, nome.coluna), membros)

    def _membro(self) -> No:

        mods = self._modificadores()
        if self._casa(TipoToken.PALAVRA_RESERVADA, "void"):
            tok = self._avancar()
            tipo = "void"
        else:
            tipo, tok = self._tipo()
        nome = self._consumir(TipoToken.IDENTIFICADOR, None, "identificador")
        ident = Identificador(nome.lexema, nome.linha, nome.coluna)

        if self._casa(TipoToken.DELIMITADOR, "("):
            parametros = self._parametros()
            corpo = self._bloco()
            return Metodo(mods, tipo, ident, parametros, corpo, tok.linha, tok.coluna)

        valor = None
        if self._casa(TipoToken.OPERADOR, "="):
            self._avancar()
            valor = self._expressao()
        self._consumir(TipoToken.DELIMITADOR, ";", "';'")
        return Declaracao(tipo, ident, valor, mods, tok.linha, tok.coluna)

    def _parametros(self) -> List[Parametro]:
        self._consumir(TipoToken.DELIMITADOR, "(", "'('")
        params: List[Parametro] = []
        if not self._casa(TipoToken.DELIMITADOR, ")"):
            while True:
                tipo, tok = self._tipo()
                nome = self._consumir(TipoToken.IDENTIFICADOR, None, "identificador")
                params.append(Parametro(
                    tipo, Identificador(nome.lexema, nome.linha, nome.coluna),
                    tok.linha, tok.coluna))
                if self._casa(TipoToken.DELIMITADOR, ","):
                    self._avancar()
                    continue
                break
        self._consumir(TipoToken.DELIMITADOR, ")", "')'")
        return params

    def _tipo(self) -> Tuple[str, Token]:
        t = self._atual()
        eh_primitivo = (t.tipo == TipoToken.PALAVRA_RESERVADA
                        and t.lexema in TIPOS_PRIMITIVOS)
        if not (eh_primitivo or t.tipo == TipoToken.IDENTIFICADOR):
            raise ErroSintatico(f"esperado tipo, encontrado {self._descrever(t)}", t)
        self._avancar()
        nome = t.lexema
        while (self._casa(TipoToken.DELIMITADOR, "[")
               and self._eh(self._espiar(1), TipoToken.DELIMITADOR, "]")):
            self._avancar()
            self._avancar()
            nome += "[]"
        return nome, t

    def _inicio_declaracao(self) -> bool:

        t = self._atual()
        if t.tipo == TipoToken.PALAVRA_RESERVADA and t.lexema in TIPOS_PRIMITIVOS:
            return True
        if t.tipo != TipoToken.IDENTIFICADOR:
            return False
        t1 = self._espiar(1)
        if t1.tipo == TipoToken.IDENTIFICADOR:
            return True
        return (self._eh(t1, TipoToken.DELIMITADOR, "[")
                and self._eh(self._espiar(2), TipoToken.DELIMITADOR, "]"))

    def _comando(self) -> No:

        t = self._atual()
        if self._eh(t, TipoToken.DELIMITADOR, "{"):
            return self._bloco()
        if t.tipo == TipoToken.PALAVRA_RESERVADA:
            if t.lexema == "if":
                return self._if()
            if t.lexema == "while":
                return self._while()
            if t.lexema == "for":
                return self._for()
            if t.lexema == "return":
                return self._return()
        if self._inicio_declaracao():
            return self._declaracao()
        return self._comando_expressao()

    def _bloco(self) -> Bloco:

        self._consumir(TipoToken.DELIMITADOR, "{", "'{'")
        comandos: List[No] = []
        while not self._casa(TipoToken.DELIMITADOR, "}") and self._atual().tipo != TipoToken.EOF:
            pos_antes = self.pos
            try:
                comandos.append(self._comando())
            except ErroSintatico as erro:
                self._registrar_erro(erro, pos_antes, self._sincronizar_comando)
        self._consumir(TipoToken.DELIMITADOR, "}", "'}'")
        return Bloco(comandos)

    def _declaracao_sem_ponto_e_virgula(self) -> Declaracao:
        tipo, tok = self._tipo()
        ident = self._consumir(TipoToken.IDENTIFICADOR, None, "identificador")
        valor = None
        if self._casa(TipoToken.OPERADOR, "="):
            self._avancar()
            valor = self._expressao()
        return Declaracao(tipo, Identificador(ident.lexema, ident.linha, ident.coluna),
                          valor, [], tok.linha, tok.coluna)

    def _declaracao(self) -> Declaracao:
        declaracao = self._declaracao_sem_ponto_e_virgula()
        self._consumir(TipoToken.DELIMITADOR, ";", "';'")
        return declaracao

    def _if(self) -> If:
        self._avancar()
        self._consumir(TipoToken.DELIMITADOR, "(", "'('")
        condicao = self._expressao()
        self._consumir(TipoToken.DELIMITADOR, ")", "')'")
        entao = self._comando()
        senao = None
        if self._casa(TipoToken.PALAVRA_RESERVADA, "else"):
            self._avancar()
            senao = self._comando()
        return If(condicao, entao, senao)

    def _while(self) -> While:

        self._avancar()
        self._consumir(TipoToken.DELIMITADOR, "(", "'('")
        condicao = self._expressao()
        self._consumir(TipoToken.DELIMITADOR, ")", "')'")
        return While(condicao, self._comando())

    def _for(self) -> For:

        self._avancar()
        self._consumir(TipoToken.DELIMITADOR, "(", "'('")
        init = None
        if not self._casa(TipoToken.DELIMITADOR, ";"):
            init = (self._declaracao_sem_ponto_e_virgula()
                    if self._inicio_declaracao() else self._expressao())
        self._consumir(TipoToken.DELIMITADOR, ";", "';'")
        condicao = None
        if not self._casa(TipoToken.DELIMITADOR, ";"):
            condicao = self._expressao()
        self._consumir(TipoToken.DELIMITADOR, ";", "';'")
        passo = None
        if not self._casa(TipoToken.DELIMITADOR, ")"):
            passo = self._expressao()
        self._consumir(TipoToken.DELIMITADOR, ")", "')'")
        return For(init, condicao, passo, self._comando())

    def _return(self) -> Return:

        self._avancar()
        valor = None
        if not self._casa(TipoToken.DELIMITADOR, ";"):
            valor = self._expressao()
        self._consumir(TipoToken.DELIMITADOR, ";", "';'")
        return Return(valor)

    def _comando_expressao(self) -> No:

        inicio = self._atual()
        expr = self._expressao()
        if isinstance(expr, Identificador):
            # ex.: 'x 5;'  ou  'x;'  -> faltou o '=' da atribuição
            raise ErroSintatico(
                f"esperado '=', encontrado {self._descrever(self._atual())}",
                self._atual())
        valido = (isinstance(expr, (Atribuicao, Chamada))
                  or (isinstance(expr, Unario) and expr.operador in ("++", "--")))
        if not valido:
            raise ErroSintatico(
                "esperado atribuição, chamada, ++ ou -- (esta expressão não é um comando)",
                inicio)
        self._consumir(TipoToken.DELIMITADOR, ";", "';'")
        return expr if isinstance(expr, Atribuicao) else ExpressaoComando(expr)

    def _expressao(self) -> No:

        inicio = self._atual()
        esquerda = self._binaria(0)
        t = self._atual()
        if t.tipo == TipoToken.OPERADOR and t.lexema in OPERADORES_ATRIBUICAO:
            if not isinstance(esquerda, (Identificador, AcessoMembro, Indice)):
                raise ErroSintatico(
                    f"esperado identificador antes de '{t.lexema}', "
                    f"encontrado {self._descrever(inicio)}", inicio)
            operador = self._avancar()
            valor = self._expressao()
            return Atribuicao(esquerda, valor, operador.lexema)
        return esquerda

    def _binaria(self, nivel: int) -> No:

        if nivel == len(NIVEIS_BINARIOS):
            return self._unario()
        esquerda = self._binaria(nivel + 1)
        while (self._atual().tipo == TipoToken.OPERADOR
               and self._atual().lexema in NIVEIS_BINARIOS[nivel]):
            operador = self._avancar()
            direita = self._binaria(nivel + 1)
            esquerda = ExpressaoBinaria(operador.lexema, esquerda, direita)
        return esquerda

    def _unario(self) -> No:

        t = self._atual()
        if t.tipo == TipoToken.OPERADOR and t.lexema in OPERADORES_UNARIOS:
            self._avancar()
            return Unario(t.lexema, self._unario())
        return self._posfixo()

    def _posfixo(self) -> No:

        no = self._primario()
        while True:
            t = self._atual()
            if self._eh(t, TipoToken.DELIMITADOR, "."):
                self._avancar()
                nome = self._consumir(TipoToken.IDENTIFICADOR, None, "identificador")
                no = AcessoMembro(no, nome.lexema, nome.linha, nome.coluna)
            elif self._eh(t, TipoToken.DELIMITADOR, "("):
                self._avancar()
                argumentos: List[No] = []
                if not self._casa(TipoToken.DELIMITADOR, ")"):
                    argumentos.append(self._expressao())
                    while self._casa(TipoToken.DELIMITADOR, ","):
                        self._avancar()
                        argumentos.append(self._expressao())
                self._consumir(TipoToken.DELIMITADOR, ")", "')'")
                no = Chamada(no, argumentos, t.linha, t.coluna)
            elif self._eh(t, TipoToken.DELIMITADOR, "["):
                self._avancar()
                indice = self._expressao()
                self._consumir(TipoToken.DELIMITADOR, "]", "']'")
                no = Indice(no, indice)
            elif t.tipo == TipoToken.OPERADOR and t.lexema in ("++", "--"):
                self._avancar()
                no = Unario(t.lexema, no, posfixo=True)
            else:
                return no

    def _primario(self) -> No:

        t = self._atual()
        if t.tipo == TipoToken.IDENTIFICADOR:
            self._avancar()
            return Identificador(t.lexema, t.linha, t.coluna)
        if t.tipo in (TipoToken.NUMERO_INTEIRO, TipoToken.NUMERO_DECIMAL):
            self._avancar()
            tipo = "inteiro" if t.tipo == TipoToken.NUMERO_INTEIRO else "decimal"
            return Numero(t.lexema, tipo, t.linha, t.coluna)
        if t.tipo == TipoToken.STRING:
            self._avancar()
            return Literal(t.lexema, "string", t.linha, t.coluna)
        if t.tipo == TipoToken.CARACTERE:
            self._avancar()
            return Literal(t.lexema, "char", t.linha, t.coluna)
        if t.tipo == TipoToken.LITERAL:
            self._avancar()
            tipo = "nulo" if t.lexema == "null" else "booleano"
            return Literal(t.lexema, tipo, t.linha, t.coluna)
        if self._eh(t, TipoToken.DELIMITADOR, "("):
            self._avancar()
            expr = self._expressao()
            self._consumir(TipoToken.DELIMITADOR, ")", "')'")
            return expr
        raise ErroSintatico(
            f"esperado expressão (identificador, número ou literal), "
            f"encontrado {self._descrever(t)}", t)
