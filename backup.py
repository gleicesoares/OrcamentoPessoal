"""Backup e restauração do arquivo SQLite do perfil."""
import sqlite3, shutil
from pathlib import Path

def criar_backup(db_path,destino):
    """Cria snapshot consistente do SQLite, inclusive WAL, via backup API."""
    origem=sqlite3.connect(str(db_path)); alvo=sqlite3.connect(str(destino))
    try: origem.backup(alvo)
    finally: alvo.close(); origem.close()

def restaurar_backup(db_path,origem):
    """Valida integridade do backup e substitui o banco do perfil."""
    teste=sqlite3.connect(str(origem))
    try:
        result=teste.execute("PRAGMA integrity_check").fetchone()[0]
        if result!="ok": raise ValueError("O arquivo selecionado não é um backup SQLite íntegro.")
    finally: teste.close()
    # Copiar para um arquivo temporário antes de substituir evita banco parcialmente gravado.
    temp=Path(str(db_path)+".restore.tmp"); shutil.copy2(origem,temp)
    check=sqlite3.connect(str(temp))
    try:
        if check.execute("PRAGMA integrity_check").fetchone()[0]!="ok": raise ValueError("Falha na validação do arquivo.")
    finally: check.close()
    shutil.move(temp,db_path)
