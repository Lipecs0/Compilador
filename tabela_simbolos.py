from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

@dataclass
class Simbolo:
    lexema: str
    tipo_declarado: Optional[str]
    linha: int
    coluna: int
    ocorrencias: List[Tuple[int, int]] = field(default_factory=list)
    declarado: bool = False
    linha_declaracao: Optional[int] = None
    indice: int = 0
    origem: Optional[str] = None


class TabelaSimbolos:
    def __init__(self) -> None:
        self._simbolos: Dict[str, Simbolo] = {}

    def registrar(self, lexema: str, linha: int, coluna: int,
                  tipo_declarado: Optional[str] = None) -> int:
        simbolo = self._simbolos.get(lexema)
        if simbolo is None:
            indice = len(self._simbolos) + 1
            self._simbolos[lexema] = Simbolo(
                lexema, tipo_declarado, linha, coluna, [(linha, coluna)],
                indice=indice)
            return indice
        simbolo.ocorrencias.append((linha, coluna))
        if simbolo.tipo_declarado is None and tipo_declarado:
            simbolo.tipo_declarado = tipo_declarado
        return simbolo.indice

    def declarar(self, lexema: str, tipo: str, linha: int) -> bool:
        simbolo = self._simbolos.get(lexema)
        if simbolo is None:   # não ocorre na prática: o Lexer registra todos
            simbolo = Simbolo(lexema, tipo, linha, 0, [],
                              indice=len(self._simbolos) + 1)
            self._simbolos[lexema] = simbolo
        if simbolo.declarado:
            return False
        simbolo.declarado = True
        simbolo.tipo_declarado = tipo
        simbolo.linha_declaracao = linha
        return True

    def esta_declarado(self, lexema: str) -> bool:
        simbolo = self._simbolos.get(lexema)
        return simbolo is not None and simbolo.declarado

    def marcar_origem(self, lexema: str, origem: str) -> None:
        simbolo = self._simbolos.get(lexema)
        if simbolo is not None and simbolo.origem is None:
            simbolo.origem = origem

    def buscar(self, lexema: str) -> Optional[Simbolo]:
        return self._simbolos.get(lexema)

    def __len__(self) -> int:
        return len(self._simbolos)

    def formatar(self, com_declaracao: bool = True) -> str:
        cabecalho = (f"{'POS.':<6}{'LEXEMA':<16}{'TIPO':<10}"
                     f"{'1ª APAR.':<10}{'OCORR.':<8}")
        if com_declaracao:
            cabecalho += "DECLARADA"
        linhas = [cabecalho.rstrip(), "-" * 58]
        for s in self._simbolos.values():
            pos = f"{s.linha}:{s.coluna}"
            linha = (f"{s.indice:<6}{s.lexema:<16}{(s.tipo_declarado or '-'):<10}"
                     f"{pos:<10}{len(s.ocorrencias):<8}")
            if com_declaracao:
                if s.declarado:
                    linha += f"sim (linha {s.linha_declaracao})"
                else:
                    linha += s.origem or "NÃO"
            linhas.append(linha.rstrip())
        return "\n".join(linhas)

    def __str__(self) -> str:
        return self.formatar(com_declaracao=True)
