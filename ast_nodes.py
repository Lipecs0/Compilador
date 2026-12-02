import json
from typing import Any, Dict, List, Optional

class No:

    def rotulo(self) -> str:
        raise NotImplementedError

    def filhos(self) -> List["No"]:
        return []

    def papeis(self) -> List[Optional[str]]:
        return [None] * len(self.filhos())

    def para_dict(self) -> Dict[str, Any]:
        d: Dict[str, Any] = {"no": type(self).__name__, "rotulo": self.rotulo()}
        filhos = self.filhos()
        if filhos:
            lista = []
            for papel, filho in zip(self.papeis(), filhos):
                item = filho.para_dict()
                if papel:
                    item = {"papel": papel, **item}
                lista.append(item)
            d["filhos"] = lista
        return d

class Programa(No):

    def __init__(self, comandos: List[No]) -> None:
        self.comandos = comandos

    def rotulo(self) -> str:
        return "Programa"

    def filhos(self) -> List[No]:
        return list(self.comandos)

class Classe(No):

    def __init__(self, modificadores: List[str], nome: "Identificador",
                 membros: List[No]) -> None:
        self.modificadores = modificadores
        self.nome = nome
        self.membros = membros

    def rotulo(self) -> str:
        return "Classe(" + " ".join(self.modificadores + [self.nome.nome]) + ")"

    def filhos(self) -> List[No]:
        return list(self.membros)

class Parametro(No):

    def __init__(self, tipo: str, nome: "Identificador",
                 linha_tipo: int = 0, coluna_tipo: int = 0) -> None:
        self.tipo = tipo
        self.nome = nome
        self.linha_tipo = linha_tipo
        self.coluna_tipo = coluna_tipo

    def rotulo(self) -> str:
        return f"Parametro({self.tipo} {self.nome.nome})"

class Metodo(No):
    def __init__(self, modificadores: List[str], tipo_retorno: str,
                 nome: "Identificador", parametros: List[Parametro],
                 corpo: "Bloco", linha_tipo: int = 0, coluna_tipo: int = 0) -> None:
        self.modificadores = modificadores
        self.tipo_retorno = tipo_retorno
        self.nome = nome
        self.parametros = parametros
        self.corpo = corpo
        self.linha_tipo = linha_tipo
        self.coluna_tipo = coluna_tipo

    def rotulo(self) -> str:
        partes = self.modificadores + [self.tipo_retorno, self.nome.nome]
        return "Metodo(" + " ".join(partes) + ")"

    def filhos(self) -> List[No]:
        return list(self.parametros) + [self.corpo]

    def papeis(self) -> List[Optional[str]]:
        return ["parametro"] * len(self.parametros) + ["corpo"]

class Declaracao(No):
 
    def __init__(self, tipo: str, alvo: "Identificador",
                 valor: Optional[No] = None,
                 modificadores: Optional[List[str]] = None,
                 linha_tipo: int = 0, coluna_tipo: int = 0) -> None:
        self.tipo = tipo
        self.alvo = alvo
        self.valor = valor          # None quando não há inicialização
        self.modificadores = modificadores or []
        self.linha_tipo = linha_tipo
        self.coluna_tipo = coluna_tipo

    def rotulo(self) -> str:
        return "Declaracao(" + " ".join(self.modificadores + [self.tipo]) + ")"

    def filhos(self) -> List[No]:
        return [self.alvo] + ([self.valor] if self.valor is not None else [])

class Bloco(No):

    def __init__(self, comandos: List[No]) -> None:
        self.comandos = comandos

    def rotulo(self) -> str:
        return "Bloco"

    def filhos(self) -> List[No]:
        return list(self.comandos)

class If(No):

    def __init__(self, condicao: No, entao: No, senao: Optional[No] = None) -> None:
        self.condicao = condicao
        self.entao = entao
        self.senao = senao

    def rotulo(self) -> str:
        return "If"

    def filhos(self) -> List[No]:
        return [self.condicao, self.entao] + ([self.senao] if self.senao else [])

    def papeis(self) -> List[Optional[str]]:
        return ["condicao", "entao"] + (["senao"] if self.senao else [])

class While(No):

    def __init__(self, condicao: No, corpo: No) -> None:
        self.condicao = condicao
        self.corpo = corpo

    def rotulo(self) -> str:
        return "While"

    def filhos(self) -> List[No]:
        return [self.condicao, self.corpo]

    def papeis(self) -> List[Optional[str]]:
        return ["condicao", "corpo"]

