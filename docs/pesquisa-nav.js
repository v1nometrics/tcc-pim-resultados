// As páginas de dados são em português. Conserve o idioma da leitura na volta.
const researchLang = new URLSearchParams(location.search).get("lang");
const studyLocale = ["en", "es"].includes(researchLang)
  ? researchLang
  : "pt-BR";
const portfolio =
  "https://v1torres.dev" + (studyLocale === "en" ? "" : "/" + studyLocale);
const study = portfolio + "/lab/tcc-pim";
function prepararLink(link) {
  if (link.matches("#back, [data-slides]")) {
    const origem = new URLSearchParams(location.search);
    const destino = new URL(link.href);
    if (studyLocale !== "pt-BR") destino.searchParams.set("lang", studyLocale);
    for (const chave of ["indicador", "ano", "subsetor", "base"]) {
      if (origem.has(chave)) {
        destino.searchParams.set(chave, origem.get(chave));
        if (link.id === "back") destino.hash = "dados";
      }
    }
    link.href = destino.href;
    return;
  }
  if (link.origin === "https://v1torres.dev") {
    link.pathname = link.pathname.replace(
      /^\/pt-BR(?=\/|$)/,
      studyLocale === "en" ? "" : "/" + studyLocale,
    );
    link.hreflang = studyLocale;
  } else if (
    studyLocale !== "pt-BR" &&
    !link.getAttribute("href").startsWith("#")
  ) {
    const url = new URL(link.href);
    const raiz = new URL("./", location.href);
    const paginas = ["", "index.html", "revisoes.html", "apresentacao.html", "edicao-2026-1.html", "edicao-2026-2.html", "edicao-2026-3.html"];
    if (
      paginas.some((nome) =>
        [raiz.href, "https://v1nometrics.github.io/tcc-pim-resultados/"].some(
          (inicio) => link.origin + link.pathname === inicio + nome,
        ),
      )
    ) {
      url.searchParams.set("lang", studyLocale);
      link.href = url.href;
    }
  }
}

// Uma pessoa pode voltar antes que os scripts deferidos e os dados cheguem.
// Após a leitura do HTML o painel passa a cuidar das escolhas ao vivo.
function duranteLeitura(evento) {
  const link = evento.target.closest("a[href]");
  if (link) prepararLink(link);
}
function conectar() {
  document.removeEventListener("click", duranteLeitura, true);
  document.querySelectorAll("a[href]").forEach(prepararLink);
}
if (document.readyState === "loading") {
  document.addEventListener("click", duranteLeitura, true);
  document.addEventListener("readystatechange", conectar, { once: true });
} else conectar();
