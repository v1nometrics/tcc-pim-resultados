const el = (id) => document.getElementById(id);
const metric = el("metric"),
  sector = el("sector"),
  year = el("year");
const base = el("base");
let versao =
  new URLSearchParams(location.search).get("base") === "arquivo"
    ? "arquivo"
    : "verificada";
const years = [2018, 2019, 2020, 2021, 2022, 2023];
const fmt = (x, n) =>
  x.toLocaleString("pt-BR", {
    minimumFractionDigits: n,
    maximumFractionDigits: n,
  });
const make = (tag, text = "") => {
  const node = document.createElement(tag);
  node.textContent = text;
  return node;
};
const measures = {
  dea: "Eficiência técnica · VRS",
  crs: "Retornos constantes · CRS",
  escala: "Eficiência de escala",
  interna: "Dentro do cluster",
  tgr: "Razão de hiato · TGR",
};
async function copyText(text, feedback) {
  try {
    await navigator.clipboard.writeText(text);
    feedback.textContent = "Copiado";
  } catch {
    feedback.textContent = text;
    const range = document.createRange();
    range.selectNodeContents(feedback);
    window.getSelection().removeAllRanges();
    window.getSelection().addRange(range);
  }
}
function selection() {
  const params = new URLSearchParams({
    indicador: metric.value,
    ano: year.value,
    subsetor: sector.value,
  });
  if (studyLocale !== "pt-BR") params.set("lang", studyLocale);
  if (versao === "arquivo") params.set("base", versao);
  return params;
}
el("copy").onclick = () => {
  const url = new URL(location.href);
  url.search = selection();
  url.hash = "dados";
  copyText(url.href, el("feedback"));
};
el("cite").onclick = () =>
  copyText(el("citation").textContent.trim().replace(/\s+/g, " "), el("cite"));

