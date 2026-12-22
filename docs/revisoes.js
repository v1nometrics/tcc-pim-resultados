"use strict";

const get = (id) => document.getElementById(id);
const query = new URLSearchParams(location.search);
const campos = ["ICMS (R$)", "Investimento (US$)", "Receita (R$)", "Emprego"];
const modelos = { vrs: 4, crs: 5, escala: 6 };
const exemplos = {
  couros: ["Couros e Similares", "vrs", "2024-10", "2024-11"],
  diversos: ["Diversos", "vrs", "2024-10", "2024-11"],
  junho: ["Diversos", "vrs", "2026-05", "2026-06"],
  eletro: ["Eletroeletrônico", "escala", "2023-12", "2026-10"],
};
const seletores = ["setor", "modelo", "de", "ate"].map(get);
const trocas = [...document.querySelectorAll("#trocas input")];
const texto = (valor, casas = 0) =>
  valor.toLocaleString("pt-BR", {
    minimumFractionDigits: casas,
    maximumFractionDigits: casas,
  });
const percentual = (valor) => texto(100 * valor, 2) + "%";
const assinado = (valor) =>
  (valor < -1e-10 ? "−" : valor > 1e-10 ? "+" : "") + texto(Math.abs(valor), 2);
const edicao = (e) =>
  [
    "jan.",
    "fev.",
    "mar.",
    "abr.",
    "mai.",
    "jun.",
    "jul.",
    "ago.",
    "set.",
    "out.",
    "nov.",
    "dez.",
  ][Number(e.slice(-2)) - 1] +
  " " +
  e.slice(0, 4);
const curta = (e) => edicao(e).slice(0, 5) + e.slice(2, 4);
const codigo = () => trocas.map((el) => Number(el.checked)).join("");
let ocupacao = "RRARR";
let tabela;
let edicoes;

function exigir(condicao) {
  if (!condicao) throw Error("Base de edições indisponível ou incompleta.");
}

function conferir({
  valores,
  setores,
  fontes,
  pontos,
  cenarios,
  triagem,
  rateio,
}) {
  const chaves = Object.keys(valores).sort();
  exigir(
    chaves.length === 33 &&
      setores.length === 23 &&
      new Set(setores).size === 23,
  );
  exigir(
    chaves.every((e) => {
      const fonte = new URL(fontes[e]);
      return (
        /^20[0-9]{2}-(0[1-9]|1[0-2])$/.test(e) &&
        fonte.origin === "https://www.gov.br" &&
        fonte.pathname.startsWith("/suframa/") &&
        valores[e].length === 23 &&
        valores[e].every(
          (v) =>
            v.length === 7 &&
            v.every(
              (x, j) =>
                Number.isFinite(x) &&
                x >= 0 &&
                (j < 4 ? Number.isInteger(x) : x <= 1 && x > 0),
            ),
        )
      );
    }),
  );
  exigir(
    pontos.length === 88 &&
      pontos.every(
        (p, i) =>
          p.length === 3 &&
          p.every(Number.isFinite) &&
          (!i || p[0] > pontos[i - 1][0]),
      ) &&
      pontos.some((p) => p[0] === 2110665) &&
      pontos.some((p) => p[0] === 2110666),
  );
  exigir(
    Object.keys(cenarios).length === 64 &&
      Object.entries(cenarios).every(
        ([k, v]) => /^[01]{6}$/.test(k) && Number.isFinite(v) && v > 0,
      ),
  );
  for (const grupo of get("escopo").options)
    for (const corte of get("corte").options) {
      const [n, fechadas, casos] = triagem[grupo.value][corte.value];
      exigir(
        [n, fechadas, casos].every((k) => Number.isSafeInteger(k) && k >= 0) &&
          n > 0 &&
          fechadas + casos <= n,
      );
    }
  const extras = [0, 1, 5, 10, 25, 50, 100, 150, 200];
  for (const nome of ["Todos", ...setores]) {
    const serie = rateio[nome];
    exigir(
      serie.length === extras.length &&
        serie.every((linha, j) => {
          const [pct, n, k, i, f, nk, ni, nf] = linha;
          return (
            pct === extras[j] &&
            n ===
              (nome === "Todos"
                ? 137
                : nome === "Couros e Similares"
                  ? 5
                  : 6) &&
            linha.length === 8 &&
            linha.every(Number.isFinite) &&
            0 < k &&
            k <= i &&
            i <= f &&
            f <= 1 &&
            [nk, ni, nf].every(Number.isInteger) &&
            0 <= nk &&
            nk <= ni &&
            ni <= nf &&
            nf <= n &&
            i === serie[0][3] &&
            ni === serie[0][6] &&
            (!j
              ? k === i && f === i
              : k <= serie[j - 1][2] && f >= serie[j - 1][4])
          );
        }),
    );
  }
  return chaves;
}

