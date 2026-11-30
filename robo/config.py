# =============================================================
#  Configurações do Robô Libras
#  Ouve a fala, transcreve (offline) e mostra a tradução em Libras
#  no celular usando o avatar do VLibras.
# =============================================================

# Identidade
NOME_DO_ROBO = "Libras"

# -------------------------------------------------------------
# Ouvido (áudio que chega do microfone do celular)
# -------------------------------------------------------------
TAXA_DE_AMOSTRAGEM = 16000          # Hz — o celular já envia nessa taxa
LIMIAR_DE_SILENCIO = 600            # volume (RMS, 16 bits) abaixo disso é silêncio
SEGUNDOS_DE_SILENCIO_PARA_PARAR = 0.8   # pausa que encerra uma frase
SEGUNDOS_MINIMOS_DE_FALA = 0.4      # ignora estalos e barulhos curtos
SEGUNDOS_MAXIMOS_DE_FALA = 15       # corta frases muito longas
SEGUNDOS_ANTES_DA_FALA = 0.3        # guarda um pouco do áudio antes da fala começar

# -------------------------------------------------------------
# Entendimento (fala -> texto), roda no computador, sem internet
# -------------------------------------------------------------
MOTOR_ENTENDIMENTO = "parakeet"     # "parakeet" (melhor) ou "whisper" (mais leve)

# Parakeet TDT 0.6B v3 via onnx-asr
PASTA_PARAKEET = "modelos/parakeet-ptBR"
PARAKEET_QUANTIZACAO = "int8"

# Whisper via faster-whisper (usado só se MOTOR_ENTENDIMENTO = "whisper")
MODELO_WHISPER = "base"
PASTA_WHISPER = "modelos/whisper"
DICA_WHISPER = "Fala em português do Brasil."
CAPRICHO_DO_WHISPER = 3             # beam size
NUCLEOS_DO_PROCESSADOR = 4
SO_OFFLINE = True

# -------------------------------------------------------------
# Libras (VLibras roda no navegador do celular e precisa de internet)
# -------------------------------------------------------------
VLIBRAS_AVATAR = "icaro"            # "icaro", "hosana", "guga" ou "random"
VLIBRAS_POSICAO = "R"               # "R" direita, "L" esquerda
HISTORICO_NA_TELA = 6               # quantas frases anteriores ficam visíveis

# -------------------------------------------------------------
# Servidor
# -------------------------------------------------------------
PORTA = 8000
