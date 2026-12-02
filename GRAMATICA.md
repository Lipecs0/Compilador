Notação BNF. Não-terminais entre `< >`; terminais em MAIÚSCULAS ou entre aspas.
`( ... )*` zero ou mais | `( ... )+` uma ou mais | `( ... )?` opcional | `|` alternativa.

```
<Programa>     ::= ( <Classe> | <Comando> )* EOF

<Classe>       ::= MOD* 'class' IDENT '{' <Membro>* '}'
<Membro>       ::= MOD* ( <Tipo> | 'void' ) IDENT
                   (  '(' <Parametros>? ')' <Bloco>            -- método
                    | ( '=' <Expressao> )? ';'  )              -- campo
<Parametros>   ::= <Tipo> IDENT ( ',' <Tipo> IDENT )*

<Comando>      ::= <Bloco> | <If> | <While> | <For> | <Return>
                 | <Declaracao> | <ExprComando>
<Bloco>        ::= '{' <Comando>* '}'
<Declaracao>   ::= <Tipo> IDENT ( '=' <Expressao> )? ';'
<If>           ::= 'if' '(' <Expressao> ')' <Comando> ( 'else' <Comando> )?
<While>        ::= 'while' '(' <Expressao> ')' <Comando>
<For>          ::= 'for' '(' ( <Tipo> IDENT ('=' <Expressao>)? | <Expressao> )? ';'
                             <Expressao>? ';' <Expressao>? ')' <Comando>
<Return>       ::= 'return' <Expressao>? ';'
<ExprComando>  ::= <Expressao> ';'      (só vale atribuição, chamada, ++ ou --)

<Tipo>         ::= ( 'int' | 'long' | 'float' | 'double' | 'char' | 'boolean'
                   | 'byte' | 'short' | IDENT ) ( '[' ']' )*

-- Expressões, da MENOR para a MAIOR precedência:
<Expressao>    ::= <Ou> ( OP_ATRIB <Expressao> )?      -- direita-associativa
<Ou>           ::= <E> ( '||' <E> )*
<E>            ::= <Igualdade> ( '&&' <Igualdade> )*
<Igualdade>    ::= <Relacional> ( ( '==' | '!=' ) <Relacional> )*
<Relacional>   ::= <Soma> ( ( '<' | '>' | '<=' | '>=' ) <Soma> )*
<Soma>         ::= <Produto> ( ( '+' | '-' ) <Produto> )*
<Produto>      ::= <Unario> ( ( '*' | '/' | '%' ) <Unario> )*
<Unario>       ::= ( '!' | '-' | '+' | '++' | '--' ) <Unario> | <Posfixo>
<Posfixo>      ::= <Primario> ( '.' IDENT | '(' <Args>? ')' | '[' <Expressao> ']'
                              | '++' | '--' )*
<Args>         ::= <Expressao> ( ',' <Expressao> )*
<Primario>     ::= IDENT | NUMERO | STRING | CHAR | 'true' | 'false' | 'null'
                 | '(' <Expressao> ')'

MOD       ::= 'public' | 'private' | 'protected' | 'static' | 'final' | 'abstract'
OP_ATRIB  ::= '=' | '+=' | '-=' | '*=' | '/=' | '%=' | '&=' | '|=' | '^='
            | '<<=' | '>>=' | '>>>='
```

## Terminais (tokens vindos do Lexer)
| Terminal | Token do Lexer |
|---|---|
| IDENT | `IDENTIFICADOR` |
| NUMERO | `NUMERO_INTEIRO` ou `NUMERO_DECIMAL` |
| STRING / CHAR | `STRING` / `CARACTERE` |
| 'true' 'false' 'null' | `LITERAL` |
| palavras como 'class', 'if', 'int' | `PALAVRA_RESERVADA` |
| operadores (`+`, `&&`, `>>>=`...) | `OPERADOR` |
| `( ) { } [ ] ; , .` | `DELIMITADOR` |
| EOF | `EOF` |

## Mapeamento gramática -> código (parser_java.py)
| Não-terminal | Método |
|---|---|
| `<Programa>` | `analisar()` |
| `<Classe>` / `<Membro>` / `<Parametros>` | `_classe()` / `_membro()` / `_parametros()` |
| `<Tipo>` | `_tipo()` |
| `<Comando>` / `<Bloco>` | `_comando()` / `_bloco()` |
| `<Declaracao>` / `<If>` / `<While>` / `<For>` / `<Return>` | `_declaracao()` / `_if()` / `_while()` / `_for()` / `_return()` |
| `<ExprComando>` | `_comando_expressao()` |
| `<Expressao>` | `_expressao()` |
| `<Ou>` até `<Produto>` (6 níveis) | `_binaria(nivel)`, um método só |
| `<Unario>` / `<Posfixo>` / `<Primario>` | `_unario()` / `_posfixo()` / `_primario()` |
