"""Entrada da aplicação: autenticação e perfil financeiro isolado."""
import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer
from PySide6.QtGui import QIcon
from repositorio import Repositorio
from telas.login import Login
from telas.principal import Principal


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Orçamento Pessoal Pro")
    # Permite retornar ao login após fechar a janela principal no logout.
    app.setQuitOnLastWindowClosed(False)

    icon_path = Path(__file__).with_name("orcamento_pessoal_pro_icon.ico")
    if not icon_path.exists():
        icon_path = Path(__file__).with_name("orcamento_pessoal_pro_icon.png")
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))

    janela_atual = {"janela": None}

    def abrir_login():
        login = Login()
        if login.exec() != Login.DialogCode.Accepted:
            app.quit()
            return

        uid, nome = login.usuario
        dados = Path(__file__).with_name("perfis")
        dados.mkdir(exist_ok=True)
        repo = Repositorio(dados / f"perfil_{uid}.db")

        janela = Principal(repo, nome)
        janela_atual["janela"] = janela
        janela.logout_requested.connect(lambda: voltar_login(janela))
        janela.show()

    def voltar_login(janela):
        janela.close()
        janela_atual["janela"] = None
        QTimer.singleShot(0, abrir_login)

    abrir_login()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
