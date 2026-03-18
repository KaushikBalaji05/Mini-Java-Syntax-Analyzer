# Mini Java Parser (Using PLY)

## Description

This project is a simple Mini Java syntax checker built using PLY (Python Lex-Yacc).

It takes Java-like code as input and checks whether the syntax is valid.
The goal is to understand how compilers work at a basic level, without actually compiling the code.

---

## Features

The parser supports the following Java constructs:

* **Enums**
  Example: `enum Color { RED, GREEN, BLUE }`

* **Exception Handling**
  Checks proper `try-catch` structure

* **Method Overloading**
  Allows valid overloading and detects duplicate methods

* **Lambda Expressions**
  Supports expressions like `(a, b) -> { return a + b; }`

* **Generics**
  Handles simple generic declarations like `<T>`

---

## Project Structure

```
MiniJava/
├── lexer.py      # Token definitions
├── parser.py     # Grammar rules using PLY
├── main.py       # Runs the program
```

---

## Requirements

Install PLY before running:

```bash
pip install ply
```

---

## How It Works

* `lexer.py` → breaks input into tokens
* `parser.py` → applies grammar rules to check syntax
* `main.py` → takes input and shows result

You can enter multiple lines of code and end input with `END`.

---

## Example

### Valid Input

```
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
```

Output:

```
Valid MiniJava construct
```

---

### Duplicate Method Example

```
class MathOps {
    public int add(int a, int b) { return a + b; }
    public int add(int a, int b) { return a - b; }
}
```

Output:

```
Duplicate method definition: add(int, int)
Valid MiniJava construct
```

---

## What I Learned

* Basics of lexical analysis and parsing
* How grammar rules are defined using PLY
* How compilers check syntax before execution
* Use of simple symbol tables for validation

---

## Conclusion

This project is a basic implementation of a compiler frontend.
It focuses only on syntax checking, but gives a good idea of how real compilers process code.
