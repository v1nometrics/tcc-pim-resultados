const slides = [...document.querySelectorAll("section")];
const el = (id) => document.getElementById(id);
const params = new URLSearchParams(location.search);
const back = new URL(el("back").href);
if (studyLocale !== "pt-BR") back.searchParams.set("lang", studyLocale);
for (const key of ["indicador", "ano", "subsetor", "base"]) {
  if (params.has(key)) {
    back.searchParams.set(key, params.get(key));
    back.hash = "dados";
  }
}
el("back").href = back.href;
slides.forEach((s, i) => {
  const title = Array.from(
    s.querySelector("h1").childNodes,
    (node) => node.textContent,
  )
    .join(" ")
    .replace(/\s+/g, " ");
  el("jump").add(new Option(i + 1 + " · " + title, String(i)));
});
let index;
function show() {
  const target = Number(location.hash.slice(1)) - 1;
  index = slides[target] ? target : 0;
  slides.forEach((s, i) => s.classList.toggle("active", i === index));
  el("jump").value = String(index);
  el("prev").disabled = index === 0;
  el("next").disabled = index === slides.length - 1;
  el("count").textContent =
    String(index + 1).padStart(2, "0") +
    " / " +
    String(slides.length).padStart(2, "0");
  window.scrollTo(0, 0);
}
function goto(i) {
  if (slides[i]) location.hash = String(i + 1);
}
el("jump").onchange = (event) => goto(Number(event.target.value));
el("next").onclick = () => goto(index + 1);
el("prev").onclick = () => goto(index - 1);
window.addEventListener("hashchange", show);
document.addEventListener("keydown", (event) => {
  if (
    event.altKey ||
    event.metaKey ||
    event.ctrlKey ||
    event.target === el("jump")
  )
    return;
  if (event.key === " " && event.target === document.body) {
    event.preventDefault();
    goto(index + (event.shiftKey ? -1 : 1));
    return;
  }
  const keys = {
    ArrowRight: index + 1,
    ArrowLeft: index - 1,
    PageDown: index + 1,
    PageUp: index - 1,
    Home: 0,
    End: slides.length - 1,
  };
  if (Object.hasOwn(keys, event.key)) {
    event.preventDefault();
    goto(keys[event.key]);
  }
});
let touch;
const stage = document.querySelector("main");
stage.addEventListener(
  "touchstart",
  (event) => {
    touch = event.touches.length === 1 ? event.touches[0] : null;
  },
  { passive: true },
);
stage.addEventListener(
  "touchend",
  (event) => {
    if (!touch || event.touches.length) return;
    const dx = event.changedTouches[0].clientX - touch.clientX;
    const dy = event.changedTouches[0].clientY - touch.clientY;
    if (
      Math.abs(dx) > 65 &&
      Math.abs(dx) > 2 * Math.abs(dy) &&
      !window.getSelection()?.toString()
    )
      goto(index + (dx < 0 ? 1 : -1));
    touch = null;
  },
  { passive: true },
);
if (document.fullscreenEnabled) {
  const full = el("full");
  full.hidden = false;
  full.setAttribute("aria-label", "Tela cheia");
  full.onclick = async () => {
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else await document.documentElement.requestFullscreen();
    } catch {
      full.hidden = true;
    }
  };
  document.addEventListener("fullscreenchange", () => {
    full.textContent = document.fullscreenElement ? "Sair" : "Tela cheia";
    full.setAttribute("aria-label", full.textContent);
  });
}
show();
document.body.classList.add("presenting");
for (const label of document.querySelectorAll("data")) {
  const value = Number(label.value);
  const bar = document.createElement("i");
  const signed = label.closest(".diverge");
  const length = Math.abs(value) * (signed ? 300 : 100);
  bar.style.setProperty("--bar", length + "%");
  if (signed)
    bar.style.setProperty("--from", (value < 0 ? 50 - length : 50) + "%");
  if (value < 0) bar.style.setProperty("--tone", "#f8b68e");
  label.before(bar);
}
async function cover() {
  const response = await fetch("./painel-verificado.json");
  if (!response.ok) throw Error();
  const rows = await response.json();
  if (!rows.length || !rows.every((row) => Number.isFinite(row.dea)))
    throw Error();
  const means = Array.from(new Set(rows.map((r) => r.subsetor)), (name) => {
    const sector = rows.filter((r) => r.subsetor === name);
    return sector.reduce((s, r) => s + r.dea, 0) / sector.length;
  });
  for (const value of means.sort((a, b) => b - a)) {
    const bar = document.createElement("i");
    bar.style.height = value * 100 + "%";
    el("profile").append(bar);
  }
  const mean = means.reduce((sum, value) => sum + value, 0) / means.length;
  const rate = mean.toLocaleString("pt-BR", {
    style: "percent",
    minimumFractionDigits: 1,
  });
  el("profile-note").textContent = "Uma barra por subsetor · média de " + rate;
}
cover().catch(() => {
  el("profile").textContent = "Gráfico indisponível. Consulte a versão em PDF.";
});
