"""Autenticação de usuários com hash PBKDF2 e banco central separado."""
import sqlite3, secrets, hashlib, hmac
from pathlib import Path

DB = Path(__file__).with_name("usuarios.db")
ITERACOES = 240_000

def conectar():
    c=sqlite3.connect(DB)
    c.execute("""CREATE TABLE IF NOT EXISTS usuarios(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        email TEXT NOT NULL COLLATE NOCASE UNIQUE,
        salt BLOB NOT NULL,
        senha_hash BLOB NOT NULL,
        criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,\n        recovery_salt BLOB, recovery_hash BLOB)""")
    cols={r[1] for r in c.execute("PRAGMA table_info(usuarios)").fetchall()}
    if "recovery_salt" not in cols: c.execute("ALTER TABLE usuarios ADD COLUMN recovery_salt BLOB")
    if "recovery_hash" not in cols: c.execute("ALTER TABLE usuarios ADD COLUMN recovery_hash BLOB")
    c.commit()
    return c

def criar_usuario(nome,email,senha):
    nome=nome.strip(); email=email.strip().lower()
    if not nome: raise ValueError("Informe seu nome.")
    if "@" not in email or "." not in email.split("@")[-1]: raise ValueError("Informe um e-mail válido.")
    if len(senha)<8: raise ValueError("A senha deve ter pelo menos 8 caracteres.")
    salt=secrets.token_bytes(16)
    recovery_code="-".join(secrets.token_hex(2).upper() for _ in range(4))
    recovery_salt=secrets.token_bytes(16)
    recovery_hash=hashlib.pbkdf2_hmac("sha256",recovery_code.encode(),recovery_salt,ITERACOES)
    digest=hashlib.pbkdf2_hmac("sha256",senha.encode(),salt,ITERACOES)
    try:
        with conectar() as c:
            cur=c.execute("INSERT INTO usuarios(nome,email,salt,senha_hash,recovery_salt,recovery_hash) VALUES (?,?,?,?,?,?)",(nome,email,salt,digest,recovery_salt,recovery_hash))
            return cur.lastrowid,nome,recovery_code
    except sqlite3.IntegrityError as e:
        raise ValueError("Já existe uma conta com esse e-mail.") from e

def autenticar(email,senha):
    email=email.strip().lower()
    with conectar() as c:
        row=c.execute("SELECT id,nome,salt,senha_hash FROM usuarios WHERE email=?",(email,)).fetchone()
    if not row:
        # Hash de custo semelhante para reduzir diferença temporal simples.
        hashlib.pbkdf2_hmac("sha256",senha.encode(),b"orcam-profile-dummy",ITERACOES)
        return None
    digest=hashlib.pbkdf2_hmac("sha256",senha.encode(),row[2],ITERACOES)
    if not hmac.compare_digest(digest,row[3]): return None
    return row[0],row[1]


def recuperar_senha(email,codigo,nova_senha):
    """Redefine senha usando código de recuperação entregue ao criar a conta."""
    if len(nova_senha)<8:
        raise ValueError("A nova senha deve ter pelo menos 8 caracteres.")
    with conectar() as c:
        row=c.execute("SELECT id,recovery_salt,recovery_hash FROM usuarios WHERE email=?",(email.strip().lower(),)).fetchone()
    if not row or not row[1] or not row[2]:
        raise ValueError("E-mail ou código de recuperação inválido.")
    candidate=hashlib.pbkdf2_hmac("sha256",codigo.strip().upper().encode(),row[1],ITERACOES)
    if not hmac.compare_digest(candidate,row[2]):
        raise ValueError("E-mail ou código de recuperação inválido.")
    salt=secrets.token_bytes(16)
    digest=hashlib.pbkdf2_hmac("sha256",nova_senha.encode(),salt,ITERACOES)
    with conectar() as c:
        c.execute("UPDATE usuarios SET salt=?,senha_hash=? WHERE id=?",(salt,digest,row[0]))
    return True
