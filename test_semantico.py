import unittest

from analisador_semantico import AnalisadorSemantico
from lexer import Lexer
from parser_java import Parser


def semantica(codigo: str):
    lexer = Lexer(codigo)
    tokens = lexer.tokenizar()
    parser = Parser(tokens)
    programa = parser.analisar()
    assert not lexer.erros and not parser.erros, "o teste deve ter código sintaticamente válido"
    erros = AnalisadorSemantico(lexer.tabela).analisar(programa)
    return erros, lexer.tabela

class TestSemanticaValida(unittest.TestCase):
    def test_declarar_e_usar(self):
        erros, _ = semantica("int a = 1;\nint b;\nb = a + 2;")
        self.assertEqual(erros, [])

    def test_declaracao_sem_valor(self):
        erros, tabela = semantica("int x;")
        self.assertEqual(erros, [])
        self.assertTrue(tabela.esta_declarado("x"))

    def test_tabela_guarda_tipo_e_linha_da_declaracao(self):
        _, tabela = semantica("int a = 1;\ndouble pi = 3.14;")
        self.assertEqual(tabela.buscar("a").tipo_declarado, "int")
        self.assertEqual(tabela.buscar("pi").tipo_declarado, "double")
        self.assertEqual(tabela.buscar("pi").linha_declaracao, 2)

    def test_programa_vazio(self):
        erros, _ = semantica("")
        self.assertEqual(erros, [])


class TestSemanticaInvalida(unittest.TestCase):
    def test_atribuicao_a_variavel_nao_declarada(self):
        erros, _ = semantica("total = 10;")
        self.assertEqual(len(erros), 1)
        self.assertIn("'total' não declarada", erros[0].mensagem)
        self.assertEqual((erros[0].linha, erros[0].coluna), (1, 1))

    def test_uso_em_expressao_sem_declarar(self):
        erros, _ = semantica("int a = 1;\na = a + b;")
        self.assertEqual(len(erros), 1)
        self.assertIn("'b' não declarada", erros[0].mensagem)
        self.assertEqual(erros[0].linha, 2)

    def test_declaracao_duplicada(self):
        erros, _ = semantica("int a = 1;\nint a = 2;")
        self.assertEqual(len(erros), 1)
        self.assertIn("já foi declarada", erros[0].mensagem)
        self.assertIn("linha 1", erros[0].mensagem)
        self.assertEqual(erros[0].linha, 2)

    def test_usar_antes_de_declarar(self):
        erros, _ = semantica("x = 1;\nint x;")
        self.assertEqual(len(erros), 1)
        self.assertIn("'x' não declarada", erros[0].mensagem)
        self.assertEqual(erros[0].linha, 1)

    def test_variavel_na_propria_inicializacao(self):
        erros, _ = semantica("int a = a + 1;")
        self.assertEqual(len(erros), 1)
        self.assertIn("'a' não declarada", erros[0].mensagem)

    def test_varios_erros_acumulados(self):
        erros, _ = semantica("int a = 1;\nb = c + 1;\nint a;")
        self.assertEqual(len(erros), 3)   # b, c e a duplicada


if __name__ == "__main__":
    unittest.main()
