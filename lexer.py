import ply.lex as lex

# Reserved Keywords
reserved = {
    'enum':    'ENUM',
    'try':     'TRY',
    'catch':   'CATCH',
    'throw':   'THROW',
    'throws':  'THROWS',
    'new':     'NEW',
    'return':  'RETURN',
    'public':  'PUBLIC',
    'static':  'STATIC',
    'void':    'VOID',
    'int':     'INT',
    'string':  'STRING',
    'var':     'VAR',
    'class':   'CLASS'
}

# Token List
tokens = [
    'ID', 'NUMBER', 'STRING_LITERAL',
    'LBRACE', 'RBRACE', 'LPAREN', 'RPAREN',
    'LT', 'GT', 'COMMA', 'SEMICOLON', 'ASSIGN', 'ARROW', 'DOT',
    'LBRACK', 'RBRACK'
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
t_LBRACK    = r'\['
t_RBRACK    = r'\]'

# Complex Tokens

def t_ID(t):
    r'[A-Za-z_][A-Za-z0-9_]*'
    t.type = reserved.get(t.value, 'ID')
    return t

def t_NUMBER(t):
    r'\d+'
    t.value = int(t.value)
    return t

def t_STRING_LITERAL(t):
    r'\"([^\\\n]|(\\.))*?\"'
    t.value = str(t.value)
    return t

# Ignore whitespace and inline comments
t_ignore = ' \t\r'
t_ignore_COMMENT = r'\/\/.*'

# Line + column tracking
def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)
    t.lexer.linestart = t.lexpos + len(t.value)

def t_error(t):
    col = _column(t.lexer, t)
    print(f"  [Lexer] Line {t.lexer.lineno}, Col {col}: Illegal character '{t.value[0]}'")
    t.lexer.skip(1)

def _column(lexer, token):
    """Return 1-based column number of a token."""
    return token.lexpos - getattr(lexer, 'linestart', 0) + 1

# Build the lexer
lexer = lex.lex()
lexer.linestart = 0   # byte offset of the start of the current line