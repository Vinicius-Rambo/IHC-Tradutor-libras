#!/bin/bash
# Liga o Robô Libras.
#   1. Ligue o celular no cabo USB (com a depuração USB ativada).
#   2. Rode ./iniciar.sh
#   3. No Chrome do celular, abra http://localhost:8000
#
# Se o modo automático estiver ativo, pare-o antes:  sudo systemctl stop robo-libras
cd "$(dirname "$0")"

PORTA=$(.venv/bin/python -c "from robo import config; print(config.PORTA)" 2>/dev/null || echo 8000)

# Mantém o túnel USB celular -> computador ativo, mesmo se o cabo for
# desconectado e ligado de novo. Pelo localhost o Chrome libera o microfone.
(
  while true; do
    adb reverse tcp:$PORTA tcp:$PORTA >/dev/null 2>&1
    sleep 5
  done
) &
TUNEL=$!
trap 'kill $TUNEL 2>/dev/null' EXIT

echo "Ligando o celular ao computador (adb reverse na porta $PORTA)..."
.venv/bin/python -m robo.servidor
