import ply.lex as lex

# Reserved Keywords
reserved = {
    'enum': 'ENUM',
    'try': 'TRY',
    'catch': 'CATCH',
    'throw': 'THROW',
    'throws': 'THROWS',
    'new': 'NEW',
    'return': 'RETURN',
    'public': 'PUBLIC',
    'static': 'STATIC',
    'void': 'VOID',
    'int': 'INT',
    'string': 'STRING',
    'var': 'VAR',
    'class': 'CLASS'
}

# Token List
tokens = [
    'ID', 'NUMBER', 'STRING_LITERAL',
    'LBRACE', 'RBRACE', 'LPAREN', 'RPAREN',
    'LT', 'GT', 'COMMA', 'SEMICOLON', 'ASSIGN', 'ARROW', 'DOT'
] + list(reserved.values())

# Regular Expressions for Simple Tokens
t_LBRACE    = r'\{'
t_RBRACE    = r'\}'
t_LPAREN    = r'\('
t_RPAREN    = r'\)'
t_LT        = r'\<'
t_GT        = r'\>'
t_COMMA     = r','
t_SEMICOLON = r';'
t_ASSIGN    = r'='
t_ARROW     = r'->'
t_DOT       = r'\.'

# Complex Tokens 
def t_ID(t):
    r'[A-Za-z_][A-Za-z0-9_]*'
    t.type = reserved.get(t.value, 'ID')  # Check for reserved keywords
    return t

def t_NUMBER(t):
    r'\d+'
    t.value = int(t.value)
    return t

def t_STRING_LITERAL(t):
    r'\"([^\\\n]|(\\.))*?\"'
    t.value = str(t.value)
    return t

# Ignore whitespace and comments
t_ignore = ' \t\r'
t_ignore_COMMENT = r'\/\/.*'

#Line tracking 
def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)

#Error Handling
def t_error(t):
    print(f"Illegal character '{t.value[0]}'")
    t.lexer.skip(1)

# Build the lexer
lexer = lex.lex()
