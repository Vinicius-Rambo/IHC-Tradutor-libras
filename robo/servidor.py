"""Servidor: ponte entre o computador e o celular.

- Serve a página da pasta `tela/` (abre no Chrome do celular).
- WebSocket em /ws: o celular manda o áudio do microfone, o computador
  devolve o estado e o texto transcrito.

Para ligar o robô:   python -m robo.servidor
"""

from pathlib import Path

import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from . import config
from .robo import Robo

PASTA_TELA = Path(__file__).resolve().parent.parent / "tela"

app = FastAPI(title="Robô Libras")
robo: Robo | None = None


@app.middleware("http")
async def sem_cache(request, call_next):
    resposta = await call_next(request)
    resposta.headers["Cache-Control"] = "no-store"
    return resposta


@app.get("/config.json")
async def configuracao_da_tela():
    return JSONResponse(
        {
            "taxa": config.TAXA_DE_AMOSTRAGEM,
            "avatar": config.VLIBRAS_AVATAR,
            "posicao": config.VLIBRAS_POSICAO,
            "historico": config.HISTORICO_NA_TELA,
        }
    )


@app.websocket("/ws")
async def conexao(ws: WebSocket):
    await ws.accept()
    print("[servidor] tela conectada")
    try:
        await robo.atender(ws)
    except WebSocketDisconnect:
        pass
    finally:
        print("[servidor] tela desconectada")


# a página fica por último para não esconder as rotas acima
app.mount("/", StaticFiles(directory=PASTA_TELA, html=True), name="tela")


if __name__ == "__main__":
    robo = Robo()
    print()
    print("=" * 56)
    print("  Robô Libras ligado!")
    print(f"  No celular (cabo USB + adb reverse): http://localhost:{config.PORTA}")
    print(f"  No próprio computador:               http://localhost:{config.PORTA}")
    print("  Para desligar: Ctrl+C")
    print("=" * 56)
    print()
    uvicorn.run(app, host="0.0.0.0", port=config.PORTA, log_level="warning")
