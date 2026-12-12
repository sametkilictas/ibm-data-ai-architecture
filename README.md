# IBM Data and AI Platform Architecture

**An interactive reference architecture, a whiteboarding guide and an architecture designer for IBM data and AI.**

> Not an official IBM publication. Last updated 12 December 2026.

Three interactive pages about one data and AI architecture, and a fourth that holds their facts and sources. They show how data moves through watsonx.data integration, IBM Confluent and IBM Master Data Management into the watsonx.data lakehouse, how watsonx.data intelligence governs it, and how watsonx.governance, watsonx Orchestrate, Red Hat OpenShift AI, IBM Content Cortex, IBM Integration, IBM Guardium, HashiCorp Vault, IBM Bob and IBM Concert Secure Coder fit around it. All three pages also show where each part can run: as a managed cloud service, self-managed, or both. The third page lets you design your own architecture from the same parts.

Live pages:
- Full architecture: https://sametkilictas.github.io/ibm-data-ai-architecture/
- Architecture whiteboarding: https://sametkilictas.github.io/ibm-data-ai-architecture/whiteboarding.html
- Design your own: https://sametkilictas.github.io/ibm-data-ai-architecture/designer.html
- Facts and sources: https://sametkilictas.github.io/ibm-data-ai-architecture/sources.html

![The full architecture](docs/architecture.png)

The top bar on every page carries the title, the line "Not an official IBM publication", and three controls:
- A switcher between **Full architecture**, **Architecture whiteboarding** and **Design your own**, with the current page highlighted.
- **GitHub**, a link to this repository.
- **Dark** or **Light**, which switches the colour theme. Your browser remembers the choice, and every page uses it.

On a computer the top bar stays in view while you scroll. The first time the selectors come into view, a short highlight points out where to switch the industry and depth and, on the full architecture, where to pick a use case. It stops showing once you open the selector.

## Full architecture

`index.html` shows the whole architecture at once.

- **Explore:** hover or tap any part for what it does, what it connects to and where it can run. Hover or tap a connection for an illustrative screen and a sample payload of what flows through it. Open a regulation card to highlight the parts it affects. Each industry reading shows the regulations of the location picked with the globe in the top bar (see Rules by location and residency marks); where a general law does not apply to a sector, or no sector rule could be confirmed, a note under the cards says so.
- **Guided tours:** the row of tours above the diagram stays visible. Pick one to follow a use case step by step. **One source, many paths** follows one core database as its changes reach analysts in minutes, a fraud agent in seconds and a rare question in place, and shows what keeps those paths consistent. **Fresh reports** follows the same figures into a dashboard in hours, in minutes and with no copy, and shows why seconds needs another path. The tour bar shows the step dots, **Play** and **Exit tour**, and the tour card has **Back** and **Next**. The arrow keys step through; Escape ends the tour. A tour ends on a summary that repeats its question, answers it in a sentence or two and lists the steps. Tour text is neutral about place: it names no country, regulator or law, and the site check fails if it does. A step whose point depends on local rules carries one extra line. With no location picked the line points to the location picker in the top bar; with one picked it counts the rule cards that name the parts of the step and opens them with their official sources. A step that states a dated or versioned fact ends with a **Source** link, which opens that fact on the Facts and sources page in a new tab, so the tour keeps its place.
- **End-to-end journeys:** each industry reading lists one longer tour first, marked **end to end**. A journey has eight steps in four acts (Capture, Trust, Decide and act, Prove and learn) and crosses most of the map. The tour bar and the step card name the act, and the summary groups the steps by act. The journeys live in `src/journeys.py`.
- **Data Virtualization:** a layer of its own under the control plane. It queries sources, the lakehouse and the warehouses where they are, and enforces the data protection rules from watsonx.data intelligence, as Presto in watsonx.data and Guardium Data Protection do.
- **Business automation:** Workflow and Decisions sit at the bottom of the right-hand column. Agents start workflows for processes that run for days, workflows call agents back for single steps, and people get their tasks and approvals from the workflow.
- **Data warehouses, and Reporting and planning:** Db2 Warehouse and Netezza are a layer of their own beside watsonx.data. They hold summary tables for reporting and can share Iceberg tables with the lakehouse, so a copy is optional. Cognos Analytics and Planning Analytics read from both: a live Cognos query is as fresh as the store it reads, and Planning Analytics loads its cubes on a schedule.
- **Full screen:** the **Full screen** button sits next to the zoom buttons and works while you explore or during a tour. The tours, tour bar, tour card and zoom stay available. **Exit full screen** or Escape returns to the page.
- **Showing:** the one-line summary above the diagram folds the industry reading, depth, lines and deployment choices away. Open it to switch the reading to banking, telecom, airport, government, energy and utilities, or healthcare. The architecture stays the same; labels, roles, tours, samples and regulations change.
- **Depth:** **Executive** hides sample payloads and the payload list in each tour step. **Architect** shows everything.
- **Lines:** **Summary** draws one line per flow between layers, the lines the tours and payload samples use. **Detailed** draws every connection the designer knows between two parts on this page, coloured by freshness (seconds, minutes, hours, serving, metadata, policy, query in place, same copy) with a label on each. The diagram opens up so each line has room: rows and columns keep their order, no line crosses a part or a layer title, and no two lines run on top of each other. Hover or tap a line for what happens along it; hover a part to light its lines. Tours work in both views, and go deeper in this one.
- **Tours with detailed lines:** the tour bar has a **Detailed lines** switch. With it on, a step lights the part-to-part connections it uses, and the step card has four tabs. **Connections** lists each one with what moves and how fresh it is; tap one to zoom in and read its explanation and, at Architect depth, a sample payload. **Parts** lists the parts of the step. **Where it runs** groups them by deployment, with the note on any cloud-only part. **Rules** lists the rules of the chosen country that name those parts, each with its official source. The build works out the connections of every step from the model, so a new step needs no extra data.
- **Print A3 poster:** prints the diagram on one A3 landscape page, in the current reading and deployment view, with the legend and the disclaimer. Use "Save as PDF" in the print dialog to keep a file.
- **Use cases:** a section further down lists every tour for the current reading, each with **Take the tour**.
- **Decisions:** the choices the architecture makes. Each ends with a **Source** link to the facts it rests on.
- **Details stay short:** a part's details show what it is, what it connects to and one line on where it runs. A longer note opens under **More on where it runs**.
- **Footer:** every page ends with links to **Facts and sources**, **What changed** and an offline copy of the pages.

