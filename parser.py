"""
parser.py  –  PLY grammar for Mini-Java.

Upgrades over the original:
  1. AST generation  – every rule returns an ASTNode (see ast_nodes.py).
  2. Error recovery  – p_error uses the 'error' token + resync so parsing
                       continues after a bad statement; multiple errors are
                       collected and reported at the end.
  3. Line numbers    – every node records the source line from p.lineno(N).
"""

import ply.yacc as yacc
from lexer import tokens
from ast_nodes import ASTNode

# ── Error collection ──────────────────────────────────────────────────────────
_errors = []   # list of (line, message) tuples

def get_errors():
    return list(_errors)

def reset_errors():
    _errors.clear()

# ── Symbol table (method overloading) ─────────────────────────────────────────
method_table = {}

def reset_method_table():
    method_table.clear()

# ═════════════════════════════════════════════════════════════════════════════
# Grammar Rules
# ═════════════════════════════════════════════════════════════════════════════

# ── Top-level program ─────────────────────────────────────────────────────────

def p_program(p):
    'program : construct_list'
    p[0] = ASTNode("Program", children=p[1], line=1)


def p_construct_list_single(p):
    'construct_list : construct'
    p[0] = [p[1]]

def p_construct_list_multi(p):
    'construct_list : construct construct_list'
    p[0] = [p[1]] + p[2]


def p_construct(p):
    '''construct : enum_decl
                 | generic_decl
                 | try_catch
                 | lambda_expr
                 | method_list
                 | var_decl'''
    p[0] = p[1]

# ── Enum Declaration ──────────────────────────────────────────────────────────

def p_enum_decl(p):
    'enum_decl : ENUM ID LBRACE id_list RBRACE'
    p[0] = ASTNode("EnumDecl", children=p[4], value=p[2], line=p.lineno(1))

def p_id_list_single(p):
    'id_list : ID'
    p[0] = [ASTNode("EnumConstant", value=p[1], line=p.lineno(1))]

def p_id_list_multi(p):
    'id_list : ID COMMA id_list'
    p[0] = [ASTNode("EnumConstant", value=p[1], line=p.lineno(1))] + p[3]

# ── Generic Class Declaration ─────────────────────────────────────────────────

def p_generic_decl_public(p):
    'generic_decl : PUBLIC CLASS ID generic_params LBRACE method_list RBRACE'
    params = [p[4]] if p[4] else []
    p[0] = ASTNode("ClassDecl",
                   children=params + p[6],
                   value=p[3],
                   line=p.lineno(2))

def p_generic_decl_plain(p):
    'generic_decl : CLASS ID LBRACE method_list RBRACE'
    p[0] = ASTNode("ClassDecl", children=p[4], value=p[2], line=p.lineno(1))

def p_generic_params_empty(p):
    'generic_params :'
    p[0] = None

def p_generic_params_type(p):
    'generic_params : LT ID GT'
    p[0] = ASTNode("TypeParam", value=p[2], line=p.lineno(1))

# ── Method List ───────────────────────────────────────────────────────────────

def p_method_list_single(p):
    'method_list : method_decl'
    p[0] = [p[1]]

def p_method_list_multi(p):
    'method_list : method_decl method_list'
    p[0] = [p[1]] + p[2]

# ── Method Declaration (with overloading check) ───────────────────────────────

