import os
import sys

from ast_nodes import formatar_arvore, formatar_json
from pipeline import Resultado, compilar

EXTENSOES_ACEITAS = (".java", ".txt")

def ler_arquivo(caminho: str) -> str:
    if not caminho.lower().endswith(EXTENSOES_ACEITAS):
        raise ValueError(f"extensão inválida: use {' ou '.join(EXTENSOES_ACEITAS)}")
    if not os.path.isfile(caminho):
        raise FileNotFoundError(f"arquivo não encontrado: {caminho}")
    with open(caminho, "r", encoding="utf-8") as f:
        return f.read()

def titulo(texto: str) -> None:
    print(f"\n=== {texto} ===")

def status(executada: bool, erros: list) -> str:
    if not executada:
        return "não executada"
    return f"FALHOU ({len(erros)} erro(s))" if erros else "OK"

def exibir(r: Resultado, saida_json: bool) -> None:
    titulo("ETAPA 1: ANÁLISE LÉXICA")
    print("Tokens (linha:coluna  TIPO  lexema)")
    print("Obs.: IDENTIFICADOR aparece com sua posição na Tabela de Símbolos.")
    for t in r.tokens:
        print(t)
    if r.erros_lexicos:
        print("\nErros léxicos:")
        for e in r.erros_lexicos:
            print(e)
    else:
        print("\nNenhum erro léxico.")

    titulo("ETAPA 2: ANÁLISE SINTÁTICA")
    if not r.sintatica_executada:
        print("Não executada: corrija os erros léxicos primeiro.")
    elif r.erros_sintaticos:
        print("Erros sintáticos:")
        for e in r.erros_sintaticos:
            print(e)
        print("AST não gerada devido aos erros.")
    else:
        print("Nenhum erro sintático. AST gerada:\n")
        print(formatar_json(r.programa) if saida_json else formatar_arvore(r.programa))

    titulo("ETAPA 3: ANÁLISE SEMÂNTICA")
    if not r.semantica_executada:
        print("Não executada: corrija os erros da etapa anterior primeiro.")
    elif r.erros_semanticos:
        print("Erros semânticos:")
        for e in r.erros_semanticos:
            print(e)
    else:
        print("Nenhum erro semântico.")

    titulo("TABELA DE SÍMBOLOS")
    print(r.lexer.tabela.formatar(com_declaracao=r.semantica_executada))

    titulo("RESUMO")
    print(f"Análise léxica:     {status(True, r.erros_lexicos)}")
    print(f"Análise sintática:  {status(r.sintatica_executada, r.erros_sintaticos)}")
    print(f"Análise semântica:  {status(r.semantica_executada, r.erros_semanticos)}")
    if r.sucesso:
        print("\nResultado: COMPILAÇÃO CONCLUÍDA SEM ERROS")
    else:
        print(f"\nResultado: COMPILAÇÃO INTERROMPIDA (erro na etapa {r.etapa_com_erro})")


def main() -> int:
    argumentos = [a for a in sys.argv[1:] if a != "--json"]
    saida_json = "--json" in sys.argv[1:]

    if len(argumentos) != 1:
        print("Uso: python main.py <arquivo.java|arquivo.txt> [--json]")
        return 2
    try:
        codigo = ler_arquivo(argumentos[0])
    except (ValueError, FileNotFoundError, UnicodeDecodeError) as e:
        print(f"Erro ao ler arquivo: {e}")
        return 2

    resultado = compilar(codigo)
    exibir(resultado, saida_json)
    return 0 if resultado.sucesso else 1


if __name__ == "__main__":
    sys.exit(main())