![Detailed lines, with every line of Iceberg tables lit](docs/architecture-detailed.png)

## Architecture whiteboarding

`whiteboarding.html` draws the same architecture backwards, starting from the people and systems that use data:

1. **Work back:** nine decisions from consumers to sources, each with options, when to choose them, the IBM product, the mistake to avoid and a question to ask the room. Decision 8, how the data gets in, is made per flow (one source, one consumer and its freshness), because one source often needs several patterns.
2. **Add trust:** data intelligence, security, AI governance, build with IBM Bob, and where to run.
3. **Walk forward:** one record crosses the board end to end, in each industry reading.
4. **Choose a path:** start small, start big, modernize an existing estate, or sovereign and regulated, each with its first 90 days.

The board uses the same containers as the full architecture, with Red Hat OpenShift AI and the OpenShift infrastructure layer added.

![Presenting the whiteboard in full screen](docs/whiteboarding.png)

- **Step through:** the part tabs and step dots above the board stay visible. The guide card next to the board has **Back** and **Next**, and the arrow keys step through. Pointers on the board call out what each step adds.
- **Decision guides:** numbered pins open a guide that compares the options, says what each one leads to, and where the products involved can run. **How to read the board** explains the colours, shapes and pins.
- **Where to start?** Five questions about what is in place, where things must run, team scope, funding and regulators. The answer opens the matching path with the matching deployment view.
- **Session record:** each decision card has **Record the room's decision**. Several options can apply: tap an option once for **Now**, twice for **Later**, again to clear, and add notes. The board redraws to match and keeps the decided view through every later step and part: parts chosen now are outlined in green, later ones are dashed, and parts not chosen fade. **Decisions on board** switches that view off and on. **Session record** shows every decision point with what was recorded, plus a **flow sheet** with one row per source, consumer, pattern, freshness and owner. It downloads all of it as Markdown, copies it or prints it. Each export includes a link that opens the same view (industry reading, depth and where it runs) and a link to every step. The record stays in the browser that made it. **Open in the designer** turns the recorded decisions into an editable design: the parts chosen now, the parts planned for later (dashed), and the decisions and notes themselves.
- **Showing:** the one-line summary folds the industry, depth and deployment choices away, as on the full architecture.
- **Depth:** **Executive** gives each decision as why it matters, the options by name, the decision, what follows, an industry example and a question for the room, with a button to open the full comparison. **Architect** adds products, sources and every option in detail.
- **Present full screen:** shows only the board and the guide. A presenter bar stays at the bottom with **Back**, the current step, the colour key, zoom, the whole-board view and **Next**. Escape leaves full screen.
- **More on the page:** an integration pattern catalogue; **Common blends**, six combinations of patterns that one source or one consumer often needs (snapshot then changes, capture once and fan out, stream and keep history, copy what is used and query the rest in place, entity plus facts, documents with passages and tables), with the rules that keep them safe; a repository chooser; and a guide for running a live session. The session guide includes a blank board with the same containers, each labelled with the numbered question it answers. Download it as an SVG for any whiteboard tool that imports images, or print it on A3. The sources the board cites are listed on the Facts and sources page; each decision guide still lists its own.

