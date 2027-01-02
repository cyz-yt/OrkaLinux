.pragma library

const LONG = {
    de: "dddd, d. MMMM",
    fr: "dddd d MMMM",
    it: "dddd d MMMM",
    es: "dddd, d 'de' MMMM",
    pt: "dddd, d 'de' MMMM"
}

function full(date, locale, lang) {
    const text = date.toLocaleDateString(locale, LONG[lang] || "dddd, d MMMM")
    return lang === "fr" && date.getDate() === 1 ? text.replace(" 1 ", " 1er ") : text
}

function short(date, locale, lang) {
    return date.toLocaleString(locale, lang === "de" ? "ddd d. MMM yyyy, HH:mm" : "ddd d MMM yyyy, HH:mm")
}