function atualizarUrl(hash) {
  const url = new URL(location.href);
  const [nome, modelo, de, ate] = seletores.map((el) => el.value);
  const params = new URLSearchParams({ subsetor: nome, modelo, de, ate });
  if (studyLocale !== "pt-BR") params.set("lang", studyLocale);
  if (ocupacao !== "RRARR" || hash === "emprego")
    params.set("ocupacao", ocupacao);
  params.set("cenario", codigo());
  if (get("escopo").value !== "todas")
    params.set("escopo", get("escopo").value);
  if (get("corte").value !== "1") params.set("corte", get("corte").value);
  params.set(
    "delta",
    String(tabela.pontos[Number(get("deslocamento").value)][0]),
  );
  if (selecaoDeSeis) params.set("seis", selecaoDeSeis);
  if (get("grupo-rateio").value !== "Todos")
    params.set("rateio", get("grupo-rateio").value);
  const cota = tabela.rateio.Todos[Number(get("cota").value)][0];
  if (cota !== 100) params.set("cota", String(cota));
  const fora = [get("excluir-a").value, get("excluir-b").value].filter(Boolean);
  if (
    fora.length !== 2 ||
    fora[0] !== "Brinquedos" ||
    fora[1] !== "Couros e Similares"
  ) {
    for (const n of fora) params.append("sem", n);
  }
  url.search = params;
  if (hash) url.hash = hash;
  history.replaceState(null, "", url);
  get("copiado").textContent = "";
  get("resposta").textContent = "";
  get("copiado-rateio").textContent = "";
  get("copiado-grupo").textContent = "";
  get("copiado-ritmo").textContent = "";
  get("copiado-emprego").textContent = "";
  return url.href;
}

async function copiar(hash, id) {
  const url = atualizarUrl(hash);
  try {
    await navigator.clipboard.writeText(url);
    get(id).textContent = "Link copiado";
  } catch {
    const campo = document.createElement("input");
    campo.readOnly = true;
    campo.value = url;
    campo.setAttribute("aria-label", "Link para copiar");
    get(id).replaceChildren(campo);
    campo.select();
  }
}

function origens(e, linha, j) {
  const pagina = [107 - (Number(e.slice(0, 4)) - 2023), 13, 27, 98][j];
  const a = document.createElement("a");
  a.href = tabela.fontes[e] + "#page=" + pagina;
  a.textContent = texto(linha[j]);
  a.target = "_blank";
  a.rel = "noopener noreferrer";
  a.setAttribute(
    "aria-label",
    a.textContent +
      " · " +
      campos[j] +
      " · " +
      edicao(e) +
      ", PDF, página " +
      pagina +
      " em nova aba",
  );
  a.title = "Fonte · página " + pagina;
  return a;
}

