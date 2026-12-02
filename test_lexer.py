import unittest

from lexer import Lexer
from tokens import TipoToken as T

def lex(codigo: str) -> Lexer:
    lexer = Lexer(codigo)
    lexer.tokenizar()
    return lexer


def tipos(lexer: Lexer):
    return [t.tipo for t in lexer.tokens if t.tipo != T.EOF]


class TestEntradasValidas(unittest.TestCase):
    def test_declaracao_simples(self):
        l = lex("int x = 10;")
        self.assertEqual(tipos(l), [T.PALAVRA_RESERVADA, T.IDENTIFICADOR,
                                    T.OPERADOR, T.NUMERO_INTEIRO,
                                    T.DELIMITADOR])
        self.assertEqual(l.erros, [])

    def test_numeros(self):
        l = lex("10 0xFF 0b101 100L 3.14 .5 1e10 2.5f")
        self.assertEqual(tipos(l), [T.NUMERO_INTEIRO] * 4 + [T.NUMERO_DECIMAL] * 4)
        self.assertEqual(l.erros, [])

    def test_string_e_char(self):
        l = lex(r'"ol\"a" ' + r"'a' '\n'")
        self.assertEqual(tipos(l), [T.STRING, T.CARACTERE, T.CARACTERE])
        self.assertEqual(l.erros, [])

    def test_literais(self):
        self.assertEqual(tipos(lex("true false null")), [T.LITERAL] * 3)

    def test_maior_casamento_operadores(self):
        l = lex(">>>= >> >= > ++ + ->")
        self.assertEqual([t.lexema for t in l.tokens[:-1]],
                         [">>>=", ">>", ">=", ">", "++", "+", "->"])

    def test_comentarios_sao_ignorados(self):
        l = lex("// linha\nint /* bloco */ x;")
        self.assertEqual([t.lexema for t in l.tokens[:-1]], ["int", "x", ";"])

    def test_linha_e_coluna(self):
        l = lex("int a;\n  int b;")
        b = [t for t in l.tokens if t.lexema == "b"][0]
        self.assertEqual((b.linha, b.coluna), (2, 7))

    def test_tabela_de_simbolos(self):
        l = lex("int x = 1;\nString nome;\nx = x + 1;")
        x = l.tabela.buscar("x")
        self.assertEqual(x.tipo_declarado, "int")
        self.assertEqual(len(x.ocorrencias), 3)
        self.assertEqual(l.tabela.buscar("nome").tipo_declarado, "String")
        self.assertIsNone(l.tabela.buscar("int"))

class TestPosicaoNaTabela(unittest.TestCase):

    def test_mesma_posicao_para_todas_as_ocorrencias(self):
        l = lex("int a = 1;\nint b = a + a;")
        ids = [(t.lexema, t.indice_simbolo) for t in l.tokens
               if t.tipo == T.IDENTIFICADOR]
        self.assertEqual(ids, [("a", 1), ("b", 2), ("a", 1), ("a", 1)])

    def test_posicao_segue_a_ordem_da_primeira_aparicao(self):
        l = lex("z = y + x;")
        self.assertEqual(l.tabela.buscar("z").indice, 1)
        self.assertEqual(l.tabela.buscar("y").indice, 2)
        self.assertEqual(l.tabela.buscar("x").indice, 3)

    def test_exibicao_mostra_so_a_posicao(self):
        l = lex("int a = 1;")
        linha_id = [str(t) for t in l.tokens if t.tipo == T.IDENTIFICADOR][0]
        self.assertTrue(linha_id.endswith("IDENTIFICADOR      1"))
        self.assertNotIn("a", linha_id.split("IDENTIFICADOR")[1])

    def test_outros_tokens_continuam_com_lexema(self):
        l = lex("int a = 10;")
        linhas = [str(t) for t in l.tokens]
        self.assertTrue(any(x.endswith("PALAVRA_RESERVADA  int") for x in linhas))
        self.assertTrue(any(x.endswith("NUMERO_INTEIRO     10") for x in linhas))

class TestEntradasInvalidas(unittest.TestCase):
    def test_caractere_invalido(self):
        l = lex("int x = 5 # 3;")
        self.assertEqual(len(l.erros), 1)
        self.assertIn("caractere inválido", l.erros[0].mensagem)

    def test_string_nao_fechada(self):
        l = lex('String s = "abc;\nint y;')
        self.assertEqual(len(l.erros), 1)
        self.assertIn("string não fechada", l.erros[0].mensagem)
        self.assertIn("y", [t.lexema for t in l.tokens])

    def test_comentario_nao_fechado(self):
        l = lex("int x; /* sem fim")
        self.assertEqual(len(l.erros), 1)
        self.assertIn("comentário", l.erros[0].mensagem)

    def test_numero_malformado(self):
        l = lex("int x = 12abc;")
        self.assertEqual(len(l.erros), 1)
        self.assertIn("malformado", l.erros[0].mensagem)

    def test_char_invalido(self):
        l = lex("char c = 'ab';")
        self.assertEqual(len(l.erros), 1)

    def test_varios_erros_sao_acumulados(self):
        l = lex("int a = 1 # 2 ;\nint b = 3 ` 4;")
        self.assertEqual(len(l.erros), 2)
        self.assertEqual([e.linha for e in l.erros], [1, 2])


if __name__ == "__main__":
    unittest.main()