def p_method_decl(p):
    '''method_decl : PUBLIC VOID   ID LPAREN param_list RPAREN LBRACE stmt_list RBRACE
                   | PUBLIC INT    ID LPAREN param_list RPAREN LBRACE stmt_list RBRACE
                   | PUBLIC STRING ID LPAREN param_list RPAREN LBRACE stmt_list RBRACE
                   | PUBLIC STATIC VOID   ID LPAREN param_list RPAREN LBRACE stmt_list RBRACE
                   | PUBLIC STATIC INT    ID LPAREN param_list RPAREN LBRACE stmt_list RBRACE
                   | PUBLIC STATIC STRING ID LPAREN param_list RPAREN LBRACE stmt_list RBRACE
                   | INT    ID LPAREN param_list RPAREN LBRACE stmt_list RBRACE
                   | STRING ID LPAREN param_list RPAREN LBRACE stmt_list RBRACE'''

    # Normalize positions to support optional `static` after `public`.
    if p[1] == 'public':
        if len(p) > 9 and p[2] == 'static':
            # form: PUBLIC STATIC <ret> <name> ( params ) { body }
            ret_type    = p[3]
            method_name = p[4]
            params      = p[6] if isinstance(p[6], list) else []
            body        = p[9]
            line        = p.lineno(1)
        else:
            # form: PUBLIC <ret> <name> ( params ) { body }
            ret_type    = p[2]
            method_name = p[3]
            params      = p[5] if isinstance(p[5], list) else []
            body        = p[8]
            line        = p.lineno(1)
    else:
        ret_type    = p[1]
        method_name = p[2]
        params      = p[4] if isinstance(p[4], list) else []
        body        = p[7]
        line        = p.lineno(1)

    # Overloading check
    param_types = tuple(n.value for n in params if isinstance(n, ASTNode))
    if method_name not in method_table:
        method_table[method_name] = [param_types]
    else:
        if param_types in method_table[method_name]:
            sig = f"{method_name}({', '.join(param_types)})"
            msg = f"Duplicate method definition: {sig}"
            print(f"  [Semantic] Line {line}: {msg}")
            _errors.append((line, msg))
        else:
            method_table[method_name].append(param_types)

    return_type_node = ASTNode("ReturnType", value=ret_type, line=line)
    params_node      = ASTNode("Params",     children=params, line=line)
    body_node        = ASTNode("Body",       children=body,   line=line)

    p[0] = ASTNode("MethodDecl",
                   children=[return_type_node, params_node, body_node],
                   value=method_name,
                   line=line)

# ── Parameter Lists ───────────────────────────────────────────────────────────

def p_param_list_empty(p):
    'param_list :'
    p[0] = []

def p_param_list_single(p):
    'param_list : type ID'
    p[0] = [ASTNode("Param", value=p[2],
                    children=[ASTNode("Type", value=p[1], line=p.lineno(1))],
                    line=p.lineno(1))]

def p_param_list_multi(p):
    'param_list : type ID COMMA param_list'
    node = ASTNode("Param", value=p[2],
                   children=[ASTNode("Type", value=p[1], line=p.lineno(1))],
                   line=p.lineno(1))
    p[0] = [node] + p[4]

# ── Type ──────────────────────────────────────────────────────────────────────

def p_type(p):
    '''type : INT
            | STRING
            | ID
            | INT LBRACK RBRACK
            | STRING LBRACK RBRACK
            | ID LBRACK RBRACK'''
    # Support array types like `String[]` by returning a string with []
    if len(p) == 2:
        p[0] = p[1]
    else:
        p[0] = f"{p[1]}[]"

# ── Statement Lists ───────────────────────────────────────────────────────────

def p_stmt_list_single(p):
    'stmt_list : stmt'
    p[0] = [p[1]] if p[1] is not None else []

def p_stmt_list_multi(p):
    'stmt_list : stmt stmt_list'
    head = [p[1]] if p[1] is not None else []
    p[0] = head + p[2]

# ── Statements ────────────────────────────────────────────────────────────────

def p_stmt_return_void(p):
    'stmt : RETURN SEMICOLON'
    p[0] = ASTNode("ReturnStmt", line=p.lineno(1))

def p_stmt_return_id(p):
    'stmt : RETURN ID SEMICOLON'
    p[0] = ASTNode("ReturnStmt",
                   children=[ASTNode("Identifier", value=p[2], line=p.lineno(2))],
                   line=p.lineno(1))

def p_stmt_assign_id(p):
    'stmt : ID ASSIGN ID SEMICOLON'
    p[0] = ASTNode("AssignStmt",
                   children=[ASTNode("Identifier", value=p[3], line=p.lineno(3))],
                   value=p[1], line=p.lineno(1))

def p_stmt_assign_num(p):
    'stmt : ID ASSIGN NUMBER SEMICOLON'
    p[0] = ASTNode("AssignStmt",
                   children=[ASTNode("NumberLiteral", value=p[3], line=p.lineno(3))],
                   value=p[1], line=p.lineno(1))

def p_stmt_assign_str(p):
    'stmt : ID ASSIGN STRING_LITERAL SEMICOLON'
    p[0] = ASTNode("AssignStmt",
                   children=[ASTNode("StringLiteral", value=p[3], line=p.lineno(3))],
                   value=p[1], line=p.lineno(1))

def p_stmt_assign_lambda_var(p):
    'stmt : VAR ASSIGN lambda_expr SEMICOLON'
    p[0] = ASTNode("VarAssignStmt",
                   children=[p[3]],
                   value="var", line=p.lineno(1))

def p_stmt_assign_lambda_id(p):
    'stmt : ID ASSIGN lambda_expr SEMICOLON'
    p[0] = ASTNode("VarAssignStmt",
                   children=[p[3]],
                   value=p[1], line=p.lineno(1))