function comparar() {
  const [nome, modelo, de, ate] = seletores.map((el) => el.value);
  const n = tabela.setores.indexOf(nome),
    j = modelos[modelo];
  const [a, b] = [de, ate].map((e) => tabela.valores[e][n]);
  get("rotulo-de").textContent = edicao(de);
  get("rotulo-ate").textContent = edicao(ate);
  get("v-de").textContent = percentual(a[j]);
  get("v-ate").textContent = percentual(b[j]);
  const mudanca = 100 * (b[j] - a[j]);
  get("mudanca").textContent =
    (Math.abs(mudanca) < 0.005 && mudanca !== 0
      ? (mudanca < 0 ? "↓" : "↑") + " <0,01"
      : assinado(mudanca)) + " p.p.";
  get("unidade").textContent =
    nome + " · " + (modelo === "escala" ? "Escala" : modelo.toUpperCase());
  get("percorrer").value = String(edicoes.indexOf(ate));
  get("percorrer").setAttribute("aria-valuetext", edicao(ate));
  get("serie").replaceChildren(
    ...edicoes.map((e) => {
      const bar = document.createElement("i");
      bar.style.height = percentualCSS(tabela.valores[e][n][j]);
      if (e === de) bar.classList.add("origem");
      if (e === ate) bar.classList.add("destacado");
      return bar;
    }),
  );
  get("data-de").textContent = curta(de);
  get("data-ate").textContent = curta(ate);
  const iguais = campos.filter((_, key) => a[key] === b[key]).length;
  get("linha").textContent = iguais + " de 4 iguais";
  const corpo = get("originais").querySelector("tbody");
  corpo.replaceChildren();
  campos.forEach((titulo, key) => {
    const tr = corpo.insertRow();
    const th = document.createElement("th");
    th.scope = "row";
    th.textContent = titulo;
    tr.append(th);
    tr.insertCell().append(origens(de, a, key));
    tr.insertCell().append(origens(ate, b, key));
    if (a[key] !== b[key]) tr.className = "revisto";
  });
  const url = new URL("./", location.href);
  url.search = new URLSearchParams({
    ano: "2023",
    indicador: modelo === "vrs" ? "dea" : modelo,
    subsetor: nome,
  });
  if (studyLocale !== "pt-BR") url.searchParams.set("lang", studyLocale);
  url.hash = "dados";
  get("ver-ano").href = url.href;
  for (const btn of document.querySelectorAll("[data-exemplo]")) {
    const atual = exemplos[btn.dataset.exemplo].every(
      (valor, i) => valor === seletores[i].value,
    );
    btn.setAttribute("aria-pressed", String(atual));
  }
}

function escolher(opcao) {
  seletores.forEach((sel, i) => {
    const valor = opcao[i];
    sel.value = [...sel.options].some((o) => o.value === valor)
      ? valor
      : exemplos.couros[i];
  });
  comparar();
}

function percentualCSS(valor) {
  return 100 * valor + "%";
}

function plano(delta) {
  const entrada = (nome) =>
    tabela.valores["2024-10"][tabela.setores.indexOf(nome)];
  const [ic, kc] = entrada("Couros e Similares");
  const [iv, kv] = entrada("Vestuário e Calçados");
  const [origem, kd] = entrada("Diversos");
  const id = origem + delta;
  // Igualar K da mistura ao de Couros. O numerador ainda cabe em um inteiro exato.
  const folga = ((ic - iv) * (kv - kd) - (id - iv) * (kv - kc)) / (kv - kd);
  const max = id > 4000000 ? 14000000 : 4000000;
  const x = (i) => 37 + (453 * i) / max,
    y = (k) => 239 - (200 * k) / 5000000;
  function attr(id, attrs) {
    for (const [k, v] of Object.entries(attrs))
      get(id).setAttribute(k, String(v));
  }
  get("meio-icms").textContent = String(max / 2000000);
  get("max-icms").textContent = String(max / 1000000);
  attr("orcamento", { width: x(ic) - 37, height: 239 - y(kc), y: y(kc) });
  attr("segmento", { x1: x(iv), y1: y(kv), x2: x(id), y2: y(kd) });
  attr("p-vest", { cx: x(iv), cy: y(kv) });
  attr("p-div", { cx: x(id), cy: y(kd) });
  attr("p-couros", { cx: x(ic), cy: y(kc) });
  attr("p-mix", { cx: x(ic - folga), cy: y(kc) });
  attr("t-vest", { x: x(iv) + 12, y: y(kv) + 1 });
  attr("t-div", {
    x: x(id) > 380 ? x(id) - 10 : x(id) + 10,
    y: y(kd) + 22,
    "text-anchor": x(id) > 380 ? "end" : "start",
  });
  attr("t-couros", { x: x(ic) + 18, y: y(kc) - 11 });
  get("folga").textContent =
    "Com o mesmo investimento de Couros, a mistura fica R$ " +
    texto(Math.abs(folga), 2) +
    (folga < 0 ? " acima" : " abaixo") +
    " do limite de ICMS.";
}

