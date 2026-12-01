# How watsonx.data intelligence, watsonx.data integration and watsonx.data work together

An interactive architecture page. It shows how data moves through watsonx.data integration, IBM Confluent and IBM Master Data Management into the watsonx.data lakehouse, how watsonx.data intelligence governs it, and how watsonx.governance, watsonx Orchestrate, Red Hat OpenShift AI, IBM Content Cortex, HashiCorp Vault, IBM Bob and IBM Concert Secure Coder fit around it.

Live pages:
- Architecture: https://sametkilictas.github.io/ibm-data-ai-architecture/
- Whiteboarding: https://sametkilictas.github.io/ibm-data-ai-architecture/whiteboarding.html

## What you can do on the page

- Hover or tap any part for what it does and what it connects to.
- Hover or tap a connection for an illustrative screen and a sample payload of what flows through it.
- Pick a use case and follow its guided tour step by step.
- Switch the industry reading: banking, telecom, airport, government, energy and utilities, or healthcare. The architecture stays the same; labels, roles, tours, samples and regulations change.
- Open a regulation card to highlight the parts of the architecture it affects.

## Architecture whiteboarding

`whiteboarding.html` draws the same architecture backwards, starting from the people and systems that use data:

1. **Work back:** eight decisions from consumers to sources, each with options, when to choose them, the IBM product, the mistake to avoid and a question to ask the room.
2. **Add trust:** data intelligence, security, AI governance, build with IBM Bob, and where to run.
3. **Walk forward:** one record crosses the board end to end, in each industry reading.
4. **Choose a path:** start small, start big, modernize an existing estate, or sovereign and regulated, each with its first 90 days.

The board uses the same containers as the architecture, with Red Hat OpenShift AI and the OpenShift infrastructure layer added. Numbered pins open a decision guide that compares the options and what each one leads to, and **Present full screen** steps through it with the arrow keys.

It also holds an integration pattern catalogue, a repository chooser and a guide for running it as a live session. Each step links into the matching tour on the architecture page.

## Sources

Product claims link to IBM, Red Hat and Confluent pages. Regulation cards link only to official government and regulator pages for the UAE and Saudi Arabia. Both lists are at the bottom of the page.

The regulation cards are summaries to guide architecture decisions, not legal advice. Screens and payloads on connections are illustrative, drawn for this page, and not captured from a product.

## Rebuild

The page is one self-contained `index.html`, generated with Python 3 and no extra packages:

```
python3 src/build.py
```

| File | Holds |
| --- | --- |
| `src/model.py` | Parts, connections, descriptions, cross-industry tours and product sources |
| `src/industries.py` | Industry labels, roles and tours |
| `src/regs.py` | Regulation cards and their official sources |
| `src/samples.py` | Sample payloads per connection and industry |
| `src/screens.py` | Illustrative screens per connection |
| `src/tour3.js` | Page behaviour: hover, pan and zoom, tours, industry switch |
| `src/build.py` | Assembles `index.html` |
| `src/whiteboarding/wb_content.py` | Whiteboarding step text, industry walks, paths, patterns, repositories and sources |
| `src/whiteboarding/wb2_model.py` | The whiteboard board: the architecture's containers plus OpenShift AI and the OpenShift infrastructure layer |
| `src/whiteboarding/wb2_content.py` | What each step draws, its decision pin, pointers and decision guide |
| `src/whiteboarding/wb2.css`, `wb2.js` | Whiteboard look and behaviour: drawing, camera, decision guides, present mode |
| `src/whiteboarding/wb2_build.py` | Assembles `whiteboarding.html`: `python3 src/whiteboarding/wb2_build.py index.html "" whiteboarding.html` |

Personal project by Samet Kilictas. Not an official IBM publication.
