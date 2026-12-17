"""Tela de login e criação de conta."""
from PySide6.QtWidgets import *
from PySide6.QtCore import Qt
from autenticacao import autenticar,criar_usuario,recuperar_senha

class Login(QDialog):
    """Login com opção de criar perfil pessoal."""
    def __init__(self):
        super().__init__(); self.usuario=None; self.setWindowTitle("Orçamento Pessoal Pro | Acesso"); self.setFixedSize(470,620)
        self.setStyleSheet('QDialog{background:#0B1020;color:#EDF3FF;font-family:"Segoe UI"} QLabel{color:#EDF3FF} QLineEdit{background:#151D31;border:1px solid #293650;border-radius:9px;padding:12px;color:#EDF3FF} QPushButton{background:#1C2740;border:1px solid #293650;border-radius:9px;padding:7px 10px;color:#EDF3FF;font-weight:600;min-height:30px;max-height:38px} QPushButton#go{background:#00D5E8;color:#0B1020;border:0} QLabel#muted{color:#9AA8C2}')
        l=QVBoxLayout(self); l.setContentsMargins(34,32,34,30); l.setSpacing(13)
        brand=QLabel("◈  FINANCE"); brand.setStyleSheet("font-size:20px;font-weight:900;color:#00D5E8;letter-spacing:2px"); l.addWidget(brand)
        title=QLabel("Bem-vinda(o)"); title.setStyleSheet("font-size:28px;font-weight:800"); l.addWidget(title)
        sub=QLabel("Entre na sua conta ou crie um perfil para começar."); sub.setObjectName("muted"); l.addWidget(sub); l.addSpacing(12)
        l.addWidget(QLabel("E-mail")); self.email=QLineEdit(); self.email.setPlaceholderText("voce@email.com"); l.addWidget(self.email)
        l.addWidget(QLabel("Senha")); self.senha=QLineEdit(); self.senha.setEchoMode(QLineEdit.EchoMode.Password); self.senha.setPlaceholderText("Sua senha"); l.addWidget(self.senha)
        self.nome=QLineEdit(); self.nome.setPlaceholderText("Nome para seu perfil"); self.nome.hide(); l.addWidget(self.nome)
        self.btn=QPushButton("Entrar"); self.btn.setObjectName("go"); self.btn.clicked.connect(self.entrar); l.addWidget(self.btn)
        self.toggle=QPushButton("Criar uma conta nova"); self.toggle.clicked.connect(self.alternar); l.addWidget(self.toggle)
        self.recover=QPushButton("Recuperar senha com código"); self.recover.clicked.connect(self.recuperar); l.addWidget(self.recover)
        hint=QLabel("Seus dados financeiros ficam em um arquivo SQLite separado por perfil."); hint.setObjectName("muted"); hint.setWordWrap(True); l.addStretch(); l.addWidget(hint)
        self.modo_criar=False
    def alternar(self):
        self.modo_criar=not self.modo_criar; self.nome.setVisible(self.modo_criar)
        self.btn.setText("Criar conta" if self.modo_criar else "Entrar")
        self.toggle.setText("Já tenho uma conta" if self.modo_criar else "Criar uma conta nova")
    def entrar(self):
        try:
            if self.modo_criar:
                self.usuario=criar_usuario(self.nome.text(),self.email.text(),self.senha.text())
                QMessageBox.information(self,"Código de recuperação",
                    f"Guarde este código em local seguro. Ele será mostrado apenas agora:\n\n{self.usuario[2]}\n\nNão compartilhe com ninguém.")
                self.usuario=self.usuario[:2]
            else: self.usuario=autenticar(self.email.text(),self.senha.text())
            if not self.usuario: raise ValueError("E-mail ou senha incorretos.")
            self.accept()
        except Exception as e: QMessageBox.warning(self,"Acesso",str(e))

    def recuperar(self):
        """Abre fluxo local de recuperação por código de segurança."""
        dlg=QDialog(self); dlg.setWindowTitle("Recuperar senha"); dlg.setFixedWidth(390)
        form=QFormLayout(dlg); email=QLineEdit(); code=QLineEdit(); nova=QLineEdit(); nova.setEchoMode(QLineEdit.EchoMode.Password)
        email.setPlaceholderText("E-mail da conta"); code.setPlaceholderText("XXXX-XXXX-XXXX-XXXX"); nova.setPlaceholderText("Nova senha (8+ caracteres)")
        form.addRow("E-mail",email); form.addRow("Código de recuperação",code); form.addRow("Nova senha",nova)
        btn=QPushButton("Redefinir senha"); form.addRow(btn)
        def salvar():
            try:
                recuperar_senha(email.text(),code.text(),nova.text())
                QMessageBox.information(dlg,"Senha atualizada","Sua senha foi redefinida."); dlg.accept()
            except Exception as e: QMessageBox.warning(dlg,"Recuperação",str(e))
        btn.clicked.connect(salvar); dlg.exec()