Each step links into the matching tour on the full architecture.

## Design your own

`designer.html` is a canvas for designing your own architecture, one part at a time, with the same parts, connections and deployment facts as the other two pages.

![Designing with guidance for each part](docs/designer.png)

- **Where will this run?** An empty canvas asks first: managed cloud, self-managed, in-country, or not sure yet. For self-managed and in-country designs it suggests laying down the platform first (Red Hat OpenShift, IBM Software Hub, compute, GPU, storage and network), then building the services on top. For managed cloud, or when you are not sure, it suggests working back from the people who use the data, as on the whiteboard. Switching **Where it runs** to self-managed later makes the same suggestion.
- **Add parts:** the panel on the left lists every part of the full architecture, grouped by layer, plus shapes for anything else: box, data store, actor, decision, layer or group, note and text. Click a part to place it, or drag it onto the canvas. A part lands inside its own layer when that layer is already there, and never inside another product's layer. Search filters the list.
- **Arrange and Keep arranged:** **Arrange**, at the top of the canvas, places every part where the full architecture puts it, each in its own layer, with even spacing in one of two settings. **Standard** keeps the design compact: parts in a layer 58 to 84 pixels apart, layers 92 to 132, lines 18 pixels apart. **Spacious** gives everything about half as much room again: parts 92 to 130 pixels apart, layers 146 to 204, lines 26 pixels apart. Picking a setting arranges the design right away; the choice is saved with the design and used by **Keep arranged** and the templates. Parts widen to fit their names. It redraws every line. Your own shapes go next to what they connect to, notes stay beside the part they annotate, and a design made only of your own shapes is laid out left to right along its connections. With **Keep arranged** on, which is the default for a new design and every template, each part you add, including after **Work back from the users**, lands in its place in the full architecture and the layout stays tidy. Moving parts or lines by hand turns it off, so your own layout is kept; new parts then land where the full architecture puts them relative to the parts already there.
- **Layer hints:** drop a part into another product's layer, or drag it out of its own, and the designer says which layer it belongs to, offers to move it back, or to arrange the whole design. The review lists the same cases with an **Arrange the design** button.
- **What it depends on:** adding a part shows what it needs and what is worth adding, as one-click chips: Iceberg tables need the shared metastore and object storage, agents need MCP toolkits, a model and content guardrails, Tableflow needs Kafka topics and Schema Registry. **Add all needed** adds them and connects them the way the reference does. The same list, with the reason for each, stays in the **Guide** tab.
- **Guidance for each part:** select a part and the **Guide** tab shows what it is, why it matters, its official page, what it depends on, where it can run, the parts it usually connects to (**Connect**, **Add and connect**, or **Connect all**), and its layer if that is missing.
- **Decision points:** each part lists the whiteboarding decisions it belongs to, with the question for the room, the options that bring it in and the mistake to avoid. Mark each option **Now** or **Later**; decisions apply to the whole design. A part itself can be **in this design** or **planned for later**, which draws it dashed. Your own shapes get their own decision points: owner, where it runs and how fresh its data must be, or you can link a shape to a catalogue part to get its guidance.
- **Connections:** pull one of the blue dots on a selected part to another part, or use **Connect** and click two parts. Every new connection is checked:
  - **Not possible:** for example, a database or a file wired straight into Tableflow, Flink or the Real-Time Context Engine, which take their data from Kafka topics; a part connected to its own layer; or a note. The designer explains why and offers a route that works.
  - **Not recommended:** for example, dashboards or agents reading a source system directly, agents reaching a database instead of a tool, partners reaching tables instead of data products, BI on raw topics. The designer explains why and offers routes through the reference (Core databases, Replication, Iceberg tables, Presto, Agents). **Connect anyway** asks for a reason, which goes into the decision record and the review.
  - **Worth a second look:** for example, apps doing single-record lookups on the analytical engine, infrastructure drawn as a data flow (offered as "runs on" instead), or a cloud-only part in a self-managed design (offered the self-managed route).
  - Drawn the wrong way round, a reference connection is turned to the direction the data flows. A connection that is not in the reference shows the route the reference takes, with **Use that route instead**.
