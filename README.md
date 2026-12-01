# IBM Data and AI Platform Architecture

**An interactive reference architecture and a whiteboarding guide for IBM data and AI.**

> Not an official IBM publication. Last updated 1 December 2026.

Two interactive pages about one data and AI architecture. They show how data moves through watsonx.data integration, IBM Confluent and IBM Master Data Management into the watsonx.data lakehouse, how watsonx.data intelligence governs it, and how watsonx.governance, watsonx Orchestrate, Red Hat OpenShift AI, IBM Content Cortex, IBM Integration, IBM Guardium, HashiCorp Vault, IBM Bob and IBM Concert Secure Coder fit around it. Both pages also show where each part can run: as a managed cloud service, self-managed, or both.

Live pages:
- Full architecture: https://sametkilictas.github.io/ibm-data-ai-architecture/
- Architecture whiteboarding: https://sametkilictas.github.io/ibm-data-ai-architecture/whiteboarding.html

![The full architecture](docs/architecture.png)

The top bar on both pages carries the title, the line "Not an official IBM publication", and three controls:
- A switcher between **Full architecture** and **Architecture whiteboarding**, with the current page highlighted.
- **GitHub**, a link to this repository.
- **Dark** or **Light**, which switches the colour theme. Your browser remembers the choice, and both pages use it.

On a computer the top bar stays in view while you scroll. The first time the selectors come into view, a short highlight points out where to switch the industry and depth and, on the full architecture, where to pick a use case. It stops showing once you open the selector.

## Full architecture

`index.html` shows the whole architecture at once.

- **Explore:** hover or tap any part for what it does, what it connects to and where it can run. Hover or tap a connection for an illustrative screen and a sample payload of what flows through it. Open a regulation card to highlight the parts it affects.
- **Guided tours:** the row of tours above the diagram stays visible. Pick one to follow a use case step by step. **One source, many paths** follows one core database as its changes reach analysts in minutes, a fraud agent in seconds and a rare question in place, and shows what keeps those paths consistent. The tour bar shows the step dots, **Play** and **Exit tour**, and the tour card has **Back** and **Next**. The arrow keys step through; Escape ends the tour.
- **Full screen:** the **Full screen** button sits next to the zoom buttons and works while you explore or during a tour. The tours, tour bar, tour card and zoom stay available. **Exit full screen** or Escape returns to the page.
- **Showing:** the one-line summary above the diagram folds the industry reading, depth and deployment choices away. Open it to switch the reading to banking, telecom, airport, government, energy and utilities, or healthcare. The architecture stays the same; labels, roles, tours, samples and regulations change.
- **Depth:** **Executive** hides sample payloads and the payload list in each tour step. **Architect** shows everything.
- **Print A3 poster:** prints the diagram on one A3 landscape page, in the current reading and deployment view, with the legend and the disclaimer. Use "Save as PDF" in the print dialog to keep a file.
- **Use cases:** a section further down lists every tour for the current reading, each with **Take the tour**.

## Architecture whiteboarding

`whiteboarding.html` draws the same architecture backwards, starting from the people and systems that use data:

1. **Work back:** eight decisions from consumers to sources, each with options, when to choose them, the IBM product, the mistake to avoid and a question to ask the room. Decision 7, how the data gets in, is made per flow (one source, one consumer and its freshness), because one source often needs several patterns.
2. **Add trust:** data intelligence, security, AI governance, build with IBM Bob, and where to run.
3. **Walk forward:** one record crosses the board end to end, in each industry reading.
4. **Choose a path:** start small, start big, modernize an existing estate, or sovereign and regulated, each with its first 90 days.

The board uses the same containers as the full architecture, with Red Hat OpenShift AI and the OpenShift infrastructure layer added.

![Presenting the whiteboard in full screen](docs/whiteboarding.png)