def p_stmt_method_call(p):
    'stmt : method_call SEMICOLON'
    p[0] = p[1]

# ── Error recovery inside statement lists ────────────────────────────────────
# When the parser sees a bad token inside a body it skips to the next ';'
# so parsing can continue with the next statement.

def p_stmt_error(p):
    'stmt : error SEMICOLON'
    # error was already recorded in p_error; just produce a placeholder node
    p[0] = ASTNode("ErrorStmt", line=p.lineno(1))

# ── Method Calls ──────────────────────────────────────────────────────────────

def p_method_call_2(p):
    'method_call : ID DOT ID LPAREN param_call_list RPAREN'
    callee = ASTNode("Callee", value=f"{p[1]}.{p[3]}", line=p.lineno(1))
    args   = ASTNode("Args",   children=p[5],           line=p.lineno(1))
    p[0]   = ASTNode("MethodCall", children=[callee, args], line=p.lineno(1))

def p_method_call_3(p):
    'method_call : ID DOT ID DOT ID LPAREN param_call_list RPAREN'
    callee = ASTNode("Callee", value=f"{p[1]}.{p[3]}.{p[5]}", line=p.lineno(1))
    args   = ASTNode("Args",   children=p[7],                  line=p.lineno(1))
    p[0]   = ASTNode("MethodCall", children=[callee, args], line=p.lineno(1))

def p_param_call_list_empty(p):
    'param_call_list :'
    p[0] = []

def p_param_call_list_id(p):
    'param_call_list : ID'
    p[0] = [ASTNode("Arg", value=p[1], line=p.lineno(1))]

def p_param_call_list_id_more(p):
    'param_call_list : ID COMMA param_call_list'
    p[0] = [ASTNode("Arg", value=p[1], line=p.lineno(1))] + p[3]

def p_param_call_list_num(p):
    'param_call_list : NUMBER'
    p[0] = [ASTNode("Arg", value=p[1], line=p.lineno(1))]

def p_param_call_list_str(p):
    'param_call_list : STRING_LITERAL'
    p[0] = [ASTNode("Arg", value=p[1], line=p.lineno(1))]

# ── Lambda Expressions ────────────────────────────────────────────────────────

def p_lambda_expr(p):
    'lambda_expr : LPAREN param_list RPAREN ARROW LBRACE stmt_list RBRACE'
    params_node = ASTNode("LambdaParams", children=p[2], line=p.lineno(1))
    body_node   = ASTNode("LambdaBody",   children=p[6], line=p.lineno(1))
    p[0] = ASTNode("LambdaExpr", children=[params_node, body_node], line=p.lineno(1))

# ── Variable Declarations (outside methods) ───────────────────────────────────

def p_var_decl(p):
    'var_decl : VAR ID ASSIGN lambda_expr SEMICOLON'
    p[0] = ASTNode("VarDecl", children=[p[4]], value=p[2], line=p.lineno(1))

# ── Try-Catch ─────────────────────────────────────────────────────────────────

def p_try_catch(p):
    'try_catch : TRY LBRACE stmt_list RBRACE CATCH LPAREN ID ID RPAREN LBRACE stmt_list RBRACE'
    try_body    = ASTNode("TryBody",   children=p[3], line=p.lineno(1))
    exc_type    = ASTNode("ExcType",   value=p[7],    line=p.lineno(7))
    exc_var     = ASTNode("ExcVar",    value=p[8],    line=p.lineno(8))
    catch_body  = ASTNode("CatchBody", children=p[11], line=p.lineno(5))
    p[0] = ASTNode("TryCatch",
                   children=[try_body, exc_type, exc_var, catch_body],
                   line=p.lineno(1))

# ═════════════════════════════════════════════════════════════════════════════
# Error handling  (with recovery)
# ═════════════════════════════════════════════════════════════════════════════

def p_error(p):
    if p:
        line = p.lineno
        msg  = f"Unexpected token '{p.value}' ({p.type})"
        print(f"  [Syntax]  Line {line}: {msg}")
        _errors.append((line, msg))
        # Discard the offending token and let PLY try to resync
        # Use the module-level parser object (created below) to clear error state
        try:
            parser.errok()
        except NameError:
            # If parser is not yet assigned, ignore — PLY will set it later
            pass
    else:
        msg = "Unexpected end of input"
        print(f"  [Syntax]  {msg}")
        _errors.append((None, msg))


parser = yacc.yacc()