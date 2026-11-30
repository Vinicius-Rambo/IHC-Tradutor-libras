"""Baixa o modelo de transcrição usado pelo robô.

    .venv/bin/python ferramentas/baixar_modelos.py

Parakeet TDT 0.6B v3 (int8) -> modelos/parakeet-ptBR   (padrão)
Whisper (faster-whisper)    -> modelos/whisper         (se MOTOR_ENTENDIMENTO = "whisper")

O VLibras não precisa de download: ele é carregado pelo navegador do celular.
"""

import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
os.chdir(RAIZ)
sys.path.insert(0, str(RAIZ))

from robo import config  # noqa: E402


def baixar_parakeet():
    pasta = Path(config.PASTA_PARAKEET)
    if pasta.exists() and any(pasta.glob("*int8*")):
        print(f"[modelos] Parakeet já está em {pasta}")
        return
    from huggingface_hub import snapshot_download

    print("[modelos] baixando Parakeet TDT 0.6B v3 (int8)... (cerca de 700 MB)")
    snapshot_download(
        "istupakov/parakeet-tdt-0.6b-v3-onnx",
        local_dir=str(pasta),
        allow_patterns=["*int8*", "vocab.txt", "config.json"],
    )
    print(f"[modelos] Parakeet pronto em {pasta}")


def baixar_whisper():
    from faster_whisper import WhisperModel

    print(f"[modelos] baixando Whisper '{config.MODELO_WHISPER}'...")
    WhisperModel(
        config.MODELO_WHISPER,
        device="cpu",
        compute_type="int8",
        download_root=config.PASTA_WHISPER,
    )
    print(f"[modelos] Whisper pronto em {config.PASTA_WHISPER}")


if __name__ == "__main__":
    if config.MOTOR_ENTENDIMENTO == "whisper":
        baixar_whisper()
    else:
        baixar_parakeet()
