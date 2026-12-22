// As páginas de dados são em português. Conserve o idioma da leitura na volta.
const researchLang = new URLSearchParams(location.search).get("lang");
const studyLocale = ["en", "es"].includes(researchLang)
  ? researchLang
  : "pt-BR";
const portfolio =
  "https://v1torres.dev" + (studyLocale === "en" ? "" : "/" + studyLocale);
const study = portfolio + "/lab/tcc-pim";
for (const link of document.querySelectorAll("a[href]")) {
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
    const paginas = ["", "index.html", "revisoes.html", "apresentacao.html"];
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