- **Step through:** the part tabs and step dots above the board stay visible. The guide card next to the board has **Back** and **Next**, and the arrow keys step through. Pointers on the board call out what each step adds.
- **Decision guides:** numbered pins open a guide that compares the options, says what each one leads to, and where the products involved can run. **How to read the board** explains the colours, shapes and pins.
- **Where to start?** Five questions about what is in place, where things must run, team scope, funding and regulators. The answer opens the matching path with the matching deployment view.
- **Session record:** each decision card has **Record the room's decision**. Several options can apply: tap an option once for **Now**, twice for **Later**, again to clear, and add notes. The board redraws to match and keeps the decided view through every later step and part: parts chosen now are outlined in green, later ones are dashed, and parts not chosen fade. **Decisions on board** switches that view off and on. **Session record** shows every decision point with what was recorded, plus a **flow sheet** with one row per source, consumer, pattern, freshness and owner. It downloads all of it as Markdown, copies it or prints it. Each export includes a link that opens the same view (industry reading, depth and where it runs) and a link to every step. The record stays in the browser that made it.
- **Showing:** the one-line summary folds the industry, depth and deployment choices away, as on the full architecture.
- **Depth:** **Executive** gives each decision as why it matters, the options by name, the decision, what follows, an industry example and a question for the room, with a button to open the full comparison. **Architect** adds products, sources and every option in detail.
- **Present full screen:** shows only the board and the guide. A presenter bar stays at the bottom with **Back**, the current step, the colour key, zoom, the whole-board view and **Next**. Escape leaves full screen.
- **More on the page:** an integration pattern catalogue; **Common blends**, six combinations of patterns that one source or one consumer often needs (snapshot then changes, capture once and fan out, stream and keep history, copy what is used and query the rest in place, entity plus facts, documents with passages and tables), with the rules that keep them safe; a repository chooser; and a guide for running a live session. The session guide includes a blank board with the same containers, each labelled with the numbered question it answers. Download it as an SVG for any whiteboard tool that imports images, or print it on A3.

Each step links into the matching tour on the full architecture.

## Where it runs

The **Where it runs** choice in the Showing panel changes the diagram on both pages:

| Choice | What changes |
| --- | --- |
| Any | Nothing on the diagram. Each part's details still say where it can run. |
| Managed cloud | Cloud-only parts are outlined in blue and marked "cloud only". Every other product carries a "SaaS" tag. |
| Self-managed | Cloud-only parts are replaced by their self-managed route: an amber, dashed box marked "self-managed route", with its connections drawn in amber and relabelled (for example, "zero copy" becomes "writes Iceberg"). Every other product carries a "self-managed" tag. |
| In-country | As self-managed, with a reminder to check each provider's regions before relying on a cloud service for in-country data. |

When a part is swapped, everything about it follows: the hover and click details, the connection details, the part names in tours, and the decision guides describe the self-managed route, not the cloud service. A key under the diagram explains the marks, and the parts that change flash briefly when you switch.

Two parts are cloud only today, and each has a self-managed route:

| Cloud only | Self-managed route |
| --- | --- |
| Confluent Tableflow, not available for Confluent Platform, and not offered in every region (the AWS UAE region, me-central-1, is one without it) | The Apache Iceberg Sink Connector on Kafka Connect, writing into watsonx.data through its Iceberg REST catalog. You take on the schema evolution, type mapping, CDC handling and table maintenance that Tableflow automates. |
| Confluent Real-Time Context Engine, fully managed in Confluent Cloud | A design option, not a product: Flink on Confluent Platform keeping live state in OpenSearch or Cassandra in watsonx.data, reached by agents through MCP tools in watsonx Orchestrate. |

Every other product with deployment details on the pages runs both as SaaS and self-managed. Some features differ by edition: the managed MCP servers come with the SaaS editions of watsonx.data and watsonx.data intelligence, and the Tableflow and Netezza Nexus integrations in watsonx.data are documented for watsonx.data as a Service. Each deployment fact links to its vendor source and shows the date it was checked.

![Dark theme with the self-managed view](docs/dark-self-managed.png)

## Tailor a session to its audience

**Set up this session** on either page picks what an audience sees first and gives you a link to share. The link only sets the starting view: anyone who opens it can choose **Show everything** or open any other item.

| Page | You choose | Presets |
| --- | --- | --- |
| Full architecture | Industry readings, use case tours, depth, where it runs | Executive briefing (three cross-industry tours, without payloads), architecture deep dive, industry workshop (the current reading and its tours), sovereign and regulated (government, healthcare and banking tours, in-country view) |
| Architecture whiteboarding | Industries, parts, decision points, depth, where it runs | Executive briefing (five key decisions and where to start), architecture deep dive, industry workshop (the current industry, every part), sovereign and regulated (location, security and model decisions, in-country view) |

The same choices work as URL parameters:

| Page | Parameter | Example | Effect |
| --- | --- | --- | --- |
| Both | `ind` | `ind=banking,health` | Industry readings offered first |
| Both | `depth` | `depth=exec` | Executive depth; the switcher and links between the pages keep it |
| Both | `run` | `run=self` | Where it runs: `cloud`, `self` or `country` |
| Full architecture | `uc` | `uc=bankkyc,hlmpi` | Use case tours offered first. An industry with none of its tours listed keeps all of them |
| Architecture whiteboarding | `parts` | `parts=back,path` | Parts to step through: `back`, `trust`, `forward`, `path` |
| Architecture whiteboarding | `steps` | `steps=1,3,5` | Decision points 1 to 13 to step through |

