Mini Java Parser (Using PLY)
==================================================

Description
--------------------------------------------------
This project implements a Mini Java Syntax Checker using PLY (Python Lex-Yacc) in Python.
It validates user-entered Java-like code by checking its syntactic correctness for 5 major language constructs — without needing a compiler.

The parser can identify whether the given Java code is structurally valid and reports syntax or duplication errors accordingly.


Features
--------------------------------------------------
The parser checks for five major constructs in Java syntax:

1) Enums
   Checks declaration of enumerations like:
   enum Color { RED, GREEN, BLUE }

2) Exception Handling
   Verifies correct try–catch structure and ordering.

3) Method Overloading
   Detects duplicate methods and allows valid overloaded methods.

4) Lambda Expressions
   Supports block-style lambdas (params) -> { statements }.

5) Generics
   Recognizes generic class declarations with type parameters like <T>.


Project Structure
--------------------------------------------------
MiniJava/
├── lexer.py        # Defines tokens and lexical rules
├── parser.py       # Grammar rules and parsing logic using PLY
└── main.py         # Interactive CLI for user input and validation


Requirements
--------------------------------------------------
Install PLY before running:
    pip install ply


How It Works
--------------------------------------------------
1) lexer.py
   Defines all lexical tokens and Java keywords.

2) parser.py
   Contains grammar rules for Mini Java, such as:
       enum_decl : ENUM ID LBRACE id_list RBRACE
       try_catch : TRY LBRACE stmt_list RBRACE CATCH LPAREN ID ID RPAREN LBRACE stmt_list RBRACE
       lambda_expr : LPAREN param_list RPAREN ARROW LBRACE stmt_list RBRACE
       generic_decl : PUBLIC CLASS ID generic_params LBRACE method_list RBRACE
       generic_params : | LT ID GT
   Also includes a method symbol table for overloading checks.

3) main.py
   Provides an interactive interface for user input.
   Accepts multiline MiniJava input, ends with 'END', and reports if valid.


Example Runs
--------------------------------------------------

VALID INPUT:
--------------------------------------------------
public class Box<T> {
    public int add(int a, int b) { return a + b; }
    public string add(string a, string b) { return a; }
}

enum Color { RED, GREEN, BLUE }

try {
    x = 10;
} catch (Exception e) {
    y = 20;
}

var sum = (int a, int b) -> { return a + b; };
--------------------------------------------------
Output:
    ✅ Valid MiniJava construct


DUPLICATE METHOD EXAMPLE:
--------------------------------------------------
class MathOps {
    public int add(int a, int b) { return a + b; }
    public int add(int a, int b) { return a - b; }
}
--------------------------------------------------
Output:
    ❌ Duplicate method definition: add(int, int)
    ✅ Valid MiniJava construct


Supported Mini Java Constructs
--------------------------------------------------
| Construct          | Example                              | Supported |
|--------------------|--------------------------------------|------------|
| Enums              | enum Color { RED, GREEN }            | ✅ |
| Try–Catch          | try { } catch (E e) { }              | ✅ |
| Method Overloading | Two add() with different params       | ✅ |
| Lambda Expressions | (a,b)->{return a+b;}                 | ✅ |
| Generics           | class Box<T> {}                      | ✅ |


Key Learning Outcomes
--------------------------------------------------
- Implementing lexical analysis and parsing using PLY.
- Understanding context-free grammars and syntax validation.
- Designing a mini compiler frontend for structural error detection.
- Using symbol tables and grammar rules for semantic-like checks.


Conclusion
--------------------------------------------------
This Mini Java Parser demonstrates compiler design principles using Python.
It focuses on syntactic validation for key Java constructs, mimicking how real compilers verify structure before semantic analysis or code generation.