function simular(i) {
  const [delta, vrs, crs] = tabela.pontos[i];
  plano(delta);
  const valor = "R$ " + texto(delta);
  get("deslocamento").value = String(i);
  get("deslocamento").setAttribute("aria-valuetext", valor);
  get("delta").textContent = valor;
  get("v-sim").textContent = percentual(vrs);
  get("c-sim").textContent = percentual(crs);
  get("b-vrs").style.width = percentualCSS(vrs);
  get("b-crs").style.width = percentualCSS(crs);
  for (const [id, d] of [
    ["antes-limiar", 2110665],
    ["depois-limiar", 2110666],
    ["zerar", 0],
  ])
    get(id).setAttribute("aria-pressed", String(delta === d));
}

function produtividade(escolha) {
  trocas.forEach((el, i) => {
    el.checked = escolha[i] === "1";
  });
  const m = tabela.cenarios[escolha];
  const real = escolha === "000000" || escolha === "111111";
  get("tipo-dados").textContent = real
    ? "Edição de dezembro de " + (escolha === "000000" ? "2023" : "2024")
    : "Simulação · " +
      trocas.filter((el) => el.checked).length +
      " de 6 blocos atualizados";
  get("indice").textContent = texto(m, 6);
  get("sentido").textContent =
    assinado((m - 1) * 100) + "% por transição anual";
  get("nivel").style.width = percentualCSS(Math.abs(m - 1) / 0.05);
  get("nivel").classList.toggle("negativo", m < 1);
  for (const b of document.querySelectorAll("[data-cenario]"))
    b.setAttribute("aria-pressed", String(b.dataset.cenario === escolha));
}

function filtrar() {
  const escopo = get("escopo").value;
  const [total, seguras, casos] = tabela.triagem[escopo][get("corte").value];
  const abertas = total - seguras;
  get("dispensa").textContent = texto(seguras);
  get("abertas").textContent = texto(abertas);
  get("superam").textContent = texto(casos);
  get("faixa-segura").style.width = percentualCSS(seguras / total);
  get("faixa-incerta").style.width = percentualCSS(abertas / total);
  get("faixa-fora").style.width = percentualCSS(abertas ? casos / abertas : 0);
  const recorte = {
    todas: "2019 a 2025, inclusive tabelas idênticas.",
    revistas: "2019 a 2025, só quando mudou ao menos uma das outras linhas.",
    2023: "2023 nas 33 edições, inclusive tabelas idênticas.",
  };
  get("amostra").textContent =
    texto(total) +
    " comparações com linha própria intacta · " +
    recorte[escopo] +
    " A faixa clara inclui os casos que passaram da margem, marcados em laranja.";
}

function dividir() {
  const indice = Number(get("cota").value);
  const dados = tabela.rateio[get("grupo-rateio").value][indice];
  const [pct, n, k, i, f] = dados;
  get("cota").setAttribute("aria-valuetext", pct + "% do ICMS");
  get("pct-rateio").textContent = pct + "%";
  for (const [j, chave] of ["K", "I", "F"].entries()) {
    get("media-" + chave).textContent = percentual(dados[j + 2]);
    get("barra-" + chave).style.width = percentualCSS(dados[j + 2]);
    get("fronteira-" + chave).textContent = dados[j + 5] + " de " + n;
  }
  get("conta-rateio").style.setProperty("--inicial", percentualCSS(i));
  get("intervalo-rateio").textContent =
    pct === 0
      ? "Sem verba adicional, todas as contas coincidem."
      : f === k
        ? "O escore médio se mantém nas quatro regras."
        : "Diferença entre as pontas · " + texto((f - k) * 100, 2) + " p.p.";
}

function iniciarRateio() {
  const seletor = get("grupo-rateio");
  for (const n of [...tabela.setores].sort((a, b) =>
    a.localeCompare(b, "pt-BR"),
  ))
    seletor.add(new Option(n, n));
  const nome = query.get("rateio");
  if (tabela.setores.includes(nome)) seletor.value = nome;
  const cota = get("cota");
  const inicio = tabela.rateio.Todos.findIndex(
    (linha) => String(linha[0]) === query.get("cota"),
  );
  if (inicio >= 0) cota.value = String(inicio);
  cota.oninput = dividir;
  cota.onchange = seletor.onchange = () => {
    dividir();
    atualizarUrl("rateio");
  };
  get("link-rateio").onclick = () => copiar("rateio", "copiado-rateio");
  dividir();
}

