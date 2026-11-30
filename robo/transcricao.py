"""Transcrição offline (fala -> texto) em português.

Dois motores, escolhidos por MOTOR_ENTENDIMENTO em config.py:
  - "parakeet": Parakeet TDT 0.6B v3 (int8) via onnx-asr   (padrão)
  - "whisper":  faster-whisper em int8 na CPU               (alternativa leve)

Teste rápido pela linha de comando:
    python -m robo.transcricao teste_voz.wav
"""

import os
import sys
import wave

import numpy as np

from . import config


def bytes_para_float(audio: bytes) -> np.ndarray:
    """PCM 16 bits -> float32 entre -1 e 1."""
    return np.frombuffer(audio, dtype=np.int16).astype(np.float32) / 32768.0


def ler_wav(caminho: str) -> np.ndarray:
    with wave.open(caminho, "rb") as arquivo:
        if arquivo.getsampwidth() != 2 or arquivo.getframerate() != config.TAXA_DE_AMOSTRAGEM:
            raise ValueError("Use um WAV mono, 16 bits, 16 kHz.")
        dados = arquivo.readframes(arquivo.getnframes())
        if arquivo.getnchannels() == 2:
            estereo = np.frombuffer(dados, dtype=np.int16).reshape(-1, 2)
            dados = estereo.mean(axis=1).astype(np.int16).tobytes()
    return bytes_para_float(dados)


class Transcritor:
    def __init__(self):
        self.motor = config.MOTOR_ENTENDIMENTO
        print(f"[transcrição] carregando o motor '{self.motor}'...")
        if self.motor == "parakeet":
            import onnx_asr

            self.modelo = onnx_asr.load_model(
                "nemo-parakeet-tdt-0.6b-v3",
                config.PASTA_PARAKEET,
                quantization=config.PARAKEET_QUANTIZACAO,
            )
        elif self.motor == "whisper":
            if config.SO_OFFLINE:
                os.environ["HF_HUB_OFFLINE"] = "1"
            from faster_whisper import WhisperModel

            self.modelo = WhisperModel(
                config.MODELO_WHISPER,
                device="cpu",
                compute_type="int8",
                download_root=config.PASTA_WHISPER,
                cpu_threads=config.NUCLEOS_DO_PROCESSADOR,
            )
        else:
            raise ValueError(f"Motor desconhecido: {self.motor}")
        print("[transcrição] pronto.")

    def transcrever(self, audio) -> str:
        """audio = bytes PCM 16 bits/16 kHz ou caminho de um arquivo WAV."""
        sinal = ler_wav(audio) if isinstance(audio, str) else bytes_para_float(audio)
        if sinal.size == 0:
            return ""

        if self.motor == "parakeet":
            texto = self.modelo.recognize(sinal, sample_rate=config.TAXA_DE_AMOSTRAGEM)
        else:
            segmentos, _ = self.modelo.transcribe(
                sinal,
                language="pt",
                beam_size=config.CAPRICHO_DO_WHISPER,
                vad_filter=True,
                initial_prompt=config.DICA_WHISPER,
            )
            texto = " ".join(s.text for s in segmentos)
        return " ".join(str(texto).split())


if __name__ == "__main__":
    arquivo = sys.argv[1] if len(sys.argv) > 1 else "teste_voz.wav"
    print(Transcritor().transcrever(arquivo))
