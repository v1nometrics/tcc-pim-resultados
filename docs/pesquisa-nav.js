// O painel e os slides são em português. Só o estudo alterna de idioma.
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
    link.origin === "https://v1nometrics.github.io" &&
    link.pathname === "/tcc-pim-resultados/"
  ) {
    const url = new URL(link.href);
    url.searchParams.set("lang", studyLocale);
    link.href = url.href;
  }
}
