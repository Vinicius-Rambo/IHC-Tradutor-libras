"""Ouvido: recebe o áudio do celular em pedacinhos e separa as frases.

Diferente do robô assistente, aqui não há palavra de ativação: o robô
escuta o tempo todo. Quando alguém começa a falar ele grava, e quando a
pessoa faz uma pausa a frase gravada é entregue para a transcrição.

Eventos devolvidos por Ouvido.receber():
    "comecou"           a pessoa começou a falar
    ("frase", audio)    a frase terminou; audio = bytes PCM 16 bits, 16 kHz, mono
    "descartou"         era só um barulho curto
"""

from collections import deque

import numpy as np

from . import config


def medir_volume(pedaco: bytes) -> float:
    """Volume (RMS) de um pedaço de áudio PCM 16 bits."""
    amostras = np.frombuffer(pedaco, dtype=np.int16)
    if amostras.size == 0:
        return 0.0
    return float(np.sqrt(np.mean(amostras.astype(np.float32) ** 2)))


class Ouvido:
    def __init__(self):
        self.taxa = config.TAXA_DE_AMOSTRAGEM
        self.bytes_por_segundo = self.taxa * 2  # 16 bits = 2 bytes por amostra
        self.pausado = False
        self._zerar()

    def _zerar(self):
        self.gravando = False
        self.gravacao = bytearray()
        self.silencio = 0.0       # segundos de silêncio seguidos
        self.fala = 0.0           # segundos com voz dentro da gravação
        # áudio recente guardado antes da fala começar (para não cortar o início)
        self.antes = deque()
        self.antes_bytes = 0

    def pausar(self):
        self.pausado = True
        self._zerar()

    def continuar(self):
        self.pausado = False
        self._zerar()

    def receber(self, pedaco: bytes):
        """Processa um pedaço de áudio e devolve um evento (ou None)."""
        if self.pausado or not pedaco:
            return None

        duracao = len(pedaco) / self.bytes_por_segundo
        tem_voz = medir_volume(pedaco) >= config.LIMIAR_DE_SILENCIO

        if not self.gravando:
            self.antes.append(pedaco)
            self.antes_bytes += len(pedaco)
            limite = int(config.SEGUNDOS_ANTES_DA_FALA * self.bytes_por_segundo)
            while self.antes_bytes > limite and len(self.antes) > 1:
                self.antes_bytes -= len(self.antes.popleft())
            if tem_voz:
                self.gravando = True
                self.gravacao = bytearray(b"".join(self.antes))
                self.antes.clear()
                self.antes_bytes = 0
                self.fala = duracao
                self.silencio = 0.0
                return "comecou"
            return None

        # está gravando
        self.gravacao.extend(pedaco)
        if tem_voz:
            self.fala += duracao
            self.silencio = 0.0
        else:
            self.silencio += duracao

        total = len(self.gravacao) / self.bytes_por_segundo
        terminou = (
            self.silencio >= config.SEGUNDOS_DE_SILENCIO_PARA_PARAR
            or total >= config.SEGUNDOS_MAXIMOS_DE_FALA
        )
        if not terminou:
            return None

        audio = bytes(self.gravacao)
        fala = self.fala
        self._zerar()
        if fala < config.SEGUNDOS_MINIMOS_DE_FALA:
            return "descartou"
        return ("frase", audio)