- **Lines around parts:** each line is drawn around the parts, never through them, keeps clear of layer titles and borders, never runs on top of another line and crosses other lines as little as possible, so you can follow it end to end. Lines that share a stretch run side by side at an even 18 pixel lane, ordered so they do not cross where they split, and Arrange widens any gap that is too narrow for the lines that pass through it. When many lines meet one side of a part, they spread along it, and a crowded side passes some lines to the next side. Labels sit on small tags on a clear stretch of their own line, away from parts, layer titles and other labels. Where no clear path exists, for example when parts are packed tightly by hand, the line is drawn over the part with a halo, so it never looks connected there, and the review names it with an **Arrange** button.
- **Move lines yourself:** select a line and drag the small squares on it to move that part of the line sideways. **Draw it automatically again** in the Guide hands it back to the designer. Lines you placed travel with their parts when you move both ends together, and the draw.io file keeps every line where it is.
- **Arrows that explain themselves:** each reference connection arrives with a short label on the arrow (CDC, applies changes, governed SQL, embeddings) and a sentence on what happens from source to target. For your own connections, the designer suggests a sentence from the freshness class. Change the label, the sentence, the freshness, the arrows and the notes in the **Guide**; **Use the suggested text** brings the suggestion back. **Labels on arrows** under the canvas hides or shows the labels.
- **Design review:** the **Review** tab checks the design as you build and counts what to fix: parts missing what they need, models without an AI inventory, data reaching people without protection rules, cloud-only parts in a self-managed design, self-managed software in a managed cloud design, connections made against guidance and their reasons, parts sitting in another product's layer, two writers into one store, no lineage, no secrets manager, parts not connected and open decision points. Most findings have a button that adds the missing part.
- **Where it runs:** the same choice as on the other pages. In a self-managed or in-country design, cloud-only parts are marked, and **Use the self-managed route** swaps them for their route. In a managed cloud design, a part that is not offered as a service is marked "self-managed".
- **Start from:** a blank page, your whiteboard session, one of the four paths (start small, start big, modernize, sovereign and regulated), the platform first, or the full reference architecture. A path also brings the parts its parts need, and says which it added. Starting again keeps the previous design one **Undo** away.
- **Edit:** move, resize, duplicate, delete, undo and redo; Shift-click or Shift-drag to select several; align and spread them out in the **Style** tab, where you also change names, shapes, colours, sizes and which layer a part sits in. Drag the background to pan; use Ctrl and the wheel, a pinch, or the zoom buttons to zoom.
- **Save and export:** a draw.io file (`.drawio`) to keep editing in diagrams.net, draw.io desktop, Confluence or VS Code, with layers as containers, connection colours, notes and decision data kept; a draw.io picture (`.drawio.svg`) that is an image and an editable drawing at once; a PNG or SVG picture with a legend; a design file (`.json`); a decision record in Markdown with decisions, parts, connections, review findings and sources; or **Print or save as PDF**. **Open file** reads the design file, `.drawio` files (compressed or not) and `.drawio.svg` files back in.
- **Share link:** puts the whole design, compressed, into a link. Nothing is stored on a server. Very large designs make long links; send the design file instead.

The design saves in your browser as you work. It is not uploaded anywhere.

## Facts and sources

`sources.html` is the reference page. It keeps the material that readers need rarely off the three working pages, so those stay short.

