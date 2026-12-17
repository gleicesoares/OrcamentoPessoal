"""Widgets reutilizáveis para o dashboard."""
from PySide6.QtWidgets import QFrame,QVBoxLayout,QLabel
def card(titulo,valor,legenda,cor):
    """Cria cartão visual de indicador."""
    f=QFrame(); f.setObjectName("panel"); l=QVBoxLayout(f); l.setContentsMargins(17,14,17,14)
    a=QLabel(titulo.upper()); a.setObjectName("muted"); a.setStyleSheet("font-size:11px;font-weight:700;letter-spacing:1px")
    b=QLabel(valor); b.setStyleSheet(f"font-size:24px;font-weight:800;color:{cor}")
    c=QLabel(legenda); c.setObjectName("muted")
    l.addWidget(a); l.addWidget(b); l.addWidget(c)
    return f
