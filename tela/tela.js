// =============================================================
//  Tela do Robô Libras (roda no Chrome do celular)
//  1. captura o microfone e manda o áudio para o computador
//  2. recebe o texto transcrito e mostra como legenda
//  3. pede ao VLibras para traduzir cada frase para Libras
// =============================================================

const $ = (id) => document.getElementById(id);

let cfg = { taxa: 16000, avatar: "icaro", posicao: "R", historico: 6 };
let ws = null;
let pausado = false;

// -------------------------------------------------------------
// VLibras
// -------------------------------------------------------------
// O widget atual (v7) cria o próprio botão e, depois de aberto, expõe:
//   window.plugin.translate(texto)            traduz e sinaliza
//   window.vlibras.translateAndPlay(texto)    mesma coisa
// Configurações (avatar, posição) são lidas de window.VLibrasWidget.
const URL_VLIBRAS = "https://vlibras.gov.br/app/vlibras-plugin.js";

const Libras = {
  fila: [],
  ocupado: false,
  planoB: false,
  temporizador: null,

  // Carrega o script do VLibras depois de saber o avatar e a posição
  iniciar() {
    window.VLibrasWidget = Object.assign({}, window.VLibrasWidget, {
      avatar: cfg.avatar,
      position: cfg.posicao,
    });
    if (cfg.posicao === "L") document.body.classList.add("libras-esquerda");

    Diag.marcar("script", null, "Carregando o VLibras…");
    const s = document.createElement("script");
    s.src = URL_VLIBRAS;
    s.onload = () => {
      Diag.marcar("script", true, "Script do VLibras carregado");
      this.conferirBotao();
    };
    s.onerror = () => Diag.marcar("script", false,
      "O script do VLibras não carregou: o celular precisa de internet (Wi-Fi ou dados)");
    document.head.appendChild(s);
  },

  // O widget se inicia sozinho; se o botão não aparecer, inicia na mão
  conferirBotao() {
    setTimeout(() => {
      if (!document.getElementById("vlibras-access-wrapper") && window.VLibras && window.VLibras.Widget) {
        new window.VLibras.Widget({
          rootPath: "https://vlibras.gov.br/app",
          avatar: cfg.avatar,
          position: cfg.posicao,
        });
      }
      setTimeout(() => {
        const ok = !!document.getElementById("vlibras-access-wrapper");
        Diag.marcar("botao", ok, ok ? "Botão do VLibras na tela" : "O botão do VLibras não foi criado");
      }, 1500);
    }, 1500);
  },

  // Abre o avatar (precisa acontecer depois de um toque do usuário)
  abrir() {
    Diag.marcar("avatar", null, "Abrindo o avatar…");
    const tentar = (vezes) => {
      const botao = window.VLibrasWidget && window.VLibrasWidget.initBtn;
      if (botao) {
        botao.click();
        this.esperarTradutor();
      } else if (vezes > 0) {
        setTimeout(() => tentar(vezes - 1), 300);
      } else {
        Diag.marcar("avatar", false, "Não achei o botão do VLibras para abrir o avatar");
      }
    };
    tentar(60);
  },

  // O avatar 3D demora alguns segundos para carregar
  esperarTradutor() {
    const inicio = Date.now();
    const checar = () => {
      if (this.funcao()) {
        Diag.marcar("avatar", true, "Avatar aberto e pronto para traduzir");
        this.proxima();
      } else if (Date.now() - inicio < 60000) {
        setTimeout(checar, 500);
      } else {
        Diag.marcar("avatar", false, "O avatar não ficou pronto em 60 s (toque no botão do VLibras na tela)");
        this.planoB = true; // passa a traduzir "tocando" na legenda
        this.proxima();
      }
    };
    checar();
  },

  // Devolve a função de tradução do VLibras, se já estiver disponível
  funcao() {
    if (window.plugin && typeof window.plugin.translate === "function") {
      return (t) => window.plugin.translate(t);
    }
    if (window.vlibras && typeof window.vlibras.translateAndPlay === "function") {
      return (t) => window.vlibras.translateAndPlay(t);
    }
    return null;
  },

  traduzir(texto, elemento) {
    this.fila.push({ texto, elemento });
    // se muita coisa acumulou, pula para as frases mais recentes
    while (this.fila.length > 3) this.fila.shift();
    this.proxima();
  },

  proxima() {
    if (this.ocupado || this.fila.length === 0) return;
    const traduzir = this.funcao();
    const { texto, elemento } = this.fila[0];
    if (!traduzir && !this.planoB) return; // avatar ainda carregando: espera na fila
    this.fila.shift();
    this.ocupado = true;

    try {
      if (traduzir) {
        traduzir(texto);
      } else if (elemento) {
        // plano B: com o VLibras aberto, tocar num texto faz ele traduzir
        elemento.click();
      }
    } catch (erro) {
      Diag.marcar("traduzir", false, "Erro ao traduzir: " + erro.message);
    }

    // segurança caso o evento de fim não chegue: ~0,9 s por palavra + 3 s
    const palavras = texto.split(/\s+/).length;
    clearTimeout(this.temporizador);
    this.temporizador = setTimeout(() => this.terminou(), 3000 + palavras * 900);
  },

  terminou() {
    clearTimeout(this.temporizador);
    this.ocupado = false;
    this.proxima();
  },
};

