"""Testes de regras de negócio e persistência."""
import pytest
from repositorio import Repositorio
@pytest.fixture
def repo(tmp_path): return Repositorio(tmp_path/"teste.db")
def categoria(repo,nome="Mercado",tipo="despesa"):
    repo.adicionar_categoria(nome,tipo); return next(c.id for c in repo.categorias(tipo) if c.nome==nome)
def test_valores_br():
    assert Repositorio.validar_valor("12,50")==1250
    assert Repositorio.validar_valor("1.234,50")==123450
@pytest.mark.parametrize("v",["0","-5","texto","","1,999"])
def test_valor_invalido(v):
    with pytest.raises(ValueError): Repositorio.validar_valor(v)
def test_crud_e_resumo(repo):
    c=categoria(repo); repo.adicionar_lancamento("Mercado","100,00","2026-12-10","despesa",c)
    assert repo.resumo_mes(2026,12)==(0,10000,-10000)
    repo.editar_lancamento(1,"Compras","50,00","2026-12-11","despesa",c)
    assert repo.resumo_mes(2026,12)==(0,5000,-5000)
def test_categoria_duplicada(repo):
    categoria(repo)
    with pytest.raises(ValueError): repo.adicionar_categoria("mercado","despesa")
def test_categoria_em_uso(repo):
    c=categoria(repo); repo.adicionar_lancamento("Item","10,00","2026-12-01","despesa",c)
    with pytest.raises(ValueError): repo.remover_categoria(c)
def test_categoria_tipo(repo):
    c=categoria(repo,tipo="receita")
    with pytest.raises(ValueError): repo.adicionar_lancamento("Item","10,00","2026-12-01","despesa",c)
def test_virada_ano(repo):
    c=categoria(repo); repo.adicionar_lancamento("Dez","10,00","2026-12-31","despesa",c); repo.adicionar_lancamento("Jan","20,00","2027-01-01","despesa",c)
    assert len(repo.lancamentos_mes(2026,12))==1 and len(repo.lancamentos_mes(2027,1))==1
def test_orcamento_alerta(repo):
    c=categoria(repo); repo.salvar_orcamento(c,2026,12,"100,00"); repo.adicionar_lancamento("Gasto","110,00","2026-12-05","despesa",c)
    assert repo.orcamentos_mes(2026,12)[0]["gasto"]==11000
