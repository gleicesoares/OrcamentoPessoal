"""Conexão e criação do banco SQLite."""
import sqlite3
from pathlib import Path

def conectar(caminho=None):
    """Cria conexão com integridade referencial habilitada."""
    arquivo = Path(caminho) if caminho else Path(__file__).with_name("orcamento.db")
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(arquivo)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

def inicializar(caminho=None):
    """Cria tabelas e categorias padrão sem sobrescrever dados."""
    with conectar(caminho) as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS categorias(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          nome TEXT NOT NULL COLLATE NOCASE UNIQUE,
          tipo TEXT NOT NULL CHECK(tipo IN ('receita','despesa')));
        CREATE TABLE IF NOT EXISTS lancamentos(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          descricao TEXT NOT NULL,
          valor_centavos INTEGER NOT NULL CHECK(valor_centavos>0),
          data TEXT NOT NULL,
          tipo TEXT NOT NULL CHECK(tipo IN ('receita','despesa')),
          categoria_id INTEGER NOT NULL REFERENCES categorias(id));
        CREATE TABLE IF NOT EXISTS orcamentos(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          categoria_id INTEGER NOT NULL REFERENCES categorias(id) ON DELETE CASCADE,
          ano INTEGER NOT NULL,
          mes INTEGER NOT NULL CHECK(mes BETWEEN 1 AND 12),
          limite_centavos INTEGER NOT NULL CHECK(limite_centavos>0),
          UNIQUE(categoria_id,ano,mes));
        CREATE TABLE IF NOT EXISTS tarefas_kanban(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          titulo TEXT NOT NULL,
          descricao TEXT NOT NULL DEFAULT '',
          status TEXT NOT NULL DEFAULT 'A fazer' CHECK(status IN ('A fazer','Em andamento','Concluído')),
          criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
        CREATE INDEX IF NOT EXISTS idx_lancamentos_data ON lancamentos(data);
        CREATE INDEX IF NOT EXISTS idx_kanban_status ON tarefas_kanban(status);
        """)
        conn.executemany("INSERT OR IGNORE INTO categorias(nome,tipo) VALUES (?,?)", [
          ("Salário","receita"),("Freelance","receita"),("Investimentos","receita"),
          ("Moradia","despesa"),("Alimentação","despesa"),("Transporte","despesa"),
          ("Saúde","despesa"),("Lazer","despesa"),("Contas","despesa"),
          ("Educação","despesa"),("Outros","despesa")])
