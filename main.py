"""Entrada da aplicação: autenticação, perfis e retorno ao login após logout."""
import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon
from repositorio import Repositorio
from telas.login import Login
from telas.principal import Principal


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Orçamento Pessoal Pro")
    # Mantém a aplicação ativa quando a janela principal fecha para logout.
    app.setQuitOnLastWindowClosed(False)

    icon_path = Path(__file__).with_name("orcamento_pessoal_pro_icon.ico")
    if not icon_path.exists():
        icon_path = Path(__file__).with_name("orcamento_pessoal_pro_icon.png")
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))

    dados = Path(__file__).with_name("perfis")
    dados.mkdir(exist_ok=True)
    janela_atual = None

    def mostrar_login():
        nonlocal janela_atual
        login = Login()
        if login.exec() != Login.DialogCode.Accepted:
            app.quit()
            return
        uid, nome = login.usuario[:2]
        repo = Repositorio(dados / f"perfil_{uid}.db")
        janela_atual = Principal(repo, nome)
        janela_atual.logout_requested.connect(mostrar_login)
        janela_atual.show()

    mostrar_login()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