// -------------------------------------------------------------
// Legenda
// -------------------------------------------------------------
function mostrarFrase(texto) {
  const atual = $("atual");
  if (!atual.classList.contains("vazia")) {
    const li = document.createElement("li");
    li.textContent = atual.textContent;
    li.addEventListener("click", (e) => {
      if (e.isTrusted) Libras.traduzir(li.textContent, li);
    });
    $("historico").appendChild(li);
    while ($("historico").children.length > cfg.historico) {
      $("historico").firstElementChild.remove();
    }
  }
  atual.classList.remove("vazia");
  atual.textContent = texto;
  Libras.traduzir(texto, atual);
}

const NOMES_DOS_ESTADOS = {
  ouvindo: "Ouvindo…",
  gravando: "Escutando você…",
  transcrevendo: "Escrevendo…",
  pausado: "Pausado",
  desconectado: "Sem conexão com o robô. Tentando de novo…",
};

function mudarEstado(estado) {
  $("estado").textContent = NOMES_DOS_ESTADOS[estado] || estado;
  $("indicador").className = "indicador " + estado;
  pausado = estado === "pausado";
  $("botao-pausa").textContent = pausado ? "Continuar" : "Pausar";
}

// -------------------------------------------------------------
// Conexão com o computador
// -------------------------------------------------------------
function conectar() {
  const protocolo = location.protocol === "https:" ? "wss:" : "ws:";
  ws = new WebSocket(`${protocolo}//${location.host}/ws`);
  ws.binaryType = "arraybuffer";

  ws.onmessage = (evento) => {
    const msg = JSON.parse(evento.data);
    if (msg.tipo === "estado") mudarEstado(msg.estado);
    else if (msg.tipo === "texto") mostrarFrase(msg.texto);
  };
  ws.onopen = () => {
    Diag.marcar("ws", true, "Conectado ao robô (" + location.host + ")");
    if (pausado) enviar({ acao: "pausar" });
  };
  ws.onclose = () => {
    Diag.marcar("ws", null, "Sem conexão com o robô, tentando de novo…");
    mudarEstado("desconectado");
    setTimeout(conectar, 2000);
  };
}

function enviar(obj) {
  if (ws && ws.readyState === WebSocket.OPEN) ws.send(JSON.stringify(obj));
}

// -------------------------------------------------------------
// Microfone
// -------------------------------------------------------------
async function ligarMicrofone() {
  const fluxo = await navigator.mediaDevices.getUserMedia({
    audio: {
      channelCount: 1,
      echoCancellation: true,
      noiseSuppression: true,
      autoGainControl: true,
    },
  });

  let contexto;
  try {
    contexto = new AudioContext({ sampleRate: cfg.taxa });
  } catch {
    contexto = new AudioContext(); // o worklet reamostra se precisar
  }
  await contexto.audioWorklet.addModule("microfone-worklet.js");

  const fonte = contexto.createMediaStreamSource(fluxo);
  const mic = new AudioWorkletNode(contexto, "microfone", {
    processorOptions: { taxa: cfg.taxa },
  });
  mic.port.onmessage = (e) => {
    if (!pausado && ws && ws.readyState === WebSocket.OPEN) ws.send(e.data);
  };
  fonte.connect(mic);
  // não liga na saída de som para não haver eco
}

// -------------------------------------------------------------
// Início
// -------------------------------------------------------------
async function carregarConfig() {
  try {
    const r = await fetch("config.json");
    if (r.ok) cfg = { ...cfg, ...(await r.json()) };
  } catch { /* usa os valores padrão */ }
}

$("botao-iniciar").addEventListener("click", async () => {
  $("inicio").classList.add("escondido");
  Libras.abrir();
  conectar();
  try {
    await ligarMicrofone();
    Diag.marcar("mic", true, "Microfone ligado");
  } catch (erro) {
    console.error(erro);
    Diag.marcar("mic", false, "Microfone: " + erro.message);
    $("estado").textContent = "Não consegui usar o microfone: " + erro.message;
  }
});

$("diag-testar").addEventListener("click", () => {
  mostrarFrase("Olá, tudo bem?");
});

$("botao-pausa").addEventListener("click", () => {
  enviar({ acao: pausado ? "continuar" : "pausar" });
});

$("digitar").addEventListener("submit", (e) => {
  e.preventDefault();
  const texto = $("campo").value.trim();
  if (texto) mostrarFrase(texto);
  $("campo").value = "";
});

$("atual").classList.add("vazia");
$("atual").addEventListener("click", (e) => {
  if (!e.isTrusted) return; // clique sintético do plano B: não traduz de novo
  if (!$("atual").classList.contains("vazia")) Libras.traduzir($("atual").textContent, $("atual"));
});

carregarConfig().then(() => Libras.iniciar());