- **Facts:** every dated or versioned claim on the pages, grouped by product: its status (generally available, preview, vendor documentation or dated event), the day it was checked, the day to check it again and its sources. Filter by product or status. On a phone each claim is one line that opens for its detail.
- **Source links:** a **Source** link on the full architecture opens the claim it belongs to (`sources.html#fact-...`), or the few claims behind one decision (`sources.html#f=...`), with **Show all claims** to see the rest.
- **All sources:** every page and document cited on the full architecture, the whiteboard and the designer, grouped by product and closed until opened. Regulations have a group of their own.
- **What changed:** corrections and additions by date, newest first. The same list is published as an Atom feed, `feed.xml`.

## Where it runs

The **Where it runs** choice in the Showing panel changes the diagram on the full architecture and the whiteboard (the designer marks cloud-only parts and offers the swap instead):

| Choice | What changes |
| --- | --- |
| Any | Nothing on the diagram. Each part's details still say where it can run. |
| Managed cloud | Cloud-only parts are outlined in blue and marked "cloud only". A part that is not offered as a service is marked "self-managed" in green. Every other product carries a "SaaS" tag. |
| Self-managed | Cloud-only parts are replaced by their self-managed route: an amber, dashed box marked "self-managed route", with its connections drawn in amber and relabelled (for example, "zero copy" becomes "writes Iceberg"). Every other product carries a "self-managed" tag. |
| In-country | As self-managed, with a reminder to check each provider's regions before relying on a cloud service for in-country data. |

When a part is swapped, everything about it follows: the hover and click details, the connection details, the part names in tours, and the decision guides describe the self-managed route, not the cloud service. Tour steps that depend on a cloud-only service are reworded for the route, and a connection that ends somewhere else is redrawn: the Iceberg sink writes into Iceberg tables, where Tableflow's tables are read in place through External catalogs. A key under the diagram explains the marks, and the parts that change flash briefly when you switch.

IBM Confluent runs fully managed as Confluent Cloud or on premises as Confluent Platform, but not every component is available on premises. Two parts are cloud only today, and each has a self-managed route:

| Cloud only | Self-managed route |
| --- | --- |
| Confluent Tableflow, not available for Confluent Platform, and not offered in every cloud region. Its details name the regions near the UAE and Saudi Arabia that offered it on the date checked | The Apache Iceberg Sink Connector on Kafka Connect, writing Iceberg tables into watsonx.data through its Iceberg REST catalog. That is a copy you maintain: you take on the schema evolution, type mapping, CDC handling and table maintenance that Tableflow automates. |
| Confluent Real-Time Context Engine, fully managed in Confluent Cloud | A design option, not a product: Flink on Confluent Platform keeping live state in OpenSearch or Cassandra in watsonx.data, reached by agents through MCP tools in watsonx Orchestrate. |

One part is self-managed only: IBM Data Gate for Confluent, a Kafka Connect source connector for Confluent Platform. IBM's documentation for version 1.1 says Confluent Cloud deployments are not currently supported, so its topics reach a Confluent Cloud service such as Tableflow through Cluster Linking.

Every other product with deployment details on the pages runs both as SaaS and self-managed. Some features differ by edition, and the part's details say so: the managed MCP servers come with the SaaS editions of watsonx.data and watsonx.data intelligence; reading Tableflow tables in place is documented for the watsonx.data software from version 2.3 and for watsonx.data as a Service; the built-in Confluent data source and the Netezza Nexus integration are documented for watsonx.data as a Service. Each deployment fact links to its vendor source and shows the date it was checked.

![Dark theme with the self-managed view](docs/dark-self-managed.png)

## Rules by location and residency marks

The top bar of the full architecture, the whiteboard and the designer holds two small buttons: a globe that picks the location, and a pin that switches the residency marks on. The choice is kept between pages and visits, and travels in a shared link as `?country=sa&res=1`.

