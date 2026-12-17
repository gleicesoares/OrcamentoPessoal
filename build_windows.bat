@echo off
setlocal
python -m pip install -r requirements.txt
python -m pip install pyinstaller
python -m PyInstaller --noconfirm --clean --windowed --name "OrcamentoPessoalPro" --icon "orcamento_pessoal_pro_icon.ico" --add-data "telas;telas" --add-data "orcamento_pessoal_pro_icon.ico;." --add-data "orcamento_pessoal_pro_icon.png;." main.py
echo.
echo Build concluido. O aplicativo esta em dist\OrcamentoPessoalPro\OrcamentoPessoalPro.exe
pause
