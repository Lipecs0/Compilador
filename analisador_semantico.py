from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from ast_nodes import (AcessoMembro, Atribuicao, Bloco, Chamada, Classe,
                       Declaracao, ExpressaoBinaria, ExpressaoComando, For,
                       Identificador, If, Indice, Metodo, No, Programa, Return,
                       Unario, While)
from tabela_simbolos import TabelaSimbolos

CLASSES_CONHECIDAS = {"String", "System", "Math", "Object", "Integer", "Double",
                      "Long", "Boolean", "Character", "Scanner"}
TIPOS_PRIMITIVOS = {"int", "long", "float", "double", "char", "boolean",
                    "byte", "short", "void"}


@dataclass
class ErroSemantico:
    mensagem: str
    linha: int
    coluna: int

    def __str__(self) -> str:
        return f"Erro semântico [{self.linha}:{self.coluna}]: {self.mensagem}"


class AnalisadorSemantico:
    def __init__(self, tabela: TabelaSimbolos) -> None:
        self.tabela = tabela
        self.erros: List[ErroSemantico] = []
        self._escopos: List[Dict[str, Tuple[str, int]]] = [{}]

    def analisar(self, programa: Programa) -> List[ErroSemantico]:
        for item in programa.comandos:
            if isinstance(item, Classe):
                self._declarar(item.nome, "class", "classe")
        for item in programa.comandos:
            if isinstance(item, Classe):
                self._classe(item)
            else:
                self._comando(item)
        return self.erros

    def _empilhar(self) -> None:
        self._escopos.append({})

    def _desempilhar(self) -> None:
        self._escopos.pop()

    def _resolver(self, nome: str) -> Optional[Tuple[str, int]]:
        for escopo in reversed(self._escopos):
            if nome in escopo:
                return escopo[nome]
        return None

    def _declarar(self, ident: Identificador, tipo: str,
                  categoria: str = "variável") -> None:
        escopo = self._escopos[-1]
        if ident.nome in escopo:
            anterior = escopo[ident.nome][1]
            self._erro(f"{categoria} '{ident.nome}' já foi declarada "
                       f"(primeira declaração na linha {anterior})",
                       ident.linha, ident.coluna)
            return
        escopo[ident.nome] = (tipo, ident.linha)
        self.tabela.declarar(ident.nome, tipo, ident.linha)

    def _classe(self, classe: Classe) -> None:
        self._empilhar()
        for membro in classe.membros:
            if isinstance(membro, Declaracao):
                self._checar_tipo(membro.tipo, membro.linha_tipo, membro.coluna_tipo)
                self._declarar(membro.alvo, membro.tipo)
            elif isinstance(membro, Metodo):
                nome = membro.nome.nome
                if nome not in self._escopos[-1]:
                    self._escopos[-1][nome] = ("método", membro.nome.linha)
                    self.tabela.declarar(nome, "método", membro.nome.linha)
        for membro in classe.membros:
            if isinstance(membro, Declaracao) and membro.valor is not None:
                self._expressao(membro.valor)
            elif isinstance(membro, Metodo):
                self._metodo(membro)
        self._desempilhar()

    def _metodo(self, metodo: Metodo) -> None:
        self._checar_tipo(metodo.tipo_retorno, metodo.linha_tipo, metodo.coluna_tipo)
        self._empilhar()
        for p in metodo.parametros:
            self._checar_tipo(p.tipo, p.linha_tipo, p.coluna_tipo)
            self._declarar(p.nome, p.tipo)
        for comando in metodo.corpo.comandos:
            self._comando(comando)
        self._desempilhar()
    def _comando(self, no: No) -> None:
        if isinstance(no, Declaracao):
            self._checar_tipo(no.tipo, no.linha_tipo, no.coluna_tipo)
            if no.valor is not None:
                self._expressao(no.valor)
            self._declarar(no.alvo, no.tipo)
        elif isinstance(no, Bloco):
            self._empilhar()
            for c in no.comandos:
                self._comando(c)
            self._desempilhar()
        elif isinstance(no, If):
            self._expressao(no.condicao)
            self._comando_em_escopo(no.entao)
            if no.senao is not None:
                self._comando_em_escopo(no.senao)
        elif isinstance(no, While):
            self._expressao(no.condicao)
            self._comando_em_escopo(no.corpo)
        elif isinstance(no, For):
            self._empilhar()
            if isinstance(no.init, Declaracao):
                self._comando(no.init)
            elif no.init is not None:
                self._expressao(no.init)
            if no.condicao is not None:
                self._expressao(no.condicao)
            if no.passo is not None:
                self._expressao(no.passo)
            self._comando_em_escopo(no.corpo)
            self._desempilhar()
        elif isinstance(no, Return):
            if no.valor is not None:
                self._expressao(no.valor)
        elif isinstance(no, ExpressaoComando):
            self._expressao(no.expressao)
        else:
            self._expressao(no)

    def _comando_em_escopo(self, no: No) -> None:
        self._empilhar()
        self._comando(no)
        self._desempilhar()

    def _expressao(self, no: No) -> None:
        if isinstance(no, Identificador):
            self._usar(no)
        elif isinstance(no, ExpressaoBinaria):
            self._expressao(no.esquerda)
            self._expressao(no.direita)
        elif isinstance(no, Unario):
            self._expressao(no.operando)
        elif isinstance(no, Atribuicao):
            self._expressao(no.alvo)
            self._expressao(no.valor)
        elif isinstance(no, Chamada):
            self._chamada(no)
        elif isinstance(no, AcessoMembro):
            self._expressao(no.objeto)
            self.tabela.marcar_origem(no.nome, "membro")
        elif isinstance(no, Indice):
            self._expressao(no.base)
            self._expressao(no.indice)

    def _chamada(self, no: Chamada) -> None:
        if isinstance(no.alvo, Identificador):
            if self._resolver(no.alvo.nome) is None:
                self._erro(f"método '{no.alvo.nome}' não declarado",
                           no.alvo.linha, no.alvo.coluna)
        else:
            self._expressao(no.alvo)
        for argumento in no.argumentos:
            self._expressao(argumento)

    def _usar(self, ident: Identificador) -> None:
        if self._resolver(ident.nome) is not None:
            return
        if ident.nome in CLASSES_CONHECIDAS:
            self.tabela.marcar_origem(ident.nome, "pré-definida")
            return
        self._erro(f"variável '{ident.nome}' não declarada", ident.linha, ident.coluna)

    def _checar_tipo(self, tipo: str, linha: int, coluna: int) -> None:
        base = tipo.replace("[]", "")
        if base in TIPOS_PRIMITIVOS or self._resolver(base) is not None:
            return
        if base in CLASSES_CONHECIDAS:
            self.tabela.marcar_origem(base, "pré-definida")
            return
        self._erro(f"tipo '{base}' não declarado", linha, coluna)

    def _erro(self, mensagem: str, linha: int, coluna: int) -> None:
        self.erros.append(ErroSemantico(mensagem, linha, coluna))
