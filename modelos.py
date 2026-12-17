"""Modelos tipados da aplicação financeira."""
from dataclasses import dataclass
from datetime import date

@dataclass
class Categoria:
    """Categoria de receita ou despesa."""
    id: int
    nome: str
    tipo: str

@dataclass
class Lancamento:
    """Movimentação financeira armazenada no banco."""
    id: int
    descricao: str
    valor_centavos: int
    data: date
    tipo: str
    categoria_id: int
    categoria_nome: str
