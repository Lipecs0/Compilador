# Compilador

Projeto acadêmico de desenvolvimento de um compilador em Python, com implementação de três etapas fundamentais do processo de compilação: **análise léxica, análise sintática e análise semântica**.

O sistema recebe arquivos de código-fonte com extensão `.java` ou `.txt`, realiza as análises em sequência e apresenta os resultados, incluindo tokens, erros encontrados, Árvore Sintática Abstrata (AST) e Tabela de Símbolos.

## Funcionalidades

- **Análise Léxica:** identifica tokens, reconhece lexemas e registra suas posições (linha e coluna).
- **Análise Sintática:** verifica a estrutura do código de acordo com a gramática implementada e constrói a Árvore Sintática Abstrata (AST).
- **Análise Semântica:** verifica declarações e utilização de variáveis, identificando problemas como variáveis não declaradas e declarações duplicadas.
- **Tabela de Símbolos:** armazena informações sobre os identificadores encontrados durante a análise.
- **Tratamento de Erros:** apresenta mensagens de erro com localização e indicação da etapa em que foram encontrados.
- **Visualização da AST:** permite exibir a árvore sintática em formato textual ou JSON.

## Tecnologias utilizadas

- Python 3.12+
- Programação Orientada a Objetos
- Expressões Regulares
- Estruturas de Dados
- Árvore Sintática Abstrata (AST)
- Testes automatizados com `unittest`

## Estrutura do projeto

```text
Compilador/
│
├── exemplos/
│   ├── Valido.java
│   ├── invalido.java
│   ├── demo_valido.txt
│   ├── demo_erro_lexico.txt
│   ├── demo_erro_sintatico.txt
│   ├── demo_erro_semantico.txt
│   ├── sintaxe_valida.txt
│   └── sintaxe_invalida.txt
│
├── ast_nodes.py
├── lexer.py
├── tokens.py
├── parser_java.py
├── analisador_semantico.py
├── tabela_simbolos.py
├── pipeline.py
├── main.py
│
├── test_lexer.py
├── test_parser.py
├── test_semantico.py
├── test_integracao.py
│
└── GRAMATICA.md
```

## Como executar

### 1. Pré-requisitos

Certifique-se de possuir o Python 3.12 ou superior instalado.

Verifique a instalação pelo terminal:

```bash
python --version
```

Não é necessário instalar dependências adicionais.

### 2. Clonar o repositório

```bash
git clone https://github.com/SEU-USUARIO/Compilador.git
```

Entre na pasta do projeto:

```bash
cd Compilador
```

### 3. Executar o compilador

Utilize o comando abaixo para executar o compilador com um dos arquivos de exemplo:

```bash
python main.py exemplos/demo_valido.txt
```

Também é possível utilizar arquivos com extensão `.java`:

```bash
python main.py exemplos/Valido.java
```

O programa apresentará os resultados das análises léxica, sintática e semântica, além da Tabela de Símbolos e de um resumo da compilação.

### 4. Exibir a AST em JSON

Para visualizar a Árvore Sintática Abstrata em formato JSON, utilize a opção `--json`:

```bash
python main.py exemplos/demo_valido.txt --json
```

### 5. Testar diferentes situações

O projeto disponibiliza exemplos para demonstrar diferentes cenários:

| Arquivo | Finalidade |
|---|---|
| `demo_valido.txt` | Código sem erros |
| `demo_erro_lexico.txt` | Demonstração de erro léxico |
| `demo_erro_sintatico.txt` | Demonstração de erro sintático |
| `demo_erro_semantico.txt` | Demonstração de erro semântico |

Exemplo:

```bash
python main.py exemplos/demo_erro_lexico.txt
```

## Executar os testes automatizados

O projeto utiliza o módulo `unittest` do Python para verificar o funcionamento dos componentes.

Para executar todos os testes:

```bash
python -m unittest discover -v
```

Para executar testes de uma etapa específica:

```bash
python -m unittest test_lexer -v
python -m unittest test_parser -v
python -m unittest test_semantico -v
python -m unittest test_integracao -v
```

## Fluxo de compilação

O processamento segue uma sequência de três etapas. Caso sejam encontrados erros, as etapas seguintes não são executadas.

```text
Código-fonte
     |
     v
Análise Léxica    
     |
     v
Análise Sintática
     |
     v
Análise Semântica
     |
     v
Resultado da Compilação
```

## Objetivo acadêmico

O projeto tem como objetivo aplicar conceitos fundamentais de construção de compiladores, explorando reconhecimento de tokens, análise gramatical, construção de estruturas sintáticas, verificação semântica e organização de identificadores por meio de uma Tabela de Símbolos.