- **Rules by location:** Global, the UAE, Saudi Arabia, Qatar, Türkiye, Kuwait, Jordan, Oman or the European Union. With a location picked, the regulation cards of each industry reading on the full architecture show that location's rules: its cyber authority, its central bank, its data protection law and the sector rules that could be confirmed. The whiteboard and the designer list the same rules under the board, closed until opened. Global shows no cards. For the European Union the cards cover the GDPR, the AI Act with its 2026 timeline, NIS2, the Data Act, DORA, the European Health Data Space and the sector rules of each reading. EU regulations apply directly in every member state; directives are written into national law, so a member state's own text adds detail the cards do not carry.
- **Residency marks:** off until switched on. A solid **in-country** mark means a rule requires the data, or the systems that hold it, to stay in the country for the organisations the rule covers; for the European Union that reads as inside the EU. A dashed **conditions** mark means the data may leave only under conditions or with approval. The marks sit on the parts that hold data (the sources, Content Cortex, Confluent, Master Data Management, watsonx.data and the data warehouses) and, where a rule covers processing or a transfer rule applies, on the parts that process it. The key under the diagram names the rules behind the marks. On the full architecture the marks follow the industry reading; on the whiteboard and the designer they show the rules that reach every sector.

Every card links a government, regulator or EU institution source, and the build refuses any other host. Each card has a residency class in `src/countries.py`: `in`, `cond` or none. None means the text sets no location rule, or that none could be confirmed from the official text; the card says which. Where no sector rule could be confirmed for a reading, a note says so and the reading shows the rules that reach every sector. The cards are summaries to guide architecture decisions, not legal advice: check the current texts with your compliance and legal teams.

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
| Full architecture | `lines` | `lines=detailed` | Opens with the detailed lines |
| Architecture whiteboarding | `parts` | `parts=back,path` | Parts to step through: `back`, `trust`, `forward`, `path` |
| Architecture whiteboarding | `steps` | `steps=1,3,5` | Decision points 1 to 14 to step through |

Examples:
- `index.html?ind=banking&uc=bankkyc,bankcredit&depth=exec`
- `whiteboarding.html?ind=government&parts=back,trust,path&steps=5,8,11,14&depth=exec&run=country`

## Sources and keeping them current

Every claim leads to its source. A part's details and each decision guide link their sources directly; decisions and tour steps link to their claim on the Facts and sources page, which lists every source. Product details link to IBM, Red Hat, Confluent and HashiCorp pages. Regulation cards link only to official government and regulator pages for the UAE and Saudi Arabia.

Claims that carry a date, a version or a release status live in one place, `src/facts.py`: the claim, its status, its source, the day it was checked and the day to check it again (90 days later by default, 30 for cloud regions). The pages read their dates and statuses from there, so a date is typed once. The **Facts and sources** page prints the registry.

The regulation cards are summaries to guide architecture decisions, not legal advice. Screens and payloads on connections are illustrative, drawn for this page, and not captured from a product.

A GitHub Action, **Check source links**, runs on the first of each month and can be started by hand from the Actions tab. It opens every source link in all four pages, and lists the claims in `src/facts.py` whose review day has passed. When a link is broken or a claim is due, it opens an issue called "Source links to review", or adds to it if one is open. Sites that refuse automated requests are listed separately to check in a browser. To run the same check locally:

```
python3 scripts/check_links.py
```

When you re-check the claims, set `CHECK` in `src/facts.py` to that day; it dates the deployment facts as well. A claim checked on another day takes its own `checked` date. When anything on the pages changes, add an entry to `src/changes.py`: its newest date becomes the "Last updated" date in every footer, in the sitemap, in the feed and in the pages' structured data. Then change the date at the top of this README to match.

## Sharing

Every page carries share-card tags, so a link pasted into LinkedIn, Slack or Teams shows a title, a summary and a picture of the diagram (`og-architecture.png`, `og-whiteboarding.png` and `og-designer.png`). For the repository's own preview, upload `docs/social-preview.png` under **Settings → General → Social preview**.

## Search

Each page carries the tags search engines use to understand and show it:

- A unique title under 60 characters and a description under 160 characters.
- A canonical URL, so search engines treat the GitHub Pages address as the original.
- Robots rules that allow indexing and large image previews.
- Structured data in JSON-LD: the site, each page with the topics it covers and the date it changed (a technical article for the architecture and the whiteboard, a web application for the designer), and a breadcrumb on the whiteboarding and designer pages.
- One h1 per page that names the topic.
- A favicon and an Apple touch icon.

