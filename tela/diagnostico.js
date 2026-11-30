// Diagnóstico na própria tela (o celular não tem console visível).
// Escrito em JavaScript antigo (ES5) de propósito.
(function () {
  var itens = {};

  function lista() { return document.getElementById("diag-lista"); }

  // Diag.marcar("chave", true/false/null, "texto")
  function marcar(chave, ok, texto) {
    var li = itens[chave];
    if (!li) {
      li = document.createElement("li");
      itens[chave] = li;
      if (lista()) lista().appendChild(li);
    }
    var icone = ok === true ? "✅ " : ok === false ? "❌ " : "⏳ ";
    li.textContent = icone + texto;
    if (ok === false) mostrar();
  }

  function mostrar() {
    var caixa = document.getElementById("diagnostico");
    if (caixa) caixa.className = "";
  }

  function alternar() {
    var caixa = document.getElementById("diagnostico");
    caixa.className = caixa.className ? "" : "escondido";
  }

  var contadorDeErros = 0;
  window.addEventListener("error", function (e) {
    contadorDeErros++;
    var alvo = e.target && (e.target.src || e.target.href);
    if (alvo) {
      marcar("erro" + contadorDeErros, false, "Não carregou: " + alvo);
      return;
    }
    var onde = e.filename ? " (" + e.filename.split("/").pop() + ":" + e.lineno + ")" : "";
    marcar("erro" + contadorDeErros, false, "Erro: " + (e.message || "desconhecido") + onde);
  }, true);

  window.addEventListener("unhandledrejection", function (e) {
    contadorDeErros++;
    marcar("erro" + contadorDeErros, false, "Erro: " + (e.reason && e.reason.message || e.reason));
  });

  window.Diag = { marcar: marcar, mostrar: mostrar };

  // --- verificações que não dependem de nada ---
  var versao = (navigator.userAgent.match(/Chrome\/(\d+)/) || [])[1];
  if (versao) {
    var numero = parseInt(versao, 10);
    marcar("chrome", numero >= 90, "Chrome " + numero + (numero >= 90 ? "" : " (velho demais para o VLibras; atualize o Chrome)"));
  } else {
    marcar("chrome", null, "Navegador: " + navigator.userAgent);
  }

  var webgl = false;
  try {
    var c = document.createElement("canvas");
    webgl = !!(c.getContext("webgl2") || c.getContext("webgl"));
  } catch (e) {}
  marcar("webgl", webgl, webgl ? "WebGL disponível (avatar 3D)" : "Sem WebGL: o avatar 3D não consegue aparecer");

  marcar("seguro", window.isSecureContext === true,
    window.isSecureContext ? "Página segura (" + location.host + "): microfone liberado"
                           : "Página NÃO segura: abra por http://localhost:8000 (adb reverse)");

  // Internet: o celular precisa dela para o VLibras
  marcar("internet", null, "Testando internet…");
  // fetch no-cors só falha se não houver rede
  if (window.fetch) {
    fetch("https://vlibras.gov.br/app/vlibras-plugin.js", { mode: "no-cors", cache: "no-store" })
      .then(function () { marcar("internet", true, "Internet OK (vlibras.gov.br respondeu)"); })
      .catch(function () { marcar("internet", false, "Sem acesso a vlibras.gov.br: ligue o Wi-Fi ou os dados móveis do celular"); });
  }

  document.getElementById("botao-diagnostico").addEventListener("click", alternar);
})();
