"""Regelbasiertes Konzeptlexikon für die Forschungsfragenanalyse und Query-Erweiterung.

Zweck: Deutsche Forschungsfragen sollen gegen die überwiegend englischen
Katalogtexte (`name`, `category`, `parts`) suchbar werden. Das Lexikon ist eine
einfache, vollständig einsehbare Übersetzungs- und Themenabbildung
(Auslöser-Wörter -> englische Suchbegriffe), KEIN semantisches Modell.

Herkunft und Einschränkungen (wichtig für die Evaluation):
- Das Lexikon wurde aus allgemeinem Fachwissen und dem Vokabular der
  Katalogtexte erstellt, NICHT aus den Ground-Truth-ZUORDNUNGEN (Blatt
  gt_datsets). EHRLICHER VORBEHALT: Der Autor hat die Ground Truth VOR dem
  Schreiben des Lexikons gelesen (Bestandsaufnahme). Einzelne Begriffe
  (z. B. „offshoring“, „kapitalstrom“) können dadurch von den Fallformulierungen
  beeinflusst sein. Die Evaluation ist deshalb als Entwicklungs-/Plausibilitäts-
  test zu lesen, nicht als blinder Test (siehe docs/KONZEPT.md).
- Es ist nicht vollständig. Fachbegriffe außerhalb des Lexikons werden nur über
  direkte Wortübereinstimmung gefunden.
- Nach dem Erstlauf der Evaluation wird es nicht auf die Ground Truth
  nachjustiert (siehe docs/KONZEPT.md, Abschnitt Evaluation).
"""

from __future__ import annotations

from dataclasses import dataclass

LEXICON_VERSION = "1.0"


@dataclass(frozen=True)
class Concept:
    id: str
    label: str  # deutsche Bezeichnung für die Anzeige (Themenbereich)
    triggers: tuple[str, ...]  # Teilstrings (kleingeschrieben) im Fragetext
    expansion: tuple[str, ...]  # englische Suchbegriffe für BM25


CONCEPTS: tuple[Concept, ...] = (
    Concept("kredit", "Kreditvergabe / Kredite",
            ("kredit", "darlehen", "loan", "lending", "credit"),
            ("credit", "loans", "lending", "borrowers")),
    Concept("verschuldung", "Verschuldung",
            ("verschuldung", "schulden", "debt", "leverage"),
            ("debt", "borrowers", "credit", "loans")),
    Concept("zinsen", "Zinsen / Zinssätze",
            ("zins", "interest rate", "zinsmarge"),
            ("interest", "rate", "mfi")),
    Concept("bilanz", "Bilanzdaten",
            ("bilanz", "balance sheet", "eigenkapital", "bilanzsumme"),
            ("balance", "sheet")),
    Concept("jahresabschluss", "Jahresabschlüsse / Unternehmenskennzahlen",
            ("jahresabschluss", "jahresabschlüsse", "umsatz", "gewinn", "produktivität",
             "beschäftigung", "arbeitskosten", "unternehmensinvestition", "sachanlagen",
             "performance", "profitability", "financial statement", "profit", "revenue",
             "employment", "productivity", "corporate investment", "capex", "capital expenditure"),
            ("annual", "financial", "statements", "corporations")),
    Concept("guv", "Gewinn- und Verlustrechnung / Erträge",
            ("gewinn- und verlust", "guv", "profit and loss", "gebühr", "provision",
             "ertrag", "fee", "income"),
            ("profit", "loss", "accounts")),
    Concept("wertpapier", "Wertpapiere / Anleihen",
            ("wertpapier", "anleihe", "bond", "securit", "aktie", "equity", "isin",
             "rendite", "yield"),
            ("securities", "holdings")),
    Concept("fonds", "Investmentfonds",
            ("fonds", "fund"),
            ("investment", "funds", "fund")),
    Concept("direktinvestition", "Direktinvestitionen / Internationalisierung",
            ("direktinvestition", "fdi", "direct investment", "auslandsbeteiligung",
             "übernahme", "internationalisierung", "tochtergesellschaft", "multinational"),
            ("direct", "investment", "microdatabase", "international")),
    Concept("aussenhandel", "Außenhandel / Dienstleistungen / Kapitalverkehr",
            ("dienstleistung", "handel", "export", "import", "offshoring", "trade",
             "services", "kapitalstrom", "kapitalströme", "kapitalverkehr", "sanktion"),
            ("trade", "services", "international", "financial", "capital", "transactions")),
    Concept("auslandsposition", "Auslandspositionen / Wechselkurs",
            ("auslandsposition", "auslandsforderung", "auslandsverbindlichkeit",
             "grenzüberschreitend", "wechselkurs", "devisen", "fremdwährung",
             "external position", "foreign"),
            ("external", "position", "foreign")),
    Concept("haushalte", "Haushalte / private Vermögen",
            ("haushalt", "household", "privathaushalt", "vermögen", "wealth", "finanzkompetenz"),
            ("households", "household", "panel", "finances")),
    Concept("umfrage", "Befragungen / Erwartungen",
            ("umfrage", "befragung", "survey", "erwartung", "expectation", "panel"),
            ("survey", "panel", "online")),
    Concept("immobilien", "Immobilien / Mieten",
            ("immobilie", "miete", "wohnung", "real estate", "housing", "hauspreis"),
            ("real", "estate", "housing")),
    Concept("patente", "Patente / Innovation",
            ("patent", "innovation"),
            ("patent", "patents", "bibliographical")),
    Concept("insolvenz", "Insolvenz",
            ("insolvenz", "insolvency", "zahlungsausfall"),
            ("insolvency",)),
    Concept("geldmarkt", "Geldmarkt",
            ("geldmarkt", "money market", "overnight"),
            ("money", "market", "unsecured", "secured")),
    Concept("banken", "Banken / Kreditinstitute",
            ("bank", "kreditinstitut", "sparkasse", "mfi"),
            ("banks", "bank", "mfi", "institutions")),
    Concept("stammdaten", "Bankenstammdaten / Bankengruppen",
            ("stammdaten", "master data", "bankengruppe", "bankgröße", "sparkassen", "genossenschaft"),
            ("master", "data", "mfis")),
    Concept("unternehmen", "Unternehmen",
            ("unternehmen", "firma", "firmen", "firm", "corporation", "enterprise",
             "company", "companies", "nichtfinanzielle"),
            ("enterprises", "corporations", "non-financial", "firms")),
    Concept("kreditregister", "Kreditregister / Kreditnehmer",
            ("kreditregister", "millionenkredit", "kreditnehmer", "borrower", "credit register"),
            ("register", "borrowers", "credit")),
    Concept("geldpolitik", "Geldpolitik / Zinsweitergabe",
            ("geldpolitik", "monetary policy", "negativzins", "zinsweitergabe"),
            ("interest", "rate", "rates", "mfi")),
    Concept("geo", "Regionale / georeferenzierte Daten",
            ("georeferenz", "regional", "raster", "koordinat", "geo-"),
            ("georeferenced",)),
)