`sitemap.xml` lists all four pages with their last-modified date, and `feed.xml` is an Atom feed of the change log that every page links to. The build writes both. Search engines only read `robots.txt` at the root of a host, which for this project site belongs to the `sametkilictas.github.io` repository, so this repository has none and everything stays crawlable.

To get the pages indexed sooner, add `https://sametkilictas.github.io/ibm-data-ai-architecture/` as a URL-prefix property in Google Search Console and in Bing Webmaster Tools, then submit `sitemap.xml` in each.

## Use it offline

The pages load nothing from another site: fonts, styles, scripts and data all come with them. For a workshop without internet access, download the **Offline copy (zip)** linked in every footer, unzip it and open `index.html`. The zip is the published branch as GitHub packages it, so it always matches the live site. Source links still need a connection.

## Publish

The live site is served from the `gh-pages` branch, which holds only what a browser needs: the four pages, `fonts/`, `feed.xml`, `sitemap.xml`, the icons and the three share pictures.

Publishing is automatic. When a merge changes any of those files on `main`, the **Publish the pages** workflow (`.github/workflows/publish.yml`) runs `scripts/check_site.py`, copies the files to `gh-pages` with `scripts/publish.sh`, and asks GitHub Pages to build. If the check fails, nothing is published and the run shows why. To publish again by hand, open the workflow under **Actions** and choose **Run workflow**.

## Rebuild

Each page is a single HTML file with its styles, scripts and data inside, generated with Python 3 and no extra packages. The IBM Plex fonts are served from the `fonts/` folder next to the pages, so a page calls no other site; without that folder the pages use the system's sans-serif font. Run all three from the repository root:

```
python3 src/build.py
python3 src/whiteboarding/wb2_build.py index.html whiteboarding.html
python3 src/designer/build.py index.html whiteboarding.html designer.html
```

The first command writes `index.html`, `sources.html`, `sitemap.xml` and `feed.xml`. Its detailed lines are routed with the designer's line drawing and kept in `src/designer/detail_lines.json`, together with a fingerprint of the parts, the connections and the routing code. When any of those change, the build routes the lines again, which needs Node.js; otherwise Python alone is enough. In the second, the first argument is the link to the full architecture and the second is the output file. In the third, the arguments are the links to the full architecture and the whiteboard, then the output file.

The build stops with a message when the content contradicts itself: a tour or regulation card names a part that does not exist, a product has no row in **Who does what**, the designer would refuse a connection that one of its own parts needs, or the blank board leaves a question out of the box where its pin sits. After building, check that the pages, this README, the sitemap and the feed agree:

```
python3 scripts/check_site.py
```

It compares the counts the pages state with the content, the dates in every place they appear, each source link with the pages and with the link check, every Source link with the facts, and the anchors inside each page. It fails when a page loads anything from another site, or when a working page passes its budget: the words a reader sees without opening anything, and the number of sections. The budgets sit at the top of the script, about a tenth above the pages as they stood on 8 December 2026. When a page passes its budget, move reference material to the Facts and sources page, or raise the budget on purpose. It also prints reminders that do not fail the check: claims due for review, source links that no page uses, and a commit to the pages that is newer than the change log.

To try the pages the way a reader does, walk them in a headless browser. This needs Node.js and Playwright, which the build does not:

```
npm install --no-save playwright
node scripts/walk_pages.js
```

It follows every tour of every industry reading to its summary, in the default and the self-managed view, steps through the banking tours with detailed lines on, opens every decision guide on the whiteboard, loads the full reference into the designer and reads its review, and follows every Source link to its claims. It stops with a list when a page reports a script error, a tour does not reach its summary or the reference has something to fix. `CHROME_PATH` points it at a browser that is already installed.

