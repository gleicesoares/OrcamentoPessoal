"""Testes de recuperação, backup e relatório."""
import sqlite3
from autenticacao import criar_usuario, autenticar, recuperar_senha
from backup import criar_backup, restaurar_backup
from repositorio import Repositorio

def test_auth_and_recovery(tmp_path,monkeypatch):
    monkeypatch.setattr("autenticacao.DB",tmp_path/"users.db")
    user=criar_usuario("Teste","teste@example.com","senha1234")
    assert autenticar("teste@example.com","senha1234")[:2]==user[:2]
    code=user[2]
    recuperar_senha("teste@example.com",code,"novaSenha123")
    assert autenticar("teste@example.com","novaSenha123")[:2]==user[:2]

def test_backup_restore(tmp_path):
    db=tmp_path/"profile.db"; repo=Repositorio(db)
    cat=repo.categorias("despesa")[0]
    repo.adicionar_lancamento("Teste","10,00","2026-01-01","despesa",cat.id)
    backup=tmp_path/"backup.sqlite"; criar_backup(db,backup)
    repo.remover_lancamento(1)
    restaurar_backup(db,backup)
    assert len(Repositorio(db).lancamentos_mes(2026,1))==1

def test_backup_invalid(tmp_path):
    bad=tmp_path/"bad.sqlite"; bad.write_text("não é banco")
    db=tmp_path/"profile.db"; Repositorio(db)
    try: restaurar_backup(db,bad)
    except (sqlite3.DatabaseError,ValueError): pass
    else: assert False, "Esperava erro ao restaurar arquivo inválido"
