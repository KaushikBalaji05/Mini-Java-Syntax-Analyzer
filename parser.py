import ply.yacc as yacc
from lexer import tokens

# Symbol Table for Method Overloading
method_table = {}

# Grammar Rules

def p_program(p):
    'program : construct_list'
    print("Valid Java construct")

def p_construct_list(p):
    '''construct_list : construct
                      | construct construct_list'''

def p_construct(p):
    '''construct : enum_decl
                 | generic_decl
                 | try_catch
                 | lambda_expr
                 | method_list
                 | var_decl'''

# Enum Declaration
def p_enum_decl(p):
    'enum_decl : ENUM ID LBRACE id_list RBRACE'

def p_id_list(p):
    '''id_list : ID
               | ID COMMA id_list'''

# Generic Class Declaration
def p_generic_decl(p):
    '''generic_decl : PUBLIC CLASS ID generic_params LBRACE method_list RBRACE
                    | CLASS ID LBRACE method_list RBRACE'''

def p_generic_params(p):
    '''generic_params :
                      | LT ID GT'''

# Method List
def p_method_list(p):
    '''method_list : method_decl
                   | method_decl method_list'''

# Method Declaration (with Overloading Check)
def p_method_decl(p):
    '''method_decl : PUBLIC VOID ID LPAREN param_list RPAREN LBRACE stmt_list RBRACE
                   | PUBLIC INT ID LPAREN param_list RPAREN LBRACE stmt_list RBRACE
                   | PUBLIC STRING ID LPAREN param_list RPAREN LBRACE stmt_list RBRACE
                   | INT ID LPAREN param_list RPAREN LBRACE stmt_list RBRACE
                   | STRING ID LPAREN param_list RPAREN LBRACE stmt_list RBRACE'''

    # Extract method name and parameters
    if p[1] == 'public':
        method_name = p[3]
        params = p[5]
    else:
        method_name = p[2]
        params = p[4]

    if not isinstance(params, list):
        params = []

    # Build method signature
    param_signature = tuple(params)
    if method_name not in method_table:
        method_table[method_name] = [param_signature]
    else:
        if param_signature in method_table[method_name]:
            print(f"Duplicate method definition: {method_name}({', '.join(params)})")
        else:
            method_table[method_name].append(param_signature)

# Parameter Lists
def p_param_list(p):
    '''param_list :
                  | type ID
                  | type ID COMMA param_list'''
    if len(p) == 1:
        p[0] = []
    elif len(p) == 3:
        p[0] = [p[1]]
    else:
        p[0] = [p[1]] + p[4]

# Type Definitions
def p_type(p):
    '''type : INT
            | STRING
            | ID'''
    p[0] = p[1]

# Statement Lists
def p_stmt_list(p):
    '''stmt_list : stmt
                 | stmt stmt_list'''

# Statements
def p_stmt(p):
    '''stmt : RETURN SEMICOLON
            | RETURN ID SEMICOLON
            | ID ASSIGN ID SEMICOLON
            | ID ASSIGN NUMBER SEMICOLON
            | ID ASSIGN STRING_LITERAL SEMICOLON
            | VAR ASSIGN lambda_expr SEMICOLON
            | ID ASSIGN lambda_expr SEMICOLON
            | method_call SEMICOLON'''

# Method Calls (simple)
def p_method_call(p):
    '''method_call : ID DOT ID LPAREN param_call_list RPAREN
                   | ID DOT ID DOT ID LPAREN param_call_list RPAREN'''

def p_param_call_list(p):
    '''param_call_list :
                       | ID
                       | ID COMMA param_call_list
                       | NUMBER
                       | STRING_LITERAL'''

# Lambda Expressions
def p_lambda_expr(p):
    'lambda_expr : LPAREN param_list RPAREN ARROW LBRACE stmt_list RBRACE'

# Variable Declarations (outside methods)
def p_var_decl(p):
    'var_decl : VAR ID ASSIGN lambda_expr SEMICOLON'

# Try-Catch (Exception Handling)
def p_try_catch(p):
    'try_catch : TRY LBRACE stmt_list RBRACE CATCH LPAREN ID ID RPAREN LBRACE stmt_list RBRACE'

# Error Handling
def p_error(p):
    if p:
        print(f"Syntax error near '{p.value}'")
    else:
        print("Syntax error at end of input")

parser = yacc.yacc()