let selecaoDeSeis;

function iniciarGrupos() {
  const { casos, barras } = tabela.grupos;
  const botoes = [...document.querySelectorAll("[data-grupo]")];
  const opcoes = tabela.setores
    .map((nome, i) => [nome, String(i + 1).padStart(2, "0")])
    .filter(([nome]) => nome !== "Brinquedos" && nome !== "Couros e Similares")
    .sort(([a], [b]) => a.localeCompare(b, "pt-BR"));
  const ids = new Set(opcoes.map(([, id]) => id));
  const valida = (seis) => {
    const itens = seis.split(" ");
    return (
      itens.length === 6 &&
      itens.every((id, i) => ids.has(id) && (!i || id > itens[i - 1]))
    );
  };
  exigir(
    barras.length === 30 &&
      barras.reduce((a, b) => a + b, 0) === 54264 &&
      Object.values(casos).every((r) => valida(r.seis)),
  );
  const hist = get("histograma");
  const max = Math.max(...barras);
  for (const n of barras) {
    const barra = document.createElement("i");
    barra.style.height = percentualCSS(n / max);
    hist.append(barra);
  }
  const leitor = get("ler-faixa");
  function lerFaixa(indice) {
    const numero = (x) => texto((x - 8) / 50, 2).replace("-", "−");
    const legenda =
      numero(indice) +
      " a menos de " +
      numero(indice + 1) +
      " · " +
      texto(barras[indice]) +
      " divisões";
    leitor.value = String(indice);
    leitor.setAttribute("aria-valuetext", legenda);
    get("faixa-grupo").textContent = legenda;
    for (const [i, el] of [...hist.children].entries())
      el.classList.toggle("lendo", i === indice);
  }
  leitor.oninput = () => lerFaixa(Number(leitor.value));
  leitor.onpointermove = (evt) => {
    if (evt.pointerType !== "mouse" || evt.buttons) return;
    const rect = leitor.getBoundingClientRect();
    const indice = Math.max(
      0,
      Math.min(29, Math.floor((30 * (evt.clientX - rect.left)) / rect.width)),
    );
    if (indice !== Number(leitor.value)) lerFaixa(indice);
  };
  const pares = Array.from({ length: 6 }, (_, i) => {
    const sel = document.createElement("select");
    sel.setAttribute("aria-label", "Subsetor " + (i + 1) + " do grupo de seis");
    sel.onchange = () =>
      escolherSeis(
        pares.map((s) => s.value),
        true,
      );
    get("pares-seis").append(sel);
    return sel;
  });
  const erro = get("erro-grupo");
  let consulta,
    turno = 0,
    ultima;
  function exibir(r, ordem) {
    ultima = { r, ordem };
    selecaoDeSeis = r.observado ? null : r.seis.replaceAll(" ", "-");
    for (const [j, sel] of pares.entries()) {
      sel.replaceChildren();
      for (const [nome, id] of opcoes)
        if (id === ordem[j] || !ordem.includes(id))
          sel.add(new Option(nome, id));
      sel.value = ordem[j];
      sel.title = sel.selectedOptions[0].text;
    }
    for (const btn of botoes)
      btn.setAttribute(
        "aria-pressed",
        String(casos[btn.dataset.grupo].seis === r.seis),
      );
    get("maior-grupo").textContent = texto(r.maior, 4);
    get("menor-grupo").textContent = texto(r.menor, 4);
    const valor = texto(r.diferenca, 4).replace("-", "−");
    get("diferenca-grupo").textContent = valor;
    get("total-grupo").textContent =
      "Diferença igual ou maior em " + texto(r.acima) + " de 54.264 divisões.";
    lerFaixa(Math.floor((r.diferenca + 0.16) * 50));
    hist.style.setProperty("--pos", percentualCSS((r.diferenca + 0.16) / 0.6));
    get("copiado-grupo").textContent = "";
  }

  // A consulta livre usa o próprio CSV público. Os quatro exemplos não precisam dele.
  async function ler() {
    const res = await fetch("./grupos.csv", {
      signal: AbortSignal.timeout(20000),
    });
    exigir(res.ok);
    const linhas = (await res.text()).trim().split(/\r?\n/);
    exigir(
      linhas.length === 54265 &&
        linhas[0] === "seis,observado,maior,menor,diferenca,acima",
    );
    const mapa = new Map();
    for (let i = 1; i < linhas.length; i++) {
      const [seis, ...campos] = linhas[i].split(",");
      const [observado, maior, menor, diferenca, acima] = campos.map(Number);
      exigir(
        valida(seis) &&
          campos.length === 5 &&
          campos.every(Boolean) &&
          observado === Number(seis === casos.estudo.seis) &&
          maior > 0 &&
          maior <= 1 &&
          menor > 0 &&
          menor <= 1 &&
          Math.abs(maior - menor - diferenca) < 2e-12 &&
          diferenca >= -0.16 &&
          diferenca < 0.44 &&
          Number.isInteger(acima) &&
          acima > 0 &&
          acima <= 54264,
      );
      mapa.set(seis, { seis, observado, maior, menor, diferenca, acima });
    }
    exigir(mapa.size === 54264);
    for (const caso of Object.values(casos)) {
      const linha = mapa.get(caso.seis);
      exigir(
        linha.acima === caso.acima &&
          Math.abs(linha.diferenca - caso.diferenca) < 1e-12,
      );
    }
    return mapa;
  }

  async function escolherSeis(ordem, gravar) {
    const chave = [...ordem].sort().join(" ");
    const id = ++turno;
    let r = Object.values(casos).find((c) => c.seis === chave);
    erro.textContent = "";
    if (!r) {
      // Enquanto baixa, os seletores continuam correspondendo aos valores exibidos.
      exibir(ultima.r, ultima.ordem);
      erro.textContent = "Consultando as divisões no CSV…";
      try {
        consulta ??= ler();
        r = (await consulta).get(chave);
        if (id !== turno) return;
      } catch {
        consulta = null;
        if (id !== turno) return;
        erro.textContent =
          "A divisão não foi carregada. Mantive a divisão anterior. Tente a troca novamente.";
        atualizarUrl("grupos");
        return;
      }
    }
    if (id !== turno) return;
    erro.textContent = "";
    exibir(r, ordem);
    if (gravar) atualizarUrl("grupos");
  }
  for (const btn of botoes)
    btn.onclick = () =>
      escolherSeis(casos[btn.dataset.grupo].seis.split(" "), true);
  get("link-grupo").onclick = () => copiar("grupos", "copiado-grupo");
  exibir(casos.estudo, casos.estudo.seis.split(" "));
  const solicitado = query.get("seis")?.replaceAll("-", " ");
  if (solicitado && valida(solicitado))
    escolherSeis(solicitado.split(" "), false);
  get("conta-grupos").hidden = false;
}

