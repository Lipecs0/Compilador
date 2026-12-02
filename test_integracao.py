import os
import subprocess
import sys
import unittest

from pipeline import compilar

PASTA = os.path.dirname(os.path.abspath(__file__))


def caminho(nome: str) -> str:
    return os.path.join(PASTA, "exemplos", nome)


def ler(nome: str) -> str:
    with open(caminho(nome), encoding="utf-8") as f:
        return f.read()


class TestPipeline(unittest.TestCase):
    def test_caso_valido(self):
        r = compilar(ler("demo_valido.txt"))
        self.assertTrue(r.sucesso)
        self.assertIsNone(r.etapa_com_erro)
        self.assertIsNotNone(r.programa)
        self.assertEqual(len(r.programa.comandos), 5)
        self.assertTrue(r.semantica_executada)

    def test_erro_lexico_interrompe_na_etapa_1(self):
        r = compilar(ler("demo_erro_lexico.txt"))
        self.assertEqual(r.etapa_com_erro, "léxica")
        self.assertEqual(len(r.erros_lexicos), 1)
        self.assertFalse(r.sintatica_executada)
        self.assertFalse(r.semantica_executada)

    def test_erro_sintatico_interrompe_na_etapa_2(self):
        r = compilar(ler("demo_erro_sintatico.txt"))
        self.assertEqual(r.etapa_com_erro, "sintática")
        self.assertEqual(len(r.erros_sintaticos), 2)
        self.assertIsNone(r.programa)
        self.assertFalse(r.semantica_executada)

    def test_erro_semantico_na_etapa_3(self):
        r = compilar(ler("demo_erro_semantico.txt"))
        self.assertEqual(r.etapa_com_erro, "semântica")
        self.assertEqual(r.erros_lexicos, [])
        self.assertEqual(r.erros_sintaticos, [])
        mensagens = [e.mensagem for e in r.erros_semanticos]
        self.assertEqual(len(mensagens), 4)
        self.assertIn("variável 'total' não declarada", mensagens)
        self.assertTrue(any("já foi declarada" in m for m in mensagens))

    def test_exemplos_das_entregas_anteriores(self):
        self.assertTrue(compilar(ler("sintaxe_valida.txt")).sucesso)
        self.assertEqual(compilar(ler("sintaxe_invalida.txt")).etapa_com_erro, "sintática")
        self.assertEqual(compilar(ler("invalido.txt")).etapa_com_erro, "léxica")


class TestEntradaPorArquivo(unittest.TestCase):
    def executar(self, nome: str, *extras: str):
        ambiente = dict(os.environ, PYTHONIOENCODING="utf-8")
        return subprocess.run(
            [sys.executable, os.path.join(PASTA, "main.py"), caminho(nome), *extras],
            capture_output=True, text=True, encoding="utf-8", env=ambiente, cwd=PASTA)

    def test_valido_retorna_0(self):
        p = self.executar("demo_valido.txt")
        self.assertEqual(p.returncode, 0)
        self.assertIn("COMPILAÇÃO CONCLUÍDA SEM ERROS", p.stdout)

    def test_cada_erro_retorna_1_e_indica_a_etapa(self):
        casos = {"demo_erro_lexico.txt": "etapa léxica",
                 "demo_erro_sintatico.txt": "etapa sintática",
                 "demo_erro_semantico.txt": "etapa semântica"}
        for arquivo, etapa in casos.items():
            with self.subTest(arquivo=arquivo):
                p = self.executar(arquivo)
                self.assertEqual(p.returncode, 1)
                self.assertIn(etapa, p.stdout)

    def test_mensagem_semantica_com_linha(self):
        p = self.executar("demo_erro_semantico.txt")
        self.assertIn("Erro semântico [2:1]: variável 'total' não declarada", p.stdout)

    def test_arquivo_inexistente_e_extensao_invalida(self):
        self.assertEqual(self.executar("nao_existe.txt").returncode, 2)
        self.assertEqual(self.executar("demo_valido.exe").returncode, 2)

    def test_json(self):
        p = self.executar("demo_valido.txt", "--json")
        self.assertEqual(p.returncode, 0)
        self.assertIn('"no": "Declaracao"', p.stdout)


if __name__ == "__main__":
    unittest.main()
