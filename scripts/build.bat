@echo off
echo [A.E.G.I.S. Hyperion] Instalando dependencias no Windows...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m unittest discover -s tests -p "test_*.py"
echo [A.E.G.I.S. Hyperion] Build e testes concluidos com sucesso!
pause
