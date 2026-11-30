// Roda dentro do AudioWorklet: pega o áudio do microfone, converte para
// 16 kHz, 16 bits mono e manda em pedaços de ~100 ms para a página.
class Microfone extends AudioWorkletProcessor {
  constructor(opcoes) {
    super();
    this.taxaDestino = (opcoes.processorOptions && opcoes.processorOptions.taxa) || 16000;
    this.passo = sampleRate / this.taxaDestino;   // sampleRate é global no worklet
    this.posicao = 0;
    this.tamanho = Math.round(this.taxaDestino / 10);
    this.buffer = new Int16Array(this.tamanho);
    this.preenchido = 0;
  }

  process(entradas) {
    const canal = entradas[0] && entradas[0][0];
    if (!canal) return true;

    // reamostragem simples (média do trecho) para a taxa de destino
    while (this.posicao < canal.length) {
      const inicio = Math.floor(this.posicao);
      const fim = Math.min(canal.length, Math.floor(this.posicao + this.passo) || inicio + 1);
      let soma = 0;
      for (let i = inicio; i < fim; i++) soma += canal[i];
      const valor = soma / Math.max(1, fim - inicio);
      const s = Math.max(-1, Math.min(1, valor));
      this.buffer[this.preenchido++] = s < 0 ? s * 0x8000 : s * 0x7fff;
      if (this.preenchido === this.tamanho) {
        this.port.postMessage(this.buffer.buffer.slice(0));
        this.preenchido = 0;
      }
      this.posicao += this.passo;
    }
    this.posicao -= canal.length;
    return true;
  }
}

registerProcessor("microfone", Microfone);
