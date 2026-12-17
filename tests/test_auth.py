import autenticacao
import pytest

def test_criar_e_autenticar(monkeypatch,tmp_path):
    monkeypatch.setattr(autenticacao,'DB',tmp_path/'users.db')
    user=autenticacao.criar_usuario('Ana','ana@example.com','senhaSegura123')
    assert user[1]=='Ana'
    assert autenticacao.autenticar('ANA@example.com','senhaSegura123')==user[:2]
    assert autenticacao.autenticar('ana@example.com','errada') is None

def test_email_duplicado(monkeypatch,tmp_path):
    monkeypatch.setattr(autenticacao,'DB',tmp_path/'users.db')
    autenticacao.criar_usuario('Ana','ana@example.com','senhaSegura123')
    with pytest.raises(ValueError): autenticacao.criar_usuario('Outra','ANA@example.com','senhaSegura123')

def test_senha_curta(monkeypatch,tmp_path):
    monkeypatch.setattr(autenticacao,'DB',tmp_path/'users.db')
    with pytest.raises(ValueError): autenticacao.criar_usuario('Ana','ana@example.com','123')
