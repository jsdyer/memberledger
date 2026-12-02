"""Render a fixed edition of the Commissioner's sponsored-travel report."""
from html import escape

def money(cents):
    return "—" if cents is None else f"${cents // 100:,}.{cents % 100:02d}"

def travel_page(edition):
    rows = edition["trips"]
    total = sum(sum(v for v in row["benefits"] if v is not None) for row in rows)
    body = []
    for row in rows:
        values = row["benefits"]
        cells = "".join(f"<td>{money(v)}</td>" for v in values)
        source = f'{edition["report"]}#page={row["page"]}'
        declaration = (f'<br><a href="{escape(row["declaration"])}">Individual filing</a>' if row.get("declaration") else '')
        body.append(f'<tr><th scope="row">{escape(row["member"])}</th><td>{escape(row["sponsor"])}</td>'
                    f'<td>{escape(row["destination"])}</td><td>{row["start"]} to {row["end"]}</td>'
                    f'{cells}<td>{money(sum(v for v in values if v is not None))}</td>'
                    f'<td><a href="{source}">Annual list, p. {row["page"] - 2}</a>{declaration}</td></tr>')
    categories = "".join(f"<th>{escape(label)}</th>" for label in edition["categories"])
    return f'''<p><strong>{len(rows)} trips · {len({r["member"] for r in rows})} members · {money(total)} CAD in reported benefits</strong></p>
    <p>The Conflict of Interest and Ethics Commissioner published this calendar-year list on March 24, 2026. The figures are benefits disclosed for each trip. The House reports taxpayer-funded member expenses separately. A dash means the annual list gives no amount in that category.</p>
    <label hidden id="travel-control">Filter by member, sponsor, destination or date<input id="travel-filter" type="search" placeholder="e.g. Jordan"></label><p id="travel-count" role="status"></p>
    <div style="overflow:auto" tabindex="0" aria-label="Sponsored travel disclosures"><table id="trips"><caption>2025 sponsored travel, Canadian dollars</caption><thead><tr><th>Member</th><th>Sponsor</th><th>Destination</th><th>Trip dates</th>{categories}<th>Total disclosed</th><th>Source</th></tr></thead><tbody>{"".join(body)}</tbody></table></div>
    <p><a href="../../data/sponsored-travel-2025.json">Download the transcribed edition (JSON, integer cents)</a> · <a href="https://www.ethicscanada.ca/en/list-of-sponsored-travel">All official annual reports</a> · <a href="https://www.ethicscanada.ca/en/public-registry">Individual public declarations</a></p><script type="module" src="../../travel.mjs"></script>'''