// Os antigos favoritos levam ao capítulo correspondente do estudo.
const archive = new Map([
  ["#comparar", "eficiencia"],
  ["#clusters", "perfis"],
  ["#artigo", "produtividade"],
  ["#leitura", "conclusoes"],
]);
function followChapter() {
  const id = archive.get(location.hash);
  if (id) location.replace(study + "#" + id);
}
followChapter();
window.addEventListener("hashchange", followChapter);
const chapter = {
  dea: "eficiencia",
  crs: "eficiencia",
  escala: "eficiencia",
  interna: "perfis",
  tgr: "perfis",
  malmquist: "produtividade",
  malmquist_global: "produtividade",
};
const topics = {
  eficiencia: "Eficiência e escala",
  perfis: "Perfis produtivos",
  produtividade: "Do TCC ao artigo",
  dados: "Incentivos e dados",
};
let data = [];
function selected() {
  return data.filter((r) => !sector.value || sector.value === r.subsetor);
}
function render(updateUrl = true) {
  if (updateUrl) {
    history.replaceState(null, "", "?" + selection() + "#dados");
  }
  const params = new URLSearchParams(location.search);
  const openSelection =
    updateUrl ||
    versao === "arquivo" ||
    ["indicador", "ano", "subsetor"].some((key) => params.has(key));
  for (const link of document.querySelectorAll("a[data-slides]"))
    link.search = openSelection
      ? selection().toString()
      : studyLocale === "pt-BR"
        ? ""
        : "lang=" + studyLocale;

  el("feedback").textContent = "";
  const k = metric.value,
    y = +year.value,
    rows = selected(),
    name = metric.selectedOptions[0].text;
  const productivity = ["malmquist", "malmquist_global"].includes(k);
  const cash = ["icms", "faturamento", "capex"].includes(k);
  const aggregate = (values) => {
    if (!values.length) return null;
    if (productivity)
      return Math.exp(
        values.reduce((s, v) => s + Math.log(v), 0) / values.length,
      );
    return (
      values.reduce((s, v) => s + v, 0) /
      (Object.hasOwn(measures, k) ? values.length : 1)
    );
  };
  const show = (v, short = false) => {
    if (v === null) return "—";
    if (!cash)
      return short && k === "emprego" && v >= 10000
        ? fmt(v / 1000, 1) + "k"
        : fmt(v, k === "emprego" ? 0 : 3);
    if (v < 1000) return fmt(v, 0);
    const scale =
      v >= 1e9 ? [1e9, "bi"] : v >= 1e6 ? [1e6, "mi"] : [1e3, "mil"];
    return fmt(v / scale[0], short ? 1 : 2) + " " + scale[1];
  };
  const atYear = (a, key) => {
    const values = rows
      .filter((r) => r.ano === a && r[key] !== null)
      .map((r) => r[key]);
    return { a, v: aggregate(values), n: values.length };
  };
  const series = years.map((a) => atYear(a, k));
  const cur = series[y - 2018],
    prev = series[y - 2019],
    max = Math.max(...series.map((s) => s.v || 0));
  el("label").textContent = (sector.value || "PIM") + " · " + y;
  el("value").textContent = show(cur.v);
  el("unit").textContent = cash
    ? "R$ de 2023"
    : k === "emprego"
      ? "Pessoas ocupadas · média mensal"
      : measures[k]
        ? measures[k]
        : "Índice de produtividade";
  el("change").textContent =
    cur.v === null
      ? "Sem observação ou estimativa"
      : productivity
        ? fmt((cur.v - 1) * 100, 1) + "% de " + (y - 1) + " a " + y
        : prev?.v
          ? fmt((cur.v / prev.v - 1) * 100, 1) + "% em relação a " + (y - 1)
          : prev
            ? "Sem comparação com o ano anterior"
            : "Primeiro ano disponível";
  el("versions").hidden = !productivity || y === 2018;
  if (!el("versions").hidden) {
    el("interval").textContent = y - 1 + "–" + y;
    for (const button of el("versions").querySelectorAll("button")) {
      const key = button.dataset.index;
      const { v, n } = atYear(y, key);
      button.setAttribute("aria-pressed", key === k);
      button.querySelector("strong").textContent = show(v);
      button.querySelector("small").textContent =
        n + (n === 1 ? " par" : " pares");
      button.onclick = () => {
        metric.value = key;
        render();
      };
    }
  }
  el("series").replaceChildren();
  for (const { a, v } of series) {
    const b = make("button"),
      bar = make("i");
    b.setAttribute("aria-pressed", a === y);
    b.title =
      (productivity && a > 2018 ? a - 1 + "–" + a : a) +
      " · " +
      (v === null ? "sem valor disponível" : show(v));
    const detail =
      v === null
        ? ", sem valor disponível"
        : productivity
          ? ", variação desde " + (a - 1)
          : show(v, true) !== show(v)
            ? ", " + show(v)
            : "";
    bar.style.height = (v ? Math.max(2, (140 * v) / max) : 0) + "px";
    const value = make("span", show(v, true));
    b.append(value, bar, " " + a);
    if (detail) {
      const description = make("span", detail);
      description.className = "sr-only";
      b.append(description);
    }
    b.onclick = () => {
      year.value = a;
      render();
      el("series").children[a - 2018].focus();
    };
    el("series").append(b);
  }
  const method = Object.hasOwn(measures, k)
    ? "Média aritmética dos escores dos subsetores"
    : productivity
      ? "Média geométrica dos índices em relação ao ano anterior"
      : "Soma dos valores observados";
  let detail = "A fronteira de referência muda a cada ano.";
  if (productivity) {
    detail =
      y === 2018
        ? "O primeiro intervalo vai de 2018 a 2019. Selecione o ano final."
        : k === "malmquist"
          ? "O cálculo original inverteu uma razão e cobriu 91 dos 114 pares. Para analisar a produtividade, use o índice global."
          : "A referência global cobre 114 pares. O cálculo original tem 91 e inclui uma razão invertida. Fórmula, referência e cobertura mudam entre as versões.";
  } else if (
    ["crs", "escala"].includes(k) &&
    (!sector.value || sector.value === "Eletroeletrônico")
  ) {
    detail =
      versao === "verificada"
        ? "O CRS de 2020 do Eletroeletrônico é 0,176 na reestimação. A eficiência média de escala foi de 14,5% nos seis anos."
        : "Falta o escore CRS do Eletroeletrônico em 2020. A média de escala desse subsetor cobre cinco anos (13,8%). Com o ano recuperado depois, fica em 14,5%.";
  } else if (["interna", "tgr"].includes(k) && sector.value === "Brinquedos") {
    detail =
      "Brinquedos é o único subsetor do seu cluster. O escore interno é 1 por convenção.";
  } else if (sector.value === "Brinquedos" && y === 2023 && k === "dea") {
    detail =
      "Em 2023, Brinquedos marcou 1 no arquivo e 0,863 na reestimação. Uma combinação de Têxtil e Naval supera o resultado com menos insumos.";
  } else if (k === "capex") {
    detail =
      "Investimento produtivo médio mensal em US$, convertido pela PTAX média anual e corrigido pelo IPCA médio para reais de 2023.";
  } else if (k === "icms" && y === 2023) {
    detail =
      sector.value === "Madeireiro"
        ? "Zero observado. A estimação usa R$ 1 apenas no modelo. O CSV registra os dois valores."
        : "Série da estimação, anterior à revisão da Suframa. O total revisto para o polo é de R$ 13,62 bilhões.";
  } else if (!Object.hasOwn(measures, k)) {
    detail = "O painel cobre 22 subsetores em 2018 e 23 a partir de 2019.";
  }
  if (
    sector.value === "Couros e Similares" &&
    (y === 2018 || (productivity && y === 2019))
  )
    detail =
      "Couros e Similares só aparece a partir de 2019. Seu primeiro par anual termina em 2020.";
  // O denominador muda com a entrada de Couros e com os pares de anos disponíveis.
  const possible = rows.filter(
    (r) => r.ano === y && (!productivity || r.malmquist_global !== null),
  ).length;
  const coverage =
    sector.value || !possible
      ? ""
      : method +
        " · " +
        cur.n +
        " de " +
        possible +
        (productivity ? " pares" : " subsetores") +
        " com valor em " +
        y +
        ". ";
  el("note").textContent = coverage + detail;
  const topic = chapter[k] || "dados";
  el("explain").href = study + "#" + topic;
  el("explain").textContent =
    "Ler no estudo · " +
    topics[topic] +
    (studyLocale === "pt-BR" ? "" : " (" + studyLocale.toUpperCase() + ")") +
    " ↗";
  el("title").textContent = name + " por subsetor · " + y;
  const ranking = data
    .filter((r) => r.ano === y && r[k] !== null)
    .sort((a, b) => b[k] - a[k]);
  el("coverage").textContent = ranking.length
    ? ranking.length + " subsetores · selecione uma linha para comparar anos"
    : "";
  el("ranking").replaceChildren();
  if (!ranking.length)
    el("ranking").append(
      make("p", "O primeiro intervalo começa em 2018 e termina em 2019."),
    );
  for (const r of ranking) {
    const b = make("button"),
      bar = make("i");
    b.className = "row";
    b.setAttribute("aria-pressed", sector.value === r.subsetor);
    bar.style.width = (100 * r[k]) / ranking[0][k] + "%";
    b.append(make("span", r.subsetor), bar, make("span", show(r[k])));
    b.onclick = () => {
      sector.value = sector.value === r.subsetor ? "" : r.subsetor;
      render();
      sector.focus();
      sector.scrollIntoView({ block: "center" });
    };
    el("ranking").append(b);
  }
}
el("download").onclick = () => {
  const rows = selected(),
    keys = [
      "subsetor",
      "ano",
      "grupo",
      "faturamento",
      "icms",
      "icms_modelo",
      "capex",
      "emprego",
      "dea",
      "crs",
      "escala",
      "interna",
      "tgr",
      "malmquist",
      "malmquist_global",
    ];
  const csv = [
    keys.join(";"),
    ...rows.map((r) =>
      keys
        .map((k) =>
          typeof r[k] === "number" ? String(r[k]).replace(".", ",") : r[k],
        )
        .join(";"),
    ),
  ].join("\r\n");
  const link = make("a");
  link.href = URL.createObjectURL(
    new Blob(["\ufeff", csv], { type: "text/csv;charset=utf-8" }),
  );
  link.download = "pim-2018-2023-" + versao + ".csv";
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
};
const legendas = {
  verificada: [
    "Cálculo verificado · 67 de 137 escores iguais a 1.",
    "81,7%",
    "82,0%",
    el("aviso-base").textContent,
  ],
  arquivo: [
    "Arquivo · 68 de 137 escores iguais a 1.",
    "81,8%",
    "82,1%",
    "A DEA reproduz a etapa 09 do TCC e o índice global reproduz a etapa 12 do artigo. A lacuna do Eletroeletrônico em 2020 está preservada.",
  ],
};
async function carregar(nome) {
  const res = await fetch(
    nome === "arquivo" ? "./painel.json" : "./painel-verificado.json",
  );
  if (!res.ok) throw Error();
  const linhas = await res.json();
  if (
    !Array.isArray(linhas) ||
    linhas.length !== 137 ||
    !linhas.every((r) => Number.isFinite(r.dea) && years.includes(r.ano)) ||
    new Set(linhas.map((r) => r.subsetor + r.ano)).size !== 137
  )
    throw Error();
  data = linhas;
  versao = nome;
  base.value = nome;
  const [titulo, media, anual, mensagem] = legendas[nome];
  el("edicao-capa").textContent = titulo;
  el("resumo-base").textContent =
    "A média de eficiência técnica é " +
    media +
    " com peso igual para cada subsetor e " +
    anual +
    " com peso igual para cada observação. Couros e Similares entra em 2019.";
  el("aviso-base").textContent = mensagem;
  el("frontier").replaceChildren();
  research();
}
base.onchange = async () => {
  base.disabled = true;
  el("aviso-base").textContent = "Carregando versão…";
  try {
    await carregar(base.value);
    render();
  } catch {
    base.value = versao;
    el("aviso-base").textContent =
      "Não foi possível trocar de versão. Mantivemos os dados anteriores. Tente de novo.";
  } finally {
    base.disabled = false;
  }
};
async function start() {
  el("status").hidden = false;
  try {
    await carregar(versao);
    for (const n of [...new Set(data.map((r) => r.subsetor))].sort((a, b) =>
      a.localeCompare(b, "pt-BR"),
    ))
      sector.add(new Option(n, n));
    for (const y of [...years].reverse()) year.add(new Option(y, y));
    const params = new URLSearchParams(location.search);
    for (const [input, key] of [
      [metric, "indicador"],
      [sector, "subsetor"],
      [year, "ano"],
    ]) {
      if ([...input.options].some((o) => o.value === params.get(key)))
        input.value = params.get(key);
    }
    if (params.has("indicador")) el("list").open = true;
    metric.onchange = sector.onchange = year.onchange = () => render();
    render(false);
    el("results").hidden = false;
    el("status").hidden = true;
    el("download").disabled = false;
    document.body.classList.add("ready");
    if (location.hash && document.getElementById(location.hash.slice(1)))
      document.getElementById(location.hash.slice(1)).scrollIntoView();
  } catch {
    document.body.classList.add("failed");
    document
      .querySelectorAll("select, #copy")
      .forEach((n) => (n.disabled = true));
    const retry = make("button", "Tentar de novo");
    retry.id = "retry";
    retry.onclick = () => location.reload();
    const pdf = make("a", "Abrir a síntese em PDF");
    pdf.href = "pesquisa-pim.pdf";
    el("status").replaceChildren(
      "Não foi possível carregar os dados.",
      retry,
      pdf,
    );
  }
}
start();
function research() {
  const names = [...new Set(data.map((r) => r.subsetor))];
  const profiles = names
    .map((n) => {
      const rows = data.filter((r) => r.subsetor === n);
      return {
        n,
        g: rows[0].grupo,
        v: rows.reduce((s, r) => s + r.dea, 0) / rows.length,
      };
    })
    .sort((a, b) => b.v - a.v);
  const mean = profiles.reduce((s, p) => s + p.v, 0) / profiles.length;
  function inspect(n = "média dos subsetores", v = mean) {
    el("who").textContent = n;
    el("score").textContent = fmt(v * 100, 1) + "%";
  }
  el("count").textContent =
    profiles.filter((p) => p.v >= 1 - 1e-8).length + "/" + profiles.length;
  inspect();
  for (const { n, v, g } of profiles) {
    const b = make("button"),
      track = make("i"),
      bar = make("i");
    b.className = "line g" + g;
    b.title = n + " · " + fmt(v * 100, 1) + "%";
    b.setAttribute("aria-label", n + " " + fmt(v * 100, 1) + "%");
    bar.style.width = v * 100 + "%";
    track.append(bar);
    b.append(make("span", n), track);
    b.onmouseenter = b.onfocus = () => inspect(n, v);
    b.onmouseleave = b.onblur = () => inspect();
    b.onclick = () => {
      sector.value = n;
      metric.value = "dea";
      year.value = "2023";
      render();
      el("dados").scrollIntoView();
      sector.focus({ preventScroll: true });
    };
    el("frontier").append(b);
  }
}
