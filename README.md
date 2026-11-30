# 🤟 Robô Libras

Um robô que **ouve** a fala de uma pessoa, **transcreve** o que foi dito e **traduz as frases para Libras** com o avatar do [VLibras](https://vlibras.gov.br).

Ele é derivado do [Robô Assistente B13](https://github.com/marcosroquerosa/robo-assistente-b13) e segue a mesma ideia: um computador pequeno (TV box B13, NucBox, mini PC ou notebook com Linux) faz o processamento, e um **celular reaproveitado** serve de "rosto". Nesse caso, o celular tem o microfone e a tela onde aparecem a legenda e o avatar sinalizando em Libras.

```
 celular (Chrome)                         computador (Python)
 ┌───────────────────┐   áudio 16 kHz    ┌──────────────────────────┐
 │ microfone ────────┼──── WebSocket ───▶│ ouvido.py  (separa frases)│
 │                   │                   │      │                   │
 │ legenda  ◀────────┼──── texto ────────┤ transcricao.py (Parakeet) │
 │ avatar VLibras 🤟 │                   └──────────────────────────┘
 └───────────────────┘
        ▲ internet (vlibras.gov.br)
```

- **Transcrição offline**: a fala vira texto no próprio computador, sem internet.
- **Libras com o VLibras**: o widget oficial roda no navegador do celular. Ele **precisa de internet**.
- **Escuta contínua**: não há palavra de ativação. Cada pausa na fala fecha uma frase, que é transcrita e traduzida.
- Dá para **digitar** uma frase na tela e **tocar numa frase antiga** para ela ser sinalizada de novo.

## O que mudou em relação ao Robô Assistente

| Mantido | Removido |
|---|---|
| FastAPI + Uvicorn (servidor e WebSocket) | Vosk (palavra de ativação) |
| NumPy (volume / detecção de silêncio) | Cérebro de IA (Gemini, Ollama, httpx, personalidade) |
| onnx-asr + Parakeet TDT 0.6B v3 int8 | Piper (voz do robô) |
| faster-whisper (alternativa) | OpenCV / visão / rostos / mão levantada |
| adb reverse + systemd (modo automático) | Busca de imagens (Wikipédia / Commons) |
| | Expressões do rosto, cartões e listas na tela |
| **Novo:** VLibras Widget no lugar do rosto | |

## Estrutura

```
robo-libras/
├── robo/
│   ├── config.py        # todas as configurações
│   ├── servidor.py      # FastAPI: serve a tela e o WebSocket /ws
│   ├── robo.py          # liga ouvido -> transcrição -> tela
│   ├── ouvido.py        # detecta início/fim de cada frase pelo volume
│   └── transcricao.py   # Parakeet (onnx-asr) ou Whisper (faster-whisper)
├── tela/                # página que abre no celular
│   ├── index.html
│   ├── tela.css
│   ├── tela.js          # microfone, legenda e controle do VLibras
│   ├── diagnostico.js   # painel 🔧 com o que está funcionando ou não
│   └── microfone-worklet.js
├── ferramentas/
│   └── baixar_modelos.py
├── requirements.txt
├── instalar.sh
├── iniciar.sh
├── ativar_modo_automatico.sh
└── desativar_modo_automatico.sh
```

## Instalação

No computador (Debian 13 na B13, ou outra distribuição baseada no Debian):

```bash
git clone https://github.com/SEU-USUARIO/robo-libras.git
cd robo-libras
./instalar.sh
```

O script instala o `adb`, cria o `.venv`, instala as bibliotecas e baixa o Parakeet (cerca de 700 MB).

## Uso

1. No celular, ative **Opções do desenvolvedor → Depuração USB** e ligue o cabo no computador.
2. No computador: `./iniciar.sh`
3. No **Chrome do celular**, abra `http://localhost:8000` e toque em **"Toque para começar"**.
4. Permita o microfone. O avatar do VLibras abre sozinho. Agora é só falar.

> Por que `localhost`? O Chrome só libera o microfone em páginas seguras (HTTPS) ou em `localhost`. O `adb reverse` faz o `localhost:8000` do celular chegar ao computador pelo cabo.
>
> Também dá para testar sem celular: abra `http://localhost:8000` no navegador do próprio computador.

### Modo automático

```bash
./ativar_modo_automatico.sh      # liga sozinho a cada boot
journalctl -u robo-libras -f     # ver o que está acontecendo
./desativar_modo_automatico.sh   # voltar ao modo manual
```

## Ajustes (`robo/config.py`)

| Configuração | Para que serve |
|---|---|
| `LIMIAR_DE_SILENCIO` | Aumente se o barulho da sala dispara gravações; diminua se a voz não é detectada. |
| `SEGUNDOS_DE_SILENCIO_PARA_PARAR` | Tamanho da pausa que encerra uma frase. |
| `SEGUNDOS_MAXIMOS_DE_FALA` | Corta falas longas para a tradução não atrasar. |
| `MOTOR_ENTENDIMENTO` | `"parakeet"` (mais preciso) ou `"whisper"` (mais leve). Depois de trocar, rode `ferramentas/baixar_modelos.py`. |
| `VLIBRAS_AVATAR` | `icaro`, `hosana`, `guga` ou `random`. |
| `VLIBRAS_POSICAO` | `R` (direita) ou `L` (esquerda). |

Para testar só a transcrição com um arquivo WAV (mono, 16 bits, 16 kHz):

```bash
.venv/bin/python -m robo.transcricao teste_voz.wav
```

## Como a tradução para Libras funciona

O `tela.js` carrega o script oficial do [VLibras](https://vlibras.gov.br/doc/widget/installation/webpageintegration.html) (`https://vlibras.gov.br/app/vlibras-plugin.js`, versão 7). Antes disso, ele define o avatar e a posição em `window.VLibrasWidget`. O widget cria o próprio botão.

Depois do toque inicial, o `tela.js` abre o avatar (`window.VLibrasWidget.initBtn.click()`) e manda cada frase com `window.plugin.translate(texto)` (ou `window.vlibras.translateAndPlay(texto)`). As frases entram numa fila, e cada uma espera a anterior terminar. Se o avatar não ficar pronto em 60 s, entra o plano B: "tocar" na legenda, que é o jeito normal de traduzir um texto com o widget aberto.

## Problemas comuns

Toque no **🔧** no canto da tela para ver o diagnóstico. Ele também abre sozinho quando algo falha.

| O painel mostra | O que fazer |
|---|---|
| ❌ Sem acesso a vlibras.gov.br | O cabo USB não leva internet ao celular. Ligue o Wi-Fi ou os dados móveis. |
| ❌ Chrome antigo | Atualize o Chrome pela Play Store. |
| ❌ Sem WebGL | Esse celular não consegue mostrar o avatar 3D. |
| ❌ Página NÃO segura | Abra por `http://localhost:8000` (com o `adb reverse`), não pelo IP. |
| ⏳ Sem conexão com o robô | Confira se o `./iniciar.sh` está rodando e se o cabo está ligado. |

## Licença

Projeto derivado do Robô Assistente B13. Mantenha o `LICENSE` e o `NOTICE` do projeto original ao publicar.
O VLibras é um projeto do Governo Federal (MGI / UFPB) e tem seus próprios termos de uso.
