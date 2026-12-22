const el = (id) => document.getElementById(id);
const metric = el("metric"),
  sector = el("sector"),
  year = el("year");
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
el("copy").onclick = () => {
  const url = new URL(location.href);
  url.search = new URLSearchParams({
    indicador: metric.value,
    ano: year.value,
    subsetor: sector.value,
  });
  url.hash = "dados";
  copyText(url.href, el("feedback"));
};
el("cite").onclick = () => copyText(el("citation").textContent, el("cite"));

// O painel consulta os números; a interpretação fica no estudo, capítulo a capítulo.
const study = "https://v1torres.dev/pt-BR/lab/tcc-pim";
const chapter = {
  dea: "eficiencia",
  crs: "eficiencia",
  escala: "eficiencia",
  interna: "perfis",
  tgr: "perfis",
  malmquist: "produtividade",
  malmquist_global: "produtividade",
};
let data = [];
function selected() {
  return data.filter((r) => !sector.value || sector.value === r.subsetor);
}
function render() {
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
  const series = years.map((a) => {
    const values = rows
      .filter((r) => r.ano === a && r[k] !== null)
      .map((r) => r[k]);
    return { a, v: aggregate(values), n: values.length };
  });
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
  el("series").replaceChildren();
  for (const { a, v } of series) {
    const b = make("button", show(v, true)),
      bar = make("i");
    b.setAttribute("aria-pressed", a === y);
    b.title = a + " · " + show(v);
    b.setAttribute("aria-label", b.title);
    bar.style.height = (v ? Math.max(2, (140 * v) / max) : 0) + "px";
    b.append(bar, String(a));
    b.onclick = () => {
      year.value = a;
      render();
      el("series").children[a - 2018].focus();
    };
    el("series").append(b);
  }
  const method = Object.hasOwn(measures, k)
    ? "Média aritmética dos escores anuais"
    : productivity
      ? "Média geométrica dos índices em relação ao ano anterior"
      : "Soma dos valores observados";
  el("note").textContent =
    (sector.value ? "Série do subsetor selecionado" : method) +
    " · " +
    cur.n +
    " de " +
    (sector.value ? "1 subsetor" : "23 subsetores") +
    " com valor em " +
    y +
    ". " +
    (productivity
      ? k === "malmquist"
        ? "Registro histórico com uma razão invertida. Para análise, selecione Malmquist global na lista de indicadores."
        : "Fronteira global reestimada com os seis anos. Cada índice compara dois anos consecutivos."
      : Object.hasOwn(measures, k)
        ? ["crs", "escala"].includes(k)
          ? "Eletroeletrônico não tem escore CRS arquivado em 2020."
          : "A fronteira de referência muda a cada ano."
        : "Em 2018, Couros e Similares não operou.");
  el("explain").href = study + "#" + (chapter[k] || "dados");
  el("title").textContent = name + " por subsetor · " + y;
  const ranking = data
    .filter((r) => r.ano === y && r[k] !== null)
    .sort((a, b) => b[k] - a[k]);
  el("coverage").textContent =
    ranking.length + " subsetores · selecione uma linha para comparar anos";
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
    keys = Object.keys(rows[0]);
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
  link.download = "pim-2018-2023.csv";
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
};
async function start() {
  try {
    const res = await fetch("./painel.json");
    if (!res.ok) throw Error();
    data = await res.json();
    research();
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
    metric.onchange = sector.onchange = year.onchange = render;
    render();
    el("results").hidden = false;
    el("status").hidden = true;
    el("download").disabled = false;
    if (location.hash && document.getElementById(location.hash.slice(1)))
      document.getElementById(location.hash.slice(1)).scrollIntoView();
  } catch {
    document.body.classList.add("failed");
    document
      .querySelectorAll(
        "select, #copy, .presets button, #modes button, .legend button",
      )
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