Examples:
- `index.html?ind=banking&uc=bankkyc,bankcredit&depth=exec`
- `whiteboarding.html?ind=government&parts=back,trust,path&steps=4,7,10,13&depth=exec&run=country`

## Sources and keeping them current

Sources sit next to the claims they support. Product details link to IBM, Red Hat, Confluent and HashiCorp pages. Regulation cards link only to official government and regulator pages for the UAE and Saudi Arabia.

The regulation cards are summaries to guide architecture decisions, not legal advice. Screens and payloads on connections are illustrative, drawn for this page, and not captured from a product.

A GitHub Action, **Check source links**, runs on the first of each month and can be started by hand from the Actions tab. It opens every source link in both pages. When a link is broken, it opens an issue called "Source links to review", or adds to it if one is open. Sites that refuse automated requests are listed separately to check in a browser. To run the same check locally:

```
python3 scripts/check_links.py index.html whiteboarding.html
```

When you re-check a claim, update the dates: `CHECKED` in `src/deploy.py` for deployment facts, and `UPDATED` in `src/theme.py` for the page footer and this README.

## Sharing

Both pages carry share-card tags, so a link pasted into LinkedIn, Slack or Teams shows a title, a summary and a picture of the diagram (`og-architecture.png` and `og-whiteboarding.png`). For the repository's own preview, upload `docs/social-preview.png` under **Settings → General → Social preview**.

## Search

Each page carries the tags search engines use to understand and show it:

- A unique title under 60 characters and a description under 160 characters.
- A canonical URL, so search engines treat the GitHub Pages address as the original.
- Robots rules that allow indexing and large image previews.
- Structured data in JSON-LD: the site, the page as a technical article with the topics it covers and the date it changed, and a breadcrumb on the whiteboarding page.
- One h1 per page that names the topic.
- A favicon and an Apple touch icon.

`sitemap.xml` lists both pages with their last-modified date. Search engines only read `robots.txt` at the root of a host, which for this project site belongs to the `sametkilictas.github.io` repository, so this repository has none and everything stays crawlable.

To get the pages indexed sooner, add `https://sametkilictas.github.io/ibm-data-ai-architecture/` as a URL-prefix property in Google Search Console and in Bing Webmaster Tools, then submit `sitemap.xml` in each. When you change `UPDATED_ISO` in `src/theme.py`, regenerate the sitemap with `python3 -c "import sys; sys.path.insert(0, 'src'); import theme; open('sitemap.xml', 'w').write(theme.sitemap())"`.

## Rebuild

Each page is one self-contained HTML file, generated with Python 3 and no extra packages. Run both from the repository root:

```
python3 src/build.py
python3 src/whiteboarding/wb2_build.py index.html whiteboarding.html
```

The first command writes `index.html`. In the second, the first argument is the link to the full architecture and the second is the output file.

| File | Holds |
| --- | --- |
| `src/model.py` | Parts, connections, descriptions, cross-industry tours and product sources |
| `src/deploy.py` | Where each product can run, the self-managed routes for cloud-only parts, their sources and the date they were checked |
| `src/industries.py` | Industry labels, roles and tours |
| `src/regs.py` | Regulation cards and their official sources |
| `src/samples.py` | Sample payloads per connection and industry |
| `src/screens.py` | Illustrative screens per connection |
| `src/tour3.js` | Full architecture behaviour: hover, pan and zoom, tours, full screen, pickers, depth, session setup and the A3 poster |
| `src/theme.py` | Shared top bar and disclaimer, light and dark themes, the selector highlight, the Where it runs choice, share-card tags and footer |
| `src/build.py` | Assembles `index.html` |
| `src/whiteboarding/wb_content.py` | Whiteboarding step text, industry walks, paths, patterns, repositories and sources |
| `src/whiteboarding/wb2_model.py` | The whiteboard board: the architecture's containers plus OpenShift AI and the OpenShift infrastructure layer |
| `src/whiteboarding/wb2_content.py` | What each step draws, its decision pin, pointers and decision guide |
| `src/whiteboarding/wb2.css`, `wb2.js` | Whiteboard look and behaviour: drawing, camera, decision guides, present mode and presenter bar, pickers, depth, session setup, session record and the starting check |
| `src/whiteboarding/wb2_build.py` | Assembles `whiteboarding.html`, including the blank board |
| `scripts/check_links.py`, `.github/workflows/check-links.yml` | The monthly source link check |
| `docs/` | README screenshots and the repository social preview image |
| `favicon.svg`, `apple-touch-icon.png`, `sitemap.xml` | Icons and the sitemap for search engines |

Not an official IBM publication.
