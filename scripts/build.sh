#!/usr/bin/env bash
set -e
echo "[A.E.G.I.S. Hyperion] Instalando dependencias e verificando ambiente..."
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests -p "test_*.py"
echo "[A.E.G.I.S. Hyperion] Build e testes concluidos com sucesso!"