# Auslöser für die Beobachtungseinheit (Teilstrings, kleingeschrieben).
UNIT_TRIGGERS: dict[str, tuple[str, ...]] = {
    "Bank": ("bank", "banken", "kreditinstitut", "sparkasse", "institut"),
    "Unternehmen": ("unternehmen", "firma", "firmen", "konzern", "tochtergesellschaft",
                    "firm", "corporation", "company", "companies"),
    "Haushalt": ("haushalt", "verbraucher", "household", "privatperson"),
    "Wertpapier": ("wertpapier", "anleihe", "aktie", "isin", "bond", "securit"),
    "Immobilie": ("immobilie", "wohnung", "miet", "housing", "real estate"),
}

# Zuordnung der Katalog-`category` zu einer Beobachtungseinheit (HEURISTIK).
# Der Katalog besitzt kein eigenes Feld für die Beobachtungseinheit.
CATEGORY_TO_UNIT: dict[str, str] = {
    "Banks": "Bank",
    "Enterprises": "Unternehmen",
    "Households": "Haushalt",
    "Securities": "Wertpapier",
    "Real estate": "Immobilie",
}

# Begriffe, die vor der Trigger-Suche entfernt werden, weil sie Akteure bzw.
# Datenanbieter benennen und nicht die Untersuchungseinheit
# (z. B. enthält „Bundesbank“ den Teilstring „bank“).
IGNORIERE_VOR_TRIGGER: tuple[str, ...] = (
    "bundesbank", "zentralbank", "central bank", "ezb", "eurosystem",
)

FREQUENCY_TRIGGERS: dict[str, tuple[str, ...]] = {
    "Daily": ("täglich", "tagesdaten", "daily", "tagesfrequenz"),
    "Monthly": ("monatlich", "monatsdaten", "monthly"),
    "Quarterly": ("quartalsweise", "vierteljährlich", "quartal", "quarterly"),
    "Bi-annual": ("halbjährlich", "bi-annual", "semiannual"),
    "Annual": ("jährlich", "jahresbasis", "jahresdaten", "annual", "pro jahr"),
}

REGION_TRIGGERS: dict[str, tuple[str, ...]] = {
    "Deutschland": ("deutschland", "deutsch", "germany", "german "),
    "Euroraum": ("euroraum", "eurozone", "euro area", "europa", "eu-"),
    "International": ("international", "ausland", "weltweit", "global"),
}

STOPWORDS_DE_EN: frozenset[str] = frozenset(
    """
    der die das den dem des ein eine einen einem einer eines und oder aber auch als
    auf aus bei bis durch für gegen im in ist mit nach nicht ob um von vom vor
    wie wird werden wurde wurden zu zum zur über unter sich sie es sind war sein
    welche welcher welchen welches welchem wer was wo wann warum wieso dabei dazu
    hierzu dafür damit sowie sowohl insbesondere ich möchte soll sollen untersuchen
    untersuche interessiert mich besonders diese diesem dieser dieses
    the a an of to on for with by from at as is are was were be been this
    that these those it its how what which who why when where
    """.split()
)
