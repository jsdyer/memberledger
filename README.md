# Member Ledger

[Search Canadian MP expenses](https://coolcode.ca/memberledger/). Find a name or riding, select the published combination and compare any two quarters. The first result shows Lena Metlege Diab in Halifax West.

<!-- coolcode:guide -->
Look up an MP or constituency to compare quarterly salaries, travel, hospitality and contracts. Select two quarters for the difference in each category, or expand the history to open the original House reports. The timeline keeps a member’s riding as published and lists vacant seats separately. A missing quarter means the House supplied no row for that name and riding.
Select **See how this MP voted** when Vote Record can match the published name and riding. Its House roll calls cover a separate date range.
The 2025 sponsored travel table has a separate annual source. Search all 19 trips by member, sponsor or destination and open the original report page for each figure.
<!-- /coolcode:guide -->

Try [Tako Van Popta in Langley Township—Fraser Heights](https://coolcode.ca/memberledger/results/tako-van-popta-langley-township-fraser-heights/) and follow the voting link. The [quarter comparison](https://coolcode.ca/memberledger/?name=Tako+Van+Popta&riding=Langley+Township%E2%80%94Fraser+Heights&from=2026-q4&to=2027-q1) compares January–March and April–June 2026. The House labels quarters by the fiscal year ending in March.

## Following an MP’s votes

The interactive comparison and permanent expense profiles fetch the same public [Vote Record roster](https://coolcode.ca/voterecord/data/members.json). No search text, selected member or quarter is sent in that request. In the browser we compare the full name and riding, ignoring differences in case, accents, punctuation and spacing. A single matching House identifier opens that MP’s saved divisions across dates and ridings. The linked address includes the public member identifier. Vote Record links to each official roll call. Absence from a roll alone cannot establish why someone has no recorded choice.

If no unique match exists or the roster cannot load, the link opens manual search instead. A changed name, changed riding or a term outside the saved votes can prevent a match. Vacancy rows have no personal voting link. Expense comparisons work independently. Visitors arriving with an unrecognized member and riding are asked to choose a history.

## Data and interpretation

The House of Commons publishes a [Summary of Expenditures](https://www.ourcommons.ca/proactivedisclosure/en/members) for each reporting quarter. The original release here spans July 1, 2020 through June 30, 2026. Each period retains the House report URL, the exact CSV download URL, fiscal year and calendar dates. Its row layout is name, constituency, caucus and four amounts in integer Canadian cents. The four categories follow the source order. The displayed total sums those categories. Figures are nominal CAD and may include credits. Staff salaries refer to members’ employees.

Grouping uses the reported full name, omitting honorifics and repeated spaces, paired with the exact published constituency. The House detail URLs carry quarter-specific identifiers. A changed constituency or a different published name can therefore produce a separate history. Vacancies retain the House’s label. Changes of caucus stay visible against the dated reports. Expenses may continue to be reported after an election or departure. The first release has 8,891 records and 647 distinct combinations across 24 quarters.

The browser searches only the local snapshot. Text entered in the search field stays local. The shareable URL records the selected name, constituency and comparison quarters. The independently compiled presentation links to the House’s [source and reuse notices](https://www.ourcommons.ca/en/important-notices).

## Expand or customize

1. Change the starting member and riding in `web/config.json`. Add an exact name and riding pair to `examples` for a new permanent profile. To attach a published field note to a profile, add its slug, link label and URL to `profile_notes`. The first three examples appear beside search. All published pairs are searchable independently of that list. Vote Record maintains its own roster with no additional collector here. If its export changes, review the profile tuple and link format in `web/votes.mjs` and `web/model.mjs` and update the browser fixture.
2. Run `python3 scripts/refresh.py` online. It follows the official quarter index, downloads each linked summary CSV, validates its columns and cents, retains older periods that roll off the index, and stages a checked catalogue. The collector requires no key. Review the source reports if validation fails. A failed run does not publish.
3. Run `node --test tests/*.test.mjs`, `python3 -m unittest discover -s tests -v` and `python3 scripts/build.py`. The offline build puts the app, saved profiles, results directory and canonical sitemap in `dist/`. To preview run `python3 -m http.server --directory dist`. For browser tests install `tests/browser-requirements.txt` and Chromium, then run `python3 tests/browser_smoke.py`.
4. Push to main for the checked GitHub Pages deployment. The monthly `refresh.yml` supports manual dispatch, commits validated data and starts Pages. `web/data/status.json` reports the UTC check time, row count, quarter count and latest published quarter end. A successful check can leave the latest reporting period unchanged. The schedule guard maintains the refresh and guard allowlist.