function iniciarRitmo() {
  const nomes = [...tabela.setores].sort((a, b) => a.localeCompare(b, "pt-BR"));
  const inicial = ["Brinquedos", "Couros e Similares"];
  const a = get("excluir-a"),
    b = get("excluir-b");
  const { todos, retiradas } = tabela.ritmo;
  const chave = (n, m) => [n, m].sort().join("|");
  const indices = new Map();
  const valido = (x) => Number.isFinite(x) && x >= 0.98 && x <= 1.15;
  exigir(todos.length === 2 && todos.every(valido));
  for (const [n, m, ...v] of retiradas) {
    exigir(
      nomes.includes(n) &&
        (m === "" || nomes.includes(m)) &&
        n !== m &&
        v.length === 4 &&
        v.every(valido),
    );
    indices.set(chave(n, m), v);
  }
  exigir(indices.size === 276 && retiradas.length === 276);
  for (const n of nomes) a.add(new Option(n, n));
  const pedido = query.getAll("sem");
  const aceitar =
    pedido.length >= 1 &&
    pedido.length <= 2 &&
    nomes.includes(pedido[0]) &&
    (pedido.length === 1 ||
      (nomes.includes(pedido[1]) && pedido[0] !== pedido[1]));
  const [primeiro, segundo = ""] = aceitar ? pedido : inicial;
  a.value = primeiro;

  function opcoes(valor) {
    b.replaceChildren(new Option("Nenhum outro", ""));
    for (const n of nomes) if (n !== a.value) b.add(new Option(n, n));
    b.value = valor === a.value ? "" : valor;
  }
  function preencher(serie, inicio, fim) {
    for (const [i, x] of [inicio, fim].entries()) {
      const celula = get(serie + "-" + (i + 1));
      const taxa = (x - 1) * 100;
      celula.textContent = assinado(taxa) + "%";
      celula.style.setProperty(
        "--inicio",
        ((Math.min(taxa, 0) + 2) / 17) * 100 + "%",
      );
      celula.style.setProperty("--largura", (Math.abs(taxa) / 17) * 100 + "%");
    }
  }
  function mostrar() {
    const fora = [a.value, b.value].filter(Boolean);
    const n = nomes.length - fora.length;
    const [f1, f2, n1, n2] = indices.get(chave(a.value, b.value));
    preencher("fixa", f1, f2);
    preencher("nova", n1, n2);
    get("fixa-n").textContent = String(n);
    get("nova-n").textContent = String(n);
    get("contagem-pares").textContent =
      "Sem " +
      fora.join(" e ") +
      ", restam " +
      2 * n +
      " pares em cada biênio.";
  }
  opcoes(segundo);
  preencher("todos", ...todos);
  mostrar();
  get("ritmo").classList.add("com-barras");
  a.onchange = b.onchange = () => {
    opcoes(b.value);
    mostrar();
    atualizarUrl("extensao");
  };
  get("voltar-dupla").onclick = () => {
    a.value = inicial[0];
    opcoes(inicial[1]);
    mostrar();
    atualizarUrl("extensao");
  };
  get("link-ritmo").onclick = () => copiar("extensao", "copiado-ritmo");
}

