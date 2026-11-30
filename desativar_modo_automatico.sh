#!/bin/bash
# Desliga o modo automático do Robô Libras.
sudo systemctl disable --now robo-libras 2>/dev/null || true
sudo rm -f /etc/systemd/system/robo-libras.service
sudo systemctl daemon-reload
echo "Modo automático desativado. Para usar na mão:  ./iniciar.sh"