class For(No):

    def __init__(self, init: Optional[No], condicao: Optional[No],
                 passo: Optional[No], corpo: No) -> None:
        self.init = init
        self.condicao = condicao
        self.passo = passo
        self.corpo = corpo

    def rotulo(self) -> str:
        return "For"

    def _pares(self):
        pares = [("init", self.init), ("condicao", self.condicao),
                 ("passo", self.passo), ("corpo", self.corpo)]
        return [(papel, no) for papel, no in pares if no is not None]

    def filhos(self) -> List[No]:
        return [no for _, no in self._pares()]

    def papeis(self) -> List[Optional[str]]:
        return [papel for papel, _ in self._pares()]

class Return(No):

    def __init__(self, valor: Optional[No] = None) -> None:
        self.valor = valor

    def rotulo(self) -> str:
        return "Return"

    def filhos(self) -> List[No]:
        return [self.valor] if self.valor is not None else []

class ExpressaoComando(No):
 
    def __init__(self, expressao: No) -> None:
        self.expressao = expressao

    def rotulo(self) -> str:
        return "ExpressaoComando"

    def filhos(self) -> List[No]:
        return [self.expressao]

class Atribuicao(No):

    def __init__(self, alvo: No, valor: No, operador: str = "=") -> None:
        self.alvo = alvo
        self.valor = valor
        self.operador = operador

    def rotulo(self) -> str:
        return "Atribuicao" if self.operador == "=" else f"Atribuicao({self.operador})"

    def filhos(self) -> List[No]:
        return [self.alvo, self.valor]


class ExpressaoBinaria(No):

    def __init__(self, operador: str, esquerda: No, direita: No) -> None:
        self.operador = operador
        self.esquerda = esquerda
        self.direita = direita

    def rotulo(self) -> str:
        return f"ExpressaoBinaria({self.operador})"

    def filhos(self) -> List[No]:
        return [self.esquerda, self.direita]

class Unario(No):

    def __init__(self, operador: str, operando: No, posfixo: bool = False) -> None:
        self.operador = operador
        self.operando = operando
        self.posfixo = posfixo

    def rotulo(self) -> str:
        return f"{'Posfixo' if self.posfixo else 'Unario'}({self.operador})"

    def filhos(self) -> List[No]:
        return [self.operando]

class Chamada(No):

    def __init__(self, alvo: No, argumentos: List[No],
                 linha: int = 0, coluna: int = 0) -> None:
        self.alvo = alvo
        self.argumentos = argumentos
        self.linha = linha
        self.coluna = coluna

    def rotulo(self) -> str:
        return "Chamada"

    def filhos(self) -> List[No]:
        return [self.alvo] + list(self.argumentos)

    def papeis(self) -> List[Optional[str]]:
        return ["alvo"] + ["argumento"] * len(self.argumentos)

class AcessoMembro(No):
  
    def __init__(self, objeto: No, nome: str, linha: int = 0, coluna: int = 0) -> None:
        self.objeto = objeto
        self.nome = nome
        self.linha = linha
        self.coluna = coluna

    def rotulo(self) -> str:
        return f"AcessoMembro(.{self.nome})"

    def filhos(self) -> List[No]:
        return [self.objeto]

class Indice(No):
 
    def __init__(self, base: No, indice: No) -> None:
        self.base = base
        self.indice = indice

    def rotulo(self) -> str:
        return "Indice"

    def filhos(self) -> List[No]:
        return [self.base, self.indice]

class Identificador(No):

    def __init__(self, nome: str, linha: int = 0, coluna: int = 0) -> None:
        self.nome = nome
        self.linha = linha
        self.coluna = coluna

    def rotulo(self) -> str:
        return f"Identificador({self.nome})"


class Numero(No):

    def __init__(self, valor: str, tipo: str, linha: int = 0, coluna: int = 0) -> None:
        self.valor = valor
        self.tipo = tipo
        self.linha = linha
        self.coluna = coluna

    def rotulo(self) -> str:
        return f"Numero({self.valor})"

class Literal(No):

    def __init__(self, valor: str, tipo: str, linha: int = 0, coluna: int = 0) -> None:
        self.valor = valor
        self.tipo = tipo
        self.linha = linha
        self.coluna = coluna

    def rotulo(self) -> str:
        return f"Literal({self.valor})"

def formatar_arvore(raiz: No) -> str:

    linhas = [raiz.rotulo()]

    def visitar(no: No, prefixo: str) -> None:
        filhos = no.filhos()
        papeis = no.papeis()
        for i, filho in enumerate(filhos):
            ultimo = i == len(filhos) - 1
            texto = filho.rotulo()
            if papeis[i]:
                texto = f"{papeis[i]}: {texto}"
            linhas.append(prefixo + ("`-- " if ultimo else "|-- ") + texto)
            visitar(filho, prefixo + ("    " if ultimo else "|   "))

    visitar(raiz, "")
    return "\n".join(linhas)

def formatar_json(raiz: No) -> str:
    return json.dumps(raiz.para_dict(), indent=2, ensure_ascii=False)