function iniciarEmprego(dados) {
  // Se a edição anterior ainda estiver em cache, a tabela continua legível.
  if (
    !dados ||
    Object.keys(dados).length !== 32 ||
    !Object.entries(dados).every(
      ([chave, linha]) =>
        /^[AR]{5}$/.test(chave) &&
        Array.isArray(linha) &&
        linha.length === 7 &&
        linha.slice(3).every((v) => Number.isFinite(v) && v > 0) &&
        Math.abs(linha[3] * linha[4] - linha[0] ** 2) < 1e-10 &&
        Math.abs(linha[5] * linha[6] - linha[1] ** 2) < 1e-10 &&
        linha
          .slice(0, 2)
          .every((v) => Number.isFinite(v) && v >= 0.98 && v <= 1.18) &&
        Number.isInteger(linha[2]) &&
        linha[2] >= 0 &&
        linha[2] <= 23,
    )
  )
    return;
  const botoes = [...get("anos-emprego").querySelectorAll("button")];
  // Eixo comum entre −2% e +18%, com zero a 10% da largura.
  const escala = 0.2;
  function mostrar(chave, registrar = true) {
    ocupacao = chave;
    botoes.forEach((botao, i) => {
      const inclui = chave[i] === "A";
      botao.setAttribute("aria-pressed", String(inclui));
      botao.nextElementSibling.textContent = inclui ? "Ampla" : "Restrita";
    });
    const [a, b, n, ...anuais] = dados[chave];
    anuais.forEach((indice, i) => {
      get("m" + (2022 + i)).textContent = assinado(100 * (indice - 1)) + "%";
    });
    for (const [id, indice] of [
      ["ganho-inicial", a],
      ["ganho-final", b],
    ]) {
      const v = get(id);
      v.textContent = assinado(100 * (indice - 1)) + "%";
      v.parentElement.style.setProperty(
        "--ganho",
        (100 * Math.abs(indice - 1)) / escala + "%",
      );
      v.parentElement.toggleAttribute("data-perda", indice < 1);
    }
    get("veredito-emprego").textContent =
      b > a
        ? "A média acelera."
        : b < a
          ? "A média desacelera."
          : "O ritmo médio se mantém.";
    get("contagem-emprego").textContent =
      n + " de 23 subsetores melhoram o próprio ritmo.";
    if (registrar) atualizarUrl("emprego");
  }
  botoes.forEach((botao, i) => {
    botao.onclick = () =>
      mostrar(
        ocupacao.slice(0, i) +
          (ocupacao[i] === "A" ? "R" : "A") +
          ocupacao.slice(i + 1),
      );
  });
  for (const botao of document.querySelectorAll("[data-emprego]"))
    botao.onclick = () => mostrar(botao.dataset.emprego);
  get("link-emprego").onclick = () => copiar("emprego", "copiado-emprego");
  const inicial = query.get("ocupacao");
  mostrar(Object.hasOwn(dados, inicial) ? inicial : "RRARR", false);
  get("escolha-emprego").hidden = false;
}

