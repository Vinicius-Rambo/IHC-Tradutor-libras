#!/bin/bash
# Instala tudo o que o Robô Libras precisa (Debian / Ubuntu / Armbian).
#   ./instalar.sh
set -e
cd "$(dirname "$0")"

echo "==> Pacotes do sistema"
sudo apt update
# adb + regras udev para acessar o celular pelo cabo USB (qualquer fabricante)
sudo apt install -y python3-venv python3-pip adb android-sdk-platform-tools-common
sudo udevadm control --reload-rules || true
sudo udevadm trigger || true

echo "==> Ambiente Python (.venv)"
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt

echo "==> Modelo de transcrição"
.venv/bin/python ferramentas/baixar_modelos.py

chmod +x iniciar.sh ativar_modo_automatico.sh desativar_modo_automatico.sh

echo
echo "Pronto! Para testar:  ./iniciar.sh"
echo "Para ligar sozinho sempre que o computador iniciar:  ./ativar_modo_automatico.sh"