| File | Holds |
| --- | --- |
| `src/model.py` | Parts, connections, descriptions, cross-industry tours and product sources |
| `src/deploy.py` | Where each product can run (both ways, cloud only or self-managed only), the self-managed routes for cloud-only parts and their sources |
| `src/facts.py` | Dated and versioned claims: status, source, the day each was checked and the day to check it again |
| `src/changes.py` | The change log. Its newest date is the "Last updated" date everywhere |
| `src/industries.py` | Industry labels, roles and tours |
| `src/journeys.py` | The end-to-end journey of each industry: eight steps in four acts |
| `src/answers.py` | The short answer each tour ends on |
| `src/rulesteps.py` | The tour steps whose point depends on local rules, which get the pointer to the location picker |
| `src/regs.py` | Regulation cards and their official sources |
| `src/countries.py` | The countries, their rule cards, each card's residency class, and the parts the residency marks sit on |
| `src/samples.py` | Sample payloads per connection and industry |
| `src/screens.py` | Illustrative screens per connection |
| `src/tour3.js` | Full architecture behaviour: hover, pan and zoom, tours, full screen, pickers, depth, summary or detailed lines, session setup and the A3 poster |
| `src/theme.py` | Shared top bar and disclaimer, light and dark themes, the selector highlight, the Where it runs choice, share-card tags, footer, sitemap and feed |
| `src/build.py` | Assembles `index.html`, and writes `sources.html`, `sitemap.xml` and `feed.xml` |
| `src/sources_page.py` | Assembles `sources.html`: the facts, every source grouped by product, and the change log |
| `src/whiteboarding/wb_content.py` | Whiteboarding step text, industry walks, paths, patterns, repositories and sources |
| `src/whiteboarding/wb2_model.py` | The whiteboard board: the architecture's containers plus OpenShift AI and the OpenShift infrastructure layer |
| `src/whiteboarding/wb2_content.py` | What each step draws, its decision pin, pointers and decision guide |
| `src/whiteboarding/wb2.css`, `wb2.js` | Whiteboard look and behaviour: drawing, camera, decision guides, present mode and presenter bar, pickers, depth, session setup, session record and the starting check |
| `src/whiteboarding/wb2_build.py` | Assembles `whiteboarding.html`, including the blank board |
| `src/designer/build.py` | Assembles `designer.html` from the whiteboard model, the step decisions and the deployment facts: the parts catalogue and decision points per part |
| `src/designer/dz_rules.py` | What connects to what (direction, freshness, arrow label and what happens) and what each part needs or is worth adding, with the reason |
| `src/designer/dz_route.js` (line drawing) | Lines are drawn in two stages, following the orthogonal connector routing approach of Wybrow, Marriott and Stuckey, as used in the libavoid library. First each line takes the cheapest path by length, bends, parts and layer titles crossed, crossings with other lines and closeness to them, found among candidate paths with up to five segments, with a grid search as a last resort. Then a nudging stage gives every segment a channel (the free space between parts it can slide in), groups segments that overlap, orders each group by where its lines turn at either end, and spreads the group at even lanes inside its channels. Ends slide along the side of their part. Where lanes had to narrow, Arrange inserts the missing width and draws again. Segments also keep a margin from layer borders and titles, and a line always leaves its source outward and enters its target inward. A spatial index keeps a full redraw of the reference architecture to about a fifth of a second. The designer and the detailed lines on the full architecture share this code. |
| `src/designer/dz_detail.js` | Lays out and routes the detailed lines for the full architecture when the page is built: widens the gaps inside and between layers, opens room where lines are squeezed, routes every line and keeps labels clear of parts. Output: `detail_lines.json` |
| `src/designer/dz_core.js`, `designer.css` | Designer canvas and look: drawing, pan and zoom, selection, the Guide, Style and Review tabs, connection checks and suggested routes, dependency tips, the start question, the design review rules and the templates |
| `src/designer/dz_io.js` | Designer files: draw.io and `.drawio.svg` export and import, PNG and SVG pictures, the decision record, print, share links and saving in the browser |
| `scripts/check_links.py`, `.github/workflows/check-links.yml` | The monthly check of source links and of claims due for review |
| `scripts/publish.sh` | Copies the pages to `gh-pages` for the publish workflow. `PUBLISH_DRY_RUN=1` stops before the push |
| `scripts/check_site.py` | Checks after a build that counts, dates, links, fonts and anchors agree across the pages, this README, the sitemap and the feed, and that each working page stays within its budget |
| `scripts/walk_pages.js` | Walks every tour, decision guide, Source link and the designer's full reference in a headless browser |
| `docs/` | README screenshots and the repository social preview image |
| `fonts/` | IBM Plex Sans and IBM Plex Mono, the Latin files from IBM's own repository, with their licence (SIL Open Font License 1.1) |
| `favicon.svg`, `apple-touch-icon.png`, `sitemap.xml`, `feed.xml` | Icons, the sitemap for search engines and the change feed |

Not an official IBM publication.