async function iniciar() {
  get("aviso").textContent = "Carregando as edições e os cenários…";
  const res = await fetch("./revisoes.json?v=20261222t");
  exigir(res.ok);
  tabela = await res.json();
  edicoes = conferir(tabela);
  iniciarRitmo();
  iniciarEmprego(tabela.emprego);
  iniciarRateio();
  iniciarGrupos();
  for (const n of [...tabela.setores].sort((a, b) =>
    a.localeCompare(b, "pt-BR"),
  ))
    get("setor").add(new Option(n, n));
  for (const id of ["de", "ate"])
    for (const e of edicoes) get(id).add(new Option(edicao(e), e));
  escolher(["subsetor", "modelo", "de", "ate"].map((k) => query.get(k)));
  for (const sel of seletores)
    sel.onchange = () => {
      comparar();
      atualizarUrl("edicoes");
    };
  for (const b of document.querySelectorAll("[data-exemplo]"))
    b.onclick = () => {
      escolher(exemplos[b.dataset.exemplo]);
      atualizarUrl("edicoes");
    };
  const periodo = get("percorrer");
  periodo.oninput = () => {
    get("ate").value = edicoes[Number(periodo.value)];
    comparar();
  };
  periodo.onchange = () => atualizarUrl("edicoes");
  const passador = get("deslocamento");
  passador.max = String(tabela.pontos.length - 1);
  passador.oninput = () => simular(Number(passador.value));
  passador.onchange = () => atualizarUrl("limiar");
  for (const [id, d] of [
    ["antes-limiar", 2110665],
    ["depois-limiar", 2110666],
    ["zerar", 0],
  ])
    get(id).onclick = () => {
      simular(tabela.pontos.findIndex((p) => p[0] === d));
      atualizarUrl("limiar");
    };
  const inicio = tabela.pontos.findIndex(
    (p) => String(p[0]) === query.get("delta"),
  );
  simular(
    inicio >= 0 ? inicio : tabela.pontos.findIndex((p) => p[0] === 2110665),
  );
  produtividade(
    Object.hasOwn(tabela.cenarios, query.get("cenario"))
      ? query.get("cenario")
      : "000000",
  );
  for (const b of document.querySelectorAll("[data-cenario]"))
    b.onclick = () => {
      produtividade(b.dataset.cenario);
      atualizarUrl("produtividade");
    };
  for (const input of trocas)
    input.onchange = () => {
      produtividade(codigo());
      atualizarUrl("produtividade");
    };
  get("link-edicoes").onclick = () => copiar("edicoes", "copiado");
  get("link-cenario").onclick = () => copiar("produtividade", "resposta");
  for (const id of ["escopo", "corte"]) {
    if ([...get(id).options].some((o) => o.value === query.get(id)))
      get(id).value = query.get(id);
    get(id).onchange = () => {
      filtrar();
      atualizarUrl("triagem");
    };
  }
  filtrar();
  for (const id of [
    "simulador",
    "comparador",
    "laboratorio",
    "faixas",
    "conta-rateio",
    "exclusoes",
  ])
    get(id).hidden = false;
  get("indisponivel").hidden = true;
  const alvo = get(location.hash.slice(1));
  if (alvo) {
    await document.fonts.ready;
    if (alvo.tagName === "DETAILS") alvo.open = true;
    alvo.scrollIntoView();
  }
}

iniciar().catch(() => {
  get("aviso").textContent =
    "Não foi possível carregar o experimento. A nota e as tabelas estão disponíveis abaixo.";
  get("recarregar").hidden = false;
  get("recarregar").onclick = () => location.reload();
});
