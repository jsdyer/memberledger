from collections import defaultdict
from html import escape
import re
import unicodedata
from urllib.parse import urlencode


def money(cents):
    return f'{"−" if cents < 0 else ""}${abs(cents)/100:,.2f}'


def slug(pair):
    plain = (
        unicodedata.normalize("NFKD", " ".join(pair).replace("—", "-"))
        .encode("ascii", "ignore")
        .decode()
        .lower()
    )
    return re.sub(r"[^a-z0-9]+", "-", plain).strip("-")


def link(pair, prefix=""):
    return (
        prefix
        + "?"
        + escape(urlencode({"name": pair[0], "riding": pair[1]}), quote=True)
    )


def groups(data):
    result = defaultdict(list)
    for period in reversed(data["reports"]):
        for name, riding, caucus, *cents in period["rows"]:
            result[(name, riding)].append((period, caucus, cents))
    return result


def heading(pair):
    return f"{pair[0]} · {pair[1]}"


def table(history, categories):
    heads = "".join(
        f'<th scope="col">{i}</th>'
        for i in ["House report", "Caucus", *categories, "Total (CAD)"]
    )
    rows = []
    for p, caucus, amounts in history:
        fields = "".join(f"<td>{money(x)}</td>" for x in [*amounts, sum(amounts)])
        rows.append(
            f'<tr><th scope="row"><a href="{escape(p["source"])}">{escape(p["label"])}</a><br><small>{p["start"]} to {p["end"]}</small></th><td>{escape(caucus) or "—"}</td>{fields}</tr>'
        )
    return f'<div class="scroll" tabindex="0" aria-label="Quarterly expenses"><table class="compact"><caption>Reported expenses in Canadian dollars</caption><thead><tr>{heads}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'


def explain():
    return "<section><h2>Reading the accounts</h2><p>Each row covers one fiscal quarter. The total adds salaries, travel, hospitality and contracts in Canadian dollars. Salaries cover employees paid through the member’s office. The House reports credits as negative amounts. A missing quarter has no published row for that combination of name and riding.</p><p>Riding boundaries, staff, travel distances and time in office can change. A constituency can have expenses after a member leaves. The House also reports vacant seats separately. Select a quarter’s report to inspect the original figures and supporting disclosures.</p></section>"


def intro(pair, hist):
    p, _, v = hist[0]
    return f'{pair[0]} in {pair[1]} has {len(hist)} published quarters in this expense history. The four categories total {money(sum(v))} for {p["label"]}, ending {p["end"]}.'


def voting(pair):
    return (
        f'<aside id="votes" aria-label="House votes" data-name="{escape(pair[0])}" data-riding="{escape(pair[1])}">'
        '<a href="https://coolcode.ca/voterecord/">Search House votes by MP</a></aside>'
    )


def make_pages(data, config):
    histories = groups(data)
    for pair in map(tuple, config["examples"]):
        if pair not in histories:
            raise ValueError(f"Configured profile missing: {pair}")
        hist = histories[pair]
        desc = intro(pair, hist)
        note = config.get("profile_notes", {}).get(slug(pair))
        reading = (
            f'<p>Further reading · <a href="{escape(note["url"], quote=True)}">{escape(note["label"])}</a></p>'
            if note
            else ""
        )
        body = f'<p><a href="{link(pair,"../../")}">Compare any two reported quarters for {escape(pair[0])}</a></p>{voting(pair)}{reading}<script type="module" src="../../votes.mjs"></script><section class="panel"><h2>Quarterly spending history</h2>{table(hist,data["categories"])}</section>{explain()}'
        yield dict(
            slug=slug(pair),
            title=f"{pair[0]} expenses in {pair[1]}",
            description=desc,
            html=body,
            name=heading(pair),
            summary=f'{len(hist)} quarters · {hist[-1][0]["label"]} to {hist[0][0]["label"]}',
        )


def cards(pages, prefix):
    return (
        '<div class="cards">'
        + "".join(
            f'<a href="{prefix}{p["slug"]}/">{escape(p["name"])}<small>{escape(p["summary"])}</small></a>'
            for p in pages
        )
        + "</div>"
    )


def directory(pages):
    return (
        '<p>Each profile includes the full published series for that member and riding. For any other constituency or member in the source, <a href="../">search all quarterly reports</a>.</p>'
        + '<p><a href="sponsored-travel-2025/">2025 sponsored travel disclosures</a></p>'
        + cards(pages, "")
    )


def homepage(data, config, pages):
    hist = groups(data)
    default = tuple(config["default"])
    history = hist[default]
    p, _, v = history[0]
    examples = "".join(
        f'<a href="{link(pair)}" title="{escape(pair[1])}">{escape(pair[0])}</a>'
        for pair in config["examples"][:3]
    )
    return f"""<form id="search"><label>Find an MP or constituency<input type="search" id="query" placeholder="e.g. Halifax or Edmonton" autocomplete="off"></label><label>Member and riding<select id="member" required><option>{escape(heading(default))}</option></select></label><button type="submit">Show history</button></form>
<nav class="examples" aria-label="Try an MP"><strong>Try an MP</strong>{examples}</nav>
<p id="status" role="status">Search {len(hist):,} member and riding combinations across {len(data["reports"])} published quarters. Choose a result to view its history.</p>
<section class="panel" id="selection"><h2 id="selected" tabindex="-1">{escape(heading(default))}</h2><aside id="votes" aria-label="House votes"><a href="https://coolcode.ca/voterecord/">Search House votes by MP</a></aside><p><a href="#search">Choose another MP</a></p><p id="summary">{escape(intro(default,history))}</p><p><strong class="metric" id="metric">{money(sum(v))}</strong><br><span id="metric-label">Reported for {p["label"]}</span></p>
<div id="compare" hidden><h3>Compare two quarters</h3><div class="fields"><label>Earlier or reference quarter<select id="from"></select></label><label>Comparison quarter<select id="to"></select></label></div><p id="dates"></p><p id="delta" role="status"></p><div id="comparison-table"></div></div>
<details><summary>Quarterly history and House source links</summary><div id="history">{table(history,data["categories"])}</div></details></section>
<section><h2>Who sponsored an MP’s trip?</h2><p><a href="results/sponsored-travel-2025/">Explore 2025 sponsored travel</a> by member, destination and sponsor. The Ethics Commissioner publishes this annual series separately from the quarterly House expense reports.</p></section>
{explain()}<section><h2>Published member profiles</h2>{cards(pages,'results/')}<p><a href="results/">Browse expense profiles</a></p></section>
<p class="context">Source coverage runs from {data["reports"][0]["start"]} through {data["reports"][-1]["end"]}. Search text stays in your browser. Sharing a view includes your selected member, riding and quarters.</p>"""


def schema(data, base):
    return [
        {
            "@type": "Dataset",
            "@id": base + "#dataset",
            "name": "House of Commons members’ quarterly summary of expenditures",
            "description": "Quarterly published expenses by member, constituency and category. Amounts in the JSON are integer Canadian cents.",
            "creator": {
                "@type": "Organization",
                "name": "House of Commons of Canada",
                "url": "https://www.ourcommons.ca/",
            },
            "isBasedOn": data["source"],
            "license": "https://www.ourcommons.ca/en/important-notices",
            "temporalCoverage": data["reports"][0]["start"]
            + "/"
            + data["reports"][-1]["end"],
            "url": base,
            "distribution": {
                "@type": "DataDownload",
                "encodingFormat": "application/json",
                "contentUrl": base + "data/catalogue.json",
            },
        }
    ]
