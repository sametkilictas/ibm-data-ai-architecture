"""What changed on the pages, one entry per version, newest first.

The newest entry gives every page its version and its "Last updated" date: the top bar, the footers, the README,
sitemap.xml and the structured data. So add an entry at the top whenever a claim, a part or a page changes, with the
next number. The second number goes up with each release. The first changes only when older links or saved sessions
would stop working. The build also writes these entries to the facts page and to feed.xml, and the publish workflow
tags the commit with the version.
"""

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def human(iso):
    y, m, d = (int(x) for x in iso.split("-"))
    return f"{d} {MONTHS[m - 1]} {y}"


def release(v, date, title, new=(), changed=(), fixed=()):
    """One version: its number, the day it went live, a few words that name it, and what a reader will notice."""
    return dict(v=v, date=date, title=title, new=list(new), changed=list(changed), fixed=list(fixed))


GROUPS = [("new", "New"), ("changed", "Changed"), ("fixed", "Fixed")]

RELEASES = [
    release("1.9", "2026-12-13", "Versions",
        new=[
            "Every page shows its version, under the title in the top bar and in the footer. The second number goes up with each release. The first changes only when older links or saved sessions would stop working.",
            "What changed is now a list of versions on the facts page. Each one has its date and what is new, changed and fixed, and its own link. The nine earlier updates are numbered 1.0 to 1.8.",
            "When the site has moved on since your last visit, the version carries a dot, and the list marks the versions that are new for you.",
            "A session file, the session's Markdown and print, a designer file and the designer's decision record say which version made them.",
            "On GitHub each release is tagged with its version.",
        ],
        changed=[
            "The change feed lists versions instead of days.",
        ]),
    release("1.8", "2026-12-13", "Reset and a flow sheet that starts from the decisions",
        new=[
            "The whiteboard has a Reset, next to the count of decisions. It clears the decisions, or puts the whole whiteboard back to how it opens. One undo is kept until the next decision is recorded, and the location stays because it applies to every page.",
        ],
        changed=[
            "The flow sheet starts from the decisions. One button adds a row for each consumer chosen in decision 1, the suggestions use the words of decisions 1, 8 and 9, and a line under the sheet names the consumers that still have no flow.",
            "Decisions 1 and 9 link to the flow sheet as decision 8 does, with the number of flows.",
        ],
        fixed=[
            "On phones the flow sheet showed its fields without labels and scrolled sideways. In Your session the first row of buttons was indented and stayed on top while scrolling.",
        ]),
    release("1.7", "2026-12-12", "Journeys, locations, whiteboard sessions and shared use cases",
        new=[
            "The whiteboard now has the same use cases as the full architecture, in the same place: a row above the board, nine for any industry and four for each industry reading. Pick one and Part 3 walks it across the board with the same steps.",
            "Each decision card says which of its parts the picked use case needs. The session, its link, the Markdown export and the designer carry the use case.",
            "A session can be saved as a file, sent as a link and opened in another browser. Links from a session now keep the industry reading.",
            "Continue in the designer carries the decisions, notes, flow sheet, reading, location and where it runs. A decision changed in the designer goes back to the session, and each one links to its whiteboard step.",
            "With a location picked, each decision on the whiteboard lists the rules that name its parts, in the card and in the decision guide. In the designer a part shows its rules, and the review warns when a rule keeps data in the country and the design runs somewhere else. Both exports name the location and the rules.",
            "Walk forward checks each step against the session, and Choose a path suggests one.",
            "End-to-end journeys: every industry now lists one longer tour first, marked end to end. Each has eight steps in four acts (Capture, Trust, Decide and act, Prove and learn) and crosses most of the map, including business automation, reporting and planning.",
            "The journeys are Application to audit (banking), Fault to follow-up (telecom), A fog morning (airport), Ask once (government), Before it fails (energy and utilities) and Emergency admission (healthcare).",
            "During a journey the tour bar and the step card name the act, and the summary groups the steps by act.",
            "Tours go deeper with detailed lines on. A step lights the part-to-part connections it uses, and its card lists them with what moves and how fresh it is. Tap a connection to zoom in and read its explanation and a sample payload.",
            "In the same view the step card has tabs for its parts, for where those parts run, and for the rules of the chosen country that name them, each with its official source.",
            "The tour bar has a Detailed lines switch, so the view can change in the middle of a tour.",
            "The picker in the top bar now chooses a location, and the European Union joins it with 26 rule cards: the GDPR, the AI Act with its 2026 timeline, NIS2, the Data Act, DORA, the European Health Data Space and sector rules for banking, telecom, airports, government, energy and health. Each card links EUR-Lex, the Commission, the ECB or EASA.",
        ],
        changed=[
            "On a walk the board lights the connections the step uses, and the blue dot runs along them. The last step gives the short answer to the question the use case opened with.",
            "Set up this session on the whiteboard can limit the use cases, with the same uc link parameter as the full architecture. A walk link now names its use case, and older walk links still open.",
            "The seven walks written only for the whiteboard, one per industry, are gone. The tours cover the same ground.",
            "Whiteboarding keeps you on the journey. One line of dots shows all 14 decisions, the options themselves record the choice, and Back and Next stay at the bottom of the screen on phones. After Next, the board and the new step come back into view.",
            "The whiteboard now says what it saved. The card and the top bar count the decisions, each card lists what is decided so far, and the last step opens Your session with every decision and note in one place.",
            "Parts that were not chosen are drawn as outlines instead of fading out.",
            "Every industry tour now has six steps instead of four. The added steps use parts the tours left out before: master entities, workflow approvals with rules in Decisions, live streams, Cognos Analytics, Planning Analytics, Data Virtualization, Guardium Data Protection, IBM Integration and StreamSets streaming flows.",
            "Cross-industry tours: Audit a number, Customer 360, Real-time fraud and Document AI gained a step each, and Ship a pipeline went from four steps to six, with an agreed spec and a watch on the first runs.",
            "Every tour now ends on a short answer. The summary card repeats the question the tour opened with and answers it in a sentence or two, above the list of steps.",
            "Tours no longer name a country, a regulator or a law. A step whose point depends on local rules points to the location picker in the top bar, and with a location picked it lists that location's rules for the parts in the step, each with its official source.",
            "The government sample rule masks a national ID instead of naming one country's ID card.",
        ],
        fixed=[
            "On the full architecture, the line that says who asks a tour's question no longer puts CISO, CRM, AI and OT in lower case.",
        ]),
    release("1.6", "2026-12-11", "Country rules, warehouses, reporting and business automation",
        new=[
            "Country rules: pick the UAE, Saudi Arabia, Qatar, Türkiye, Kuwait, Jordan or Oman on any of the three pages to see its cyber, central bank, data protection and sector rules, each from an official source. Global shows none.",
            "Residency marks: a switch, off by default, marks the parts that hold or process data with what the selected country's rules say about keeping it in the country.",
            "Data warehouses (Db2 Warehouse, Netezza) are a layer of their own beside watsonx.data, and Reporting and planning (Cognos Analytics, Planning Analytics) is a new layer that reads from both.",
            "A new tour, Fresh reports, follows the same figures into a dashboard in hours, in minutes and with no copy.",
            "Business automation (Workflow, Decisions) is a layer on the full architecture, the whiteboard and the designer.",
            "The whiteboard has a decision of its own for reporting, and every industry walk now uses reporting, virtual tables or a workflow where its story needs one.",
            "Two more lines in the Summary view: Guardium enforcing the data protection rules at the source, and Data Virtualization reaching the sources.",
            "IBM Data Virtualization is a new layer: it queries sources, the lakehouse and the warehouses where they are, and enforces the data protection rules.",
        ],
        changed=[
            "Saudi Arabia: the NCA and SAMA cards now say what each requires about hosting inside the Kingdom.",
            "Db2 Warehouse, Netezza, Cognos Analytics and Planning Analytics now say where each can run.",
            "The whiteboard's serving decision offers dashboards and plans, and its residency marks follow the industry reading.",
            "Business automation says where it runs, and Cognos Analytics connects to Data Virtualization.",
            "Business automation and agents now call each other: agents start workflows, and a workflow step can invoke an agent. The Governed agents tour and two industry walks show it.",
            "The selection box is lighter: a quiet summary button, compact segmented controls, and the tours as a row of tabs.",
            "Data protection rules: the pages now say that Presto in watsonx.data, Data Virtualization and Guardium Data Protection enforce them.",
            "IBM Bob: Who does what now says the whole delivery team works with it in spec-driven development, not only developers.",
            "The country and residency controls moved into the top bar as two small buttons.",
        ],
        fixed=[
            "On some window sizes a tour made the diagram zoom back and forth without settling.",
            "The whiteboard's blank board shows the full board again, with the current question numbers.",
        ]),
    release("1.5", "2026-12-08", "Facts on a page of their own, and an offline copy",
        new=[
            "The pages serve their own IBM Plex fonts and call no other site. Every footer links an offline copy of the pages.",
        ],
        changed=[
            "Facts and sources, and What changed, moved to a page of their own. The full architecture and the whiteboard are shorter for it.",
            "Decisions and tour steps link to their claim with one Source link, in place of a line of source titles.",
            "The details of a part stay short: a long note on where it runs opens on request.",
            "Self-managed view: five more tour steps describe the self-managed route in their own words.",
        ]),
    release("1.4", "2026-12-07", "Deployment facts checked, each with its source",
        new=[
            "Regulations: added the CBUAE rule on where banks keep their master system of record, and Dubai's Law No. 15 of 2024 on the Dubai Electronic Security Centre. The Personal Data Protection Law card now appears only on the readings it applies to.",
            "Whiteboard: added a Sources section. Red Hat links point to OpenShift 4.21 and OpenShift AI 3.4.",
            "Every decision and dated tour step now links its source, and the full architecture lists its facts with the date each was checked.",
        ],
        changed=[
            "Agentic control plane in watsonx Orchestrate: on premises with IBM Software Hub 5.4, as well as on IBM Cloud and AWS.",
            "IBM Data Gate for Confluent: now shows where it runs. It publishes to Confluent Platform; Cluster Linking mirrors its topics to Confluent Cloud.",
            "IBM Confluent: its details say that it runs on premises as Confluent Platform, and which components are Confluent Cloud only.",
            "Tableflow near the UAE: the region note now names where Confluent Cloud offers Tableflow and Flink, and where it does not.",
            "Zero-copy access to Tableflow tables: documented for the watsonx.data software from version 2.3 as well as for watsonx.data as a Service.",
            "IBM Bob: the whiteboard uses the mode names of Bob 2, Plan and Agent.",
            "IBM Concert Secure Coder: shown as generally available, with the IBM Concert release notes as the source.",
            "IBM Content Cortex: its details cite IBM Content Cortex SaaS, generally available since 15 September 2026.",
            "IBM Master Data Management: the pages say which capabilities need watsonx.data intelligence and which work without it.",
            "Decisions: the first decision now rests on the watsonx.data Presto connection that the integration with watsonx.data intelligence requires.",
            "Designer: Kafka topics connect to the Real-Time Context Engine, and Schema Registry connects to Tableflow. A managed cloud design marks parts that are not offered as a service.",
        ],
        fixed=[
            "Self-managed view: the Iceberg sink route now ends at Iceberg tables, and the tour steps describe the route they show.",
            "Sample payloads: the model call in each industry reading matches the kind of model that reading names.",
        ]),
    release("1.3", "2026-12-05", "Detailed lines",
        new=[
            "Full architecture: added the detailed lines view, with every connection between two parts.",
        ]),
    release("1.2", "2026-12-04", "Design your own",
        new=[
            "Added the Design your own page.",
        ]),
    release("1.1", "2026-12-01", "Architecture whiteboarding",
        new=[
            "Added the Architecture whiteboarding page, with the blank board and the session record.",
            "Added the Where it runs view, the dark theme and the monthly source link check.",
        ]),
    release("1.0", "2026-11-30", "The full architecture",
        new=[
            "Published the interactive full architecture.",
        ]),
]

VERSION = RELEASES[0]["v"]
UPDATED_ISO = RELEASES[0]["date"]


def items(r):
    """Every line of a version, in the order the page shows them."""
    return [x for g, _ in GROUPS for x in r[g]]


def vnum(v):
    """1.10 comes after 1.9: compare versions as numbers, not as text."""
    a, b = v.split(".")
    return int(a) * 1000 + int(b)
