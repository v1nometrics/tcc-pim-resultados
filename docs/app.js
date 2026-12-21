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
let data = [];
function selected() {
  return data.filter((r) => !sector.value || sector.value === r.subsetor);
}
function render() {
  const k = metric.value,
    y = +year.value,
    rows = selected(),
    name = metric.selectedOptions[0].text;
  const cash = ["icms", "faturamento", "capex"].includes(k);
  const aggregate = (values) => {
    if (!values.length) return null;
    if (k === "malmquist")
      return Math.exp(
        values.reduce((s, v) => s + Math.log(v), 0) / values.length,
      );
    return (
      values.reduce((s, v) => s + v, 0) / (k === "dea" ? values.length : 1)
    );
  };
  const show = (v, short = false) => {
    if (v === null) return "—";
    if (!cash) return fmt(v, k === "emprego" ? 0 : 3);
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
      : k === "dea"
        ? "Escore DEA-VRS"
        : "Índice de produtividade";
  el("change").textContent =
    cur.v === null
      ? "Sem observação ou estimativa"
      : k === "malmquist"
        ? fmt((cur.v - 1) * 100, 1) + "% de " + (y - 1) + " a " + y
        : prev?.v
          ? fmt((cur.v / prev.v - 1) * 100, 1) + "% em relação a " + (y - 1)
          : "Primeiro ano disponível";
  el("series").replaceChildren();
  for (const { a, v } of series) {
    const b = make("button", show(v, true)),
      bar = make("i");
    b.setAttribute("aria-pressed", a === y);
    b.title = a + " · " + show(v);
    bar.style.height = (v ? Math.max(2, (140 * v) / max) : 0) + "px";
    b.append(bar, String(a));
    b.onclick = () => {
      year.value = a;
      render();
      el("series").children[a - 2018].focus();
    };
    el("series").append(b);
  }
  const method =
    k === "dea"
      ? "Média aritmética dos escores anuais"
      : k === "malmquist"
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
    (k === "malmquist"
      ? "A cobertura varia por intervalo."
      : k === "dea"
        ? "A fronteira de referência muda a cada ano."
        : "Em 2018, Couros e Similares não operou.");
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
    for (const n of [...new Set(data.map((r) => r.subsetor))].sort((a, b) =>
      a.localeCompare(b, "pt-BR"),
    ))
      sector.add(new Option(n, n));
    for (const y of [...years].reverse()) year.add(new Option(y, y));
    metric.onchange = sector.onchange = year.onchange = render;
    render();
    el("results").hidden = false;
    el("status").hidden = true;
    el("download").disabled = false;
  } catch {
    el("status").textContent =
      "Não foi possível carregar os dados. Recarregue a página ou consulte os CSVs no repositório.";
  }
}
start();
