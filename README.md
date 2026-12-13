# IBM Data and AI Platform Architecture

> Not an official IBM publication. Version 1.9. Last updated 13 December 2026.

I built this to walk customers and colleagues through IBM's data and AI stack without a slide deck. It is one architecture, shown four ways:

- **[Full architecture](https://sametkilictas.github.io/ibm-data-ai-architecture/):** every part and connection, with 33 guided tours.
- **[Architecture whiteboarding](https://sametkilictas.github.io/ibm-data-ai-architecture/whiteboarding.html):** the same picture, built up one decision at a time.
- **[Design your own](https://sametkilictas.github.io/ibm-data-ai-architecture/designer.html):** a canvas with the same parts that checks what you connect.
- **[Facts and sources](https://sametkilictas.github.io/ibm-data-ai-architecture/sources.html):** every dated claim, where it comes from and when I last checked it.

![The full architecture](docs/architecture.png)

The map covers watsonx.data, watsonx.data integration, watsonx.data intelligence, IBM Confluent, IBM Master Data Management, IBM Data Virtualization, Db2 Warehouse and Netezza, Cognos Analytics and Planning Analytics, watsonx.governance, watsonx Orchestrate, Red Hat OpenShift AI, IBM Content Cortex, business automation, IBM Integration, IBM Guardium, HashiCorp Vault, IBM Bob and IBM Concert Secure Coder.

This is a personal project. If something on it is wrong, please open an issue.

## Full architecture

Hover or tap a part to see what it does, what it connects to and where it can run. Tap a connection for a sample of what flows through it.

Above the diagram is a row of tours. Each one opens with a question, walks six to eight steps across the map and ends with a short answer. Nine tours apply to any industry. Open **Showing** to switch the reading to banking, telecom, airport, government, energy and utilities, or healthcare, and the row shows four tours for that industry. The first of those is an end-to-end journey.

Two switches change how much you see:

- **Depth:** Executive hides the sample payloads. Architect shows everything.
- **Lines:** Summary draws one line per flow. Detailed draws all 105 connections between parts, coloured by how fresh the data is. With detailed lines on, a tour step also lists its connections, where its parts run and the rules that apply.

There is a full screen mode for presenting, and an A3 poster to print.

![Detailed lines](docs/architecture-detailed.png)

## Architecture whiteboarding

This page is for running a workshop. It works back from the people who use the data to the sources, then adds governance, security and where to run. That makes 14 decision points. Each one gives the options, when to choose them, the IBM product, the mistake to avoid and a question for the room.

Above the board is the same row of use cases as on the full architecture: nine for any industry, four for each industry reading. Pick one, and Part 3 walks it across the board with the same steps. Until then, each decision card says which of its parts that use case needs.

Tap an option to record what the room decided: once for now, twice for later. One line of dots shows all 14 decisions, and the page keeps the session in your browser as you go. The walk in Part 3 checks each step against what you chose, and Part 4 suggests a path.

The last step opens **Your session**, with every decision and note in one place. From there you can save it as a file, send it as a link, export Markdown, or **Continue in the designer**.

Your session also holds a flow sheet: one row for each source and consumer, with the pattern, the freshness and the owner. It can start with a row for every consumer chosen in decision 1, and it says which of them still has no flow.

**Reset**, next to the count of decisions, clears the decisions or puts the whole whiteboard back to how it opens. You can undo it until you record the next decision.

![Presenting the whiteboard in full screen](docs/whiteboarding.png)

## Design your own

Add parts from the list, or your own shapes, and connect them. The designer knows the reference architecture, so it tells you when a connection is not possible or not recommended, why, and which route works instead. A review tab lists what the design still needs.

A design that starts from a whiteboard session brings its decisions, notes, flow sheet and where it runs. Change a decision in the designer and the session gets it too.

You can export to draw.io, PNG, SVG or a decision record, or share the whole design as a link. Designs stay in your browser. Nothing is uploaded.

![Designing with guidance for each part](docs/designer.png)

## Where it runs

Most products on the map run both as SaaS and self-managed. Two Confluent services are cloud only today: Tableflow and the Real-Time Context Engine. Set **Where it runs** to Self-managed and the pages swap them for a self-managed route, and reword the tours that depend on them. IBM Data Gate for Confluent is the opposite case and runs self-managed only.

![Dark theme with the self-managed view](docs/dark-self-managed.png)

## Rules by location

The globe in the top bar picks a location: the UAE, Saudi Arabia, Qatar, Türkiye, Kuwait, Jordan, Oman or the European Union. The pages then show that location's rules for each industry. There are 99 cards in all, and every card links to an official source. The pin next to the globe marks the parts where a rule keeps data in place, or sets conditions for it to leave.

Tours never name a country, a regulator or a law. Where a step depends on local rules, it points to the picker, or lists the rules of the location you picked.

The whiteboard and the designer do the same. A decision lists the rules that name its parts, in the card and in the decision guide. In the designer a part shows its rules, and the review warns when a rule keeps data in the country and the design runs somewhere else. Both exports name the location and the rules.

The cards are summaries for architecture conversations, not legal advice. Check the current texts with your legal and compliance teams. For the EU, directives are written into national law, so a member state's own text adds detail the cards do not carry.

## Share a view

**Set up this session** builds a link that opens the pages the way you want an audience to see them. The same choices work as URL parameters:

| Parameter | Example | What it does |
| --- | --- | --- |
| `ind` | `ind=banking,health` | Industry readings offered first |
| `uc` | `uc=bankkyc,hlmpi` | Use cases offered first, as tours on the full architecture and as walks on the whiteboard |
| `depth` | `depth=exec` | Executive depth |
| `lines` | `lines=detailed` | Opens the full architecture with detailed lines |
| `run` | `run=self` | Where it runs: `cloud`, `self` or `country` |
| `country`, `res` | `country=eu&res=1` | The location, and residency marks on |
| `s` | made by **Copy session link** | A whiteboard session carried inside the link |
| `parts`, `steps` | `parts=back,path&steps=1,3,5` | Whiteboard parts and decision points to step through |

A tour has its own link too, for example `index.html?ind=banking#trace-bankcredit`. The same use case on the whiteboard is `whiteboarding.html#forward-bankcredit-1`.

## Use it offline

The pages load nothing from other sites. Every footer links an offline copy as a zip. Unzip it and open `index.html`. The copy shows its version like the live site, so you can tell when yours is behind.

## Versions

Every page shows its version under the title and in the footer. Tap it to read what changed: one entry per version on the facts page, with what is new, changed and fixed. If the site has moved on since your last visit, the number carries a dot and the new versions are marked.

The second number goes up with each release. The first changes only when older links or saved sessions would stop working. A session file, its Markdown, a designer file and the designer's decision record say which version made them. Each release is tagged here with the same number, for example `v1.9`.

## Build and check

Each page is a single HTML file. Python 3 builds them, with no extra packages:

```
python3 src/build.py
python3 src/whiteboarding/wb2_build.py index.html whiteboarding.html
python3 src/designer/build.py index.html whiteboarding.html designer.html
python3 scripts/check_site.py
```

The build stops if the content contradicts itself, for example when a tour names a part that does not exist. `check_site.py` then checks that counts, dates and links agree across the pages and this README, and that tours stay neutral about place. If you change parts or connections, the build routes the detailed lines again, and that step needs Node.js.

To click through everything the way a reader would, there is a browser walk. It needs Node.js and Playwright:

```
npm install --no-save playwright
node scripts/walk_pages.js
```

Merging to `main` publishes the site. A workflow runs the check, copies the pages to the `gh-pages` branch and tags the commit with the version.

## Keeping it current

- Dated claims live in `src/facts.py`, each with its source and the day I checked it. On the first of each month a workflow opens every source link and raises an issue for broken links and for claims due a review.
- Every release gets an entry at the top of `src/changes.py`: the next version, the date, a short title and what is new, changed and fixed. That entry gives every page its version and its "Last updated" date, and the line at the top of this README has to match.

## Where things live

| Path | What is in it |
| --- | --- |
| `src/model.py` | Parts, connections and the cross-industry tours |
| `src/industries.py`, `src/journeys.py` | Industry readings, their tours and the end-to-end journeys |
| `src/answers.py`, `src/rulesteps.py` | The answer each tour ends on, and the steps that point to local rules |
| `src/countries.py`, `src/regs.py` | Locations and their rule cards |
| `src/deploy.py`, `src/facts.py` | Where each product runs, and the dated claims |
| `src/samples.py`, `src/screens.py` | Illustrative payloads and screens |
| `src/build.py`, `src/tour3.js`, `src/theme.py` | The full architecture page, and what all pages share |
| `src/whiteboarding/` | The whiteboard |
| `src/designer/` | The designer and the line routing |
| `scripts/` | The site check, the browser walk, the link check and publishing |

The line routing follows the orthogonal connector routing of Wybrow, Marriott and Stuckey, as used in libavoid. The fonts are IBM Plex, under the SIL Open Font License.

Not an official IBM publication.
