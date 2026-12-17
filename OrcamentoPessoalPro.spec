# PyInstaller spec: use `pyinstaller --noconfirm OrcamentoPessoalPro.spec`
from PyInstaller.utils.hooks import collect_submodules
a = Analysis(['main.py'], pathex=[], binaries=[], datas=[('telas','telas'), ('orcamento_pessoal_pro_icon.ico','.'), ('orcamento_pessoal_pro_icon.png','.')],
             hiddenimports=collect_submodules('PySide6'), hookspath=[], hooksconfig={},
             runtime_hooks=[], excludes=[], noarchive=False)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], name='OrcamentoPessoalPro', icon='orcamento_pessoal_pro_icon.ico',
          debug=False, bootloader_ignore_signals=False, strip=False, upx=True,
          console=False, disable_windowed_traceback=False)
