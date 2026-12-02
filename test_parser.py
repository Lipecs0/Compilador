import json
import unittest

from ast_nodes import (Atribuicao, Declaracao, ExpressaoBinaria, Identificador, Numero,
                       Programa, formatar_arvore, formatar_json)
from lexer import Lexer
from parser_java import Parser


def analisar(codigo: str):
    tokens = Lexer(codigo).tokenizar()
    parser = Parser(tokens)
    programa = parser.analisar()
    return parser, programa

class TestSintaxeValida(unittest.TestCase):
    def test_atribuicao_com_numero(self):
        p, prog = analisar("x = 5;")
        self.assertEqual(p.erros, [])
        self.assertIsInstance(prog, Programa)
        cmd = prog.comandos[0]
        self.assertIsInstance(cmd, Atribuicao)
        self.assertEqual(cmd.alvo.nome, "x")
        self.assertIsInstance(cmd.valor, Numero)
        self.assertEqual(cmd.valor.valor, "5")

    def test_atribuicao_com_identificador(self):
        _, prog = analisar("x = y;")
        self.assertIsInstance(prog.comandos[0].valor, Identificador)

    def test_expressao_binaria(self):
        p, prog = analisar("x = a + 1;")
        self.assertEqual(p.erros, [])
        expr = prog.comandos[0].valor
        self.assertIsInstance(expr, ExpressaoBinaria)
        self.assertEqual(expr.operador, "+")
        self.assertEqual(expr.esquerda.nome, "a")
        self.assertEqual(expr.direita.valor, "1")

    def test_associatividade_a_esquerda(self):
        _, prog = analisar("x = a - b - c;")
        raiz = prog.comandos[0].valor
        self.assertEqual(raiz.operador, "-")
        self.assertIsInstance(raiz.esquerda, ExpressaoBinaria)
        self.assertEqual(raiz.direita.nome, "c")

    def test_decimal(self):
        _, prog = analisar("x = 2.5;")
        self.assertEqual(prog.comandos[0].valor.tipo, "decimal")

    def test_varios_comandos(self):
        p, prog = analisar("x = 1;\ny = x + 2;\nz = y;")
        self.assertEqual(p.erros, [])
        self.assertEqual(len(prog.comandos), 3)

    def test_programa_vazio(self):
        p, prog = analisar("")
        self.assertEqual(p.erros, [])
        self.assertEqual(prog.comandos, [])

class TestSintaxeInvalida(unittest.TestCase):
    def test_falta_ponto_e_virgula(self):
        p, _ = analisar("x = 5")
        self.assertEqual(len(p.erros), 1)
        self.assertIn("esperado ';'", p.erros[0].mensagem)
        self.assertIn("fim do arquivo", p.erros[0].mensagem)

    def test_falta_igual(self):
        p, _ = analisar("x 5;")
        self.assertEqual(len(p.erros), 1)
        self.assertIn("esperado '='", p.erros[0].mensagem)

    def test_expressao_incompleta(self):
        p, _ = analisar("x = 5 + ;")
        self.assertEqual(len(p.erros), 1)
        self.assertIn("esperado expressão", p.erros[0].mensagem)

    def test_comeca_com_numero(self):
        p, _ = analisar("5 = x;")
        self.assertEqual(len(p.erros), 1)
        self.assertIn("esperado identificador", p.erros[0].mensagem)

    def test_posicao_do_erro(self):
        p, _ = analisar("x = 5\ny = 3;")
        self.assertEqual((p.erros[0].token.linha, p.erros[0].token.coluna), (2, 1))

    def test_recuperacao_continua_a_analise(self):
        p, prog = analisar("x = ;\ny = 2;")
        self.assertEqual(len(p.erros), 1)
        self.assertEqual(len(prog.comandos), 1)
        self.assertEqual(prog.comandos[0].alvo.nome, "y")

class TestDeclaracao(unittest.TestCase):
    def test_declaracao_com_valor(self):
        p, prog = analisar("int x = 5;")
        self.assertEqual(p.erros, [])
        cmd = prog.comandos[0]
        self.assertIsInstance(cmd, Declaracao)
        self.assertEqual(cmd.tipo, "int")
        self.assertEqual(cmd.alvo.nome, "x")
        self.assertEqual(cmd.valor.valor, "5")

    def test_declaracao_sem_valor(self):
        p, prog = analisar("double y;")
        self.assertEqual(p.erros, [])
        self.assertIsNone(prog.comandos[0].valor)

    def test_declaracao_e_atribuicao_juntas(self):
        p, prog = analisar("int x;\nx = 1;")
        self.assertEqual(p.erros, [])
        self.assertIsInstance(prog.comandos[0], Declaracao)
        self.assertIsInstance(prog.comandos[1], Atribuicao)

    def test_declaracao_sem_identificador(self):
        p, _ = analisar("int 5;")
        self.assertEqual(len(p.erros), 1)
        self.assertIn("esperado identificador", p.erros[0].mensagem)

    def test_declaracao_sem_ponto_e_virgula(self):
        p, _ = analisar("int x = 5")
        self.assertEqual(len(p.erros), 1)
        self.assertIn("esperado ';'", p.erros[0].mensagem)

    def test_arvore_da_declaracao(self):
        _, prog = analisar("int x = 5;")
        self.assertEqual(formatar_arvore(prog).splitlines(), [
            "Programa",
            "`-- Declaracao(int)",
            "    |-- Identificador(x)",
            "    `-- Numero(5)",
        ])

class TestExibicaoAST(unittest.TestCase):
    def test_arvore_em_texto(self):
        _, prog = analisar("x = a + 1;")
        texto = formatar_arvore(prog)
        self.assertEqual(texto.splitlines(), [
            "Programa",
            "`-- Atribuicao",
            "    |-- Identificador(x)",
            "    `-- ExpressaoBinaria(+)",
            "        |-- Identificador(a)",
            "        `-- Numero(1)",
        ])

    def test_arvore_em_json(self):
        _, prog = analisar("x = 1;")
        dados = json.loads(formatar_json(prog))
        self.assertEqual(dados["no"], "Programa")
        self.assertEqual(dados["filhos"][0]["no"], "Atribuicao")


if __name__ == "__main__":
    unittest.main()
