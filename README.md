# How watsonx.data intelligence, watsonx.data integration and watsonx.data work together

An interactive architecture page. It shows how data moves through watsonx.data integration, IBM Confluent and IBM Master Data Management into the watsonx.data lakehouse, how watsonx.data intelligence governs it, and how watsonx.governance, watsonx Orchestrate, Red Hat OpenShift AI, IBM Content Cortex, HashiCorp Vault, IBM Bob and IBM Concert Secure Coder fit around it.

Live pages:
- Architecture: https://sametkilictas.github.io/ibm-data-ai-architecture/
- Whiteboarding: https://sametkilictas.github.io/ibm-data-ai-architecture/whiteboarding.html

A switcher at the top of both pages moves between **Full architecture** and **Architecture whiteboarding**. It stays visible while you scroll.

## What you can do on the page

- Hover or tap any part for what it does and what it connects to.
- Hover or tap a connection for an illustrative screen and a sample payload of what flows through it.
- Pick a use case and follow its guided tour step by step.
- Switch the industry reading: banking, telecom, airport, government, energy and utilities, or healthcare. The architecture stays the same; labels, roles, tours, samples and regulations change.
- Open a regulation card to highlight the parts of the architecture it affects.
- Open or close the industry, use case and depth pickers from the one-line **Showing** summary above the diagram.
- Choose **Executive** depth to hide sample payloads, or **Architect** to see everything.

## Architecture whiteboarding

`whiteboarding.html` draws the same architecture backwards, starting from the people and systems that use data:

1. **Work back:** eight decisions from consumers to sources, each with options, when to choose them, the IBM product, the mistake to avoid and a question to ask the room.
2. **Add trust:** data intelligence, security, AI governance, build with IBM Bob, and where to run.
3. **Walk forward:** one record crosses the board end to end, in each industry reading.
4. **Choose a path:** start small, start big, modernize an existing estate, or sovereign and regulated, each with its first 90 days.

The board uses the same containers as the architecture, with Red Hat OpenShift AI and the OpenShift infrastructure layer added. Numbered pins open a decision guide that compares the options and what each one leads to, and **Present full screen** steps through it with the arrow keys.

In full screen, a presenter bar stays at the bottom with Back, Next, the colour key, zoom and the whole-board view. The industry, part and depth pickers fold into the same **Showing** summary as on the architecture page. **Executive** depth gives each decision as why it matters, the options by name, the decision and what follows. **Architect** depth adds products, sources and the full comparison.

It also holds an integration pattern catalogue, a repository chooser and a guide for running it as a live session. The session guide includes a blank board with the same containers, each labelled with the numbered question it answers. You can download it as an SVG for any whiteboard tool that imports images, or print it on A3. Each step links into the matching tour on the architecture page.

## Tailor a session to its audience

**Set up this session** on either page picks what an audience sees first and gives you a link to share. Start from a preset (executive briefing, architecture deep dive, industry workshop, or sovereign and regulated) or tick the items yourself. The link only sets the starting view: anyone who opens it can still choose **Show everything** or open any other item.

The same choices work as URL parameters:

| Page | Parameter | Example | Effect |
| --- | --- | --- | --- |
| Both | `ind` | `ind=banking,health` | Industry readings offered first |
| Both | `depth` | `depth=exec` | Executive depth; links between the pages keep it |
| Architecture | `uc` | `uc=bankkyc,hlmpi` | Use case tours offered first. An industry with none of its tours listed keeps all of them |
| Whiteboarding | `parts` | `parts=back,path` | Parts to step through: `back`, `trust`, `forward`, `path` |
| Whiteboarding | `steps` | `steps=1,3,5` | Decision points 1 to 13 to step through |

Example: `whiteboarding.html?ind=government&parts=back,trust,path&steps=4,7,10,13&depth=exec`

## Sources

Product claims link to IBM, Red Hat and Confluent pages. Regulation cards link only to official government and regulator pages for the UAE and Saudi Arabia. Both lists are at the bottom of the page.

The regulation cards are summaries to guide architecture decisions, not legal advice. Screens and payloads on connections are illustrative, drawn for this page, and not captured from a product.

## Rebuild

Each page is one self-contained HTML file, generated with Python 3 and no extra packages. Run both from the repository root:

```
python3 src/build.py
python3 src/whiteboarding/wb2_build.py index.html whiteboarding.html
```

The first argument of the second command is the link to the architecture page; the second is the output file.

| File | Holds |
| --- | --- |
| `src/model.py` | Parts, connections, descriptions, cross-industry tours and product sources |
| `src/industries.py` | Industry labels, roles and tours |
| `src/regs.py` | Regulation cards and their official sources |
| `src/samples.py` | Sample payloads per connection and industry |
| `src/screens.py` | Illustrative screens per connection |
| `src/tour3.js` | Page behaviour: hover, pan and zoom, tours, industry switch, pickers, depth and session setup |
| `src/build.py` | Assembles `index.html` |
| `src/whiteboarding/wb_content.py` | Whiteboarding step text, industry walks, paths, patterns, repositories and sources |
| `src/whiteboarding/wb2_model.py` | The whiteboard board: the architecture's containers plus OpenShift AI and the OpenShift infrastructure layer |
| `src/whiteboarding/wb2_content.py` | What each step draws, its decision pin, pointers and decision guide |
| `src/whiteboarding/wb2.css`, `wb2.js` | Whiteboard look and behaviour: drawing, camera, decision guides, present mode and presenter bar, pickers, depth and session setup |
| `src/whiteboarding/wb2_build.py` | Assembles `whiteboarding.html`, including the blank board |

Personal project by Samet Kilictas. Not an official IBM publication.
