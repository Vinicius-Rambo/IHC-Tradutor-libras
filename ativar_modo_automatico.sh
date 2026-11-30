#!/bin/bash
# Faz o Robô Libras ligar sozinho sempre que o computador iniciar.
set -e
cd "$(dirname "$0")"
PASTA="$(pwd)"
USUARIO="$(whoami)"

sudo tee /etc/systemd/system/robo-libras.service >/dev/null <<EOF
[Unit]
Description=Robo Libras (fala -> texto -> Libras)
After=network-online.target
Wants=network-online.target

[Service]
User=$USUARIO
WorkingDirectory=$PASTA
ExecStart=$PASTA/iniciar.sh
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable --now robo-libras
echo "Modo automático ativado. Ver o que está acontecendo:  journalctl -u robo-libras -f"
