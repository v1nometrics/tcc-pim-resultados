const slides = [...document.querySelectorAll("section")];
const el = (id) => document.getElementById(id);
let index;
function show() {
  const target = Number(location.hash.slice(1)) - 1;
  index = slides[target] ? target : 0;
  slides.forEach((s, i) => s.classList.toggle("active", i === index));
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
el("next").onclick = () => goto(index + 1);
el("prev").onclick = () => goto(index - 1);
window.addEventListener("hashchange", show);
document.addEventListener("keydown", (event) => {
  if (event.altKey || event.metaKey || event.ctrlKey) return;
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
if (document.fullscreenEnabled) {
  const full = el("full");
  full.hidden = false;
  full.onclick = async () => {
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else await document.documentElement.requestFullscreen();
    } catch {
      full.hidden = true;
    }
  };
  document.addEventListener(
    "fullscreenchange",
    () =>
      (full.textContent = document.fullscreenElement ? "Sair" : "Tela cheia"),
  );
}
show();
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
  const response = await fetch("./painel.json");
  if (!response.ok) throw Error();
  const rows = await response.json();
  const means = Array.from(new Set(rows.map((r) => r.subsetor)), (name) => {
    const sector = rows.filter((r) => r.subsetor === name);
    return sector.reduce((s, r) => s + r.dea, 0) / sector.length;
  });
  for (const value of means.sort((a, b) => b - a)) {
    const bar = document.createElement("i");
    bar.style.height = value * 100 + "%";
    el("profile").append(bar);
  }
}
cover().catch(() => {
  el("profile").textContent = "Gráfico indisponível. Consulte a versão em PDF.";
});
