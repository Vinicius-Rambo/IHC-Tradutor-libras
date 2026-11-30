"""Robô Libras: liga o ouvido à transcrição e manda o texto para a tela.

Fluxo:  microfone do celular -> Ouvido (separa frases) -> Transcritor
        -> texto enviado ao celular -> VLibras traduz para Libras
"""

import asyncio
import json
from concurrent.futures import ThreadPoolExecutor

from fastapi import WebSocket

from .ouvido import Ouvido
from .transcricao import Transcritor


class Robo:
    def __init__(self):
        self.transcritor = Transcritor()
        # uma frase de cada vez, em ordem, sem travar o servidor
        self.executor = ThreadPoolExecutor(max_workers=1)

    async def atender(self, ws: WebSocket):
        """Cuida de um celular (ou navegador) conectado."""
        ouvido = Ouvido()
        laco = asyncio.get_running_loop()

        async def enviar(**mensagem):
            try:
                await ws.send_text(json.dumps(mensagem, ensure_ascii=False))
            except Exception:
                pass

        async def transcrever(audio: bytes):
            await enviar(tipo="estado", estado="transcrevendo")
            try:
                texto = await laco.run_in_executor(
                    self.executor, self.transcritor.transcrever, audio
                )
            except Exception as erro:
                print(f"[robô] erro na transcrição: {erro}")
                texto = ""
            if texto:
                print(f"[robô] ouvi: {texto}")
                await enviar(tipo="texto", texto=texto)
            await enviar(tipo="estado", estado="pausado" if ouvido.pausado else "ouvindo")

        await enviar(tipo="estado", estado="ouvindo")

        while True:
            mensagem = await ws.receive()
            if mensagem.get("type") == "websocket.disconnect":
                break

            if mensagem.get("bytes"):
                evento = ouvido.receber(mensagem["bytes"])
                if evento == "comecou":
                    await enviar(tipo="estado", estado="gravando")
                elif evento == "descartou":
                    await enviar(tipo="estado", estado="ouvindo")
                elif isinstance(evento, tuple) and evento[0] == "frase":
                    asyncio.create_task(transcrever(evento[1]))

            elif mensagem.get("text"):
                try:
                    pedido = json.loads(mensagem["text"])
                except ValueError:
                    continue
                acao = pedido.get("acao")
                if acao == "pausar":
                    ouvido.pausar()
                    await enviar(tipo="estado", estado="pausado")
                elif acao == "continuar":
                    ouvido.continuar()
                    await enviar(tipo="estado", estado="ouvindo")
