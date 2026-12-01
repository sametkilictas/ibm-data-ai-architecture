# How watsonx.data intelligence, watsonx.data integration and watsonx.data work together

Two interactive pages about one data and AI architecture. They show how data moves through watsonx.data integration, IBM Confluent and IBM Master Data Management into the watsonx.data lakehouse, how watsonx.data intelligence governs it, and how watsonx.governance, watsonx Orchestrate, Red Hat OpenShift AI, IBM Content Cortex, HashiCorp Vault, IBM Bob and IBM Concert Secure Coder fit around it.

Live pages:
- Full architecture: https://sametkilictas.github.io/ibm-data-ai-architecture/
- Architecture whiteboarding: https://sametkilictas.github.io/ibm-data-ai-architecture/whiteboarding.html

The top bar on both pages carries the title **IBM Data and AI Platform Architecture** and three controls:
- A switcher between **Full architecture** and **Architecture whiteboarding**, with the current page highlighted.
- **GitHub**, a link to this repository.
- **Dark** or **Light**, which switches the colour theme. Your browser remembers the choice, and both pages use it.

On a computer the top bar stays in view while you scroll. The first time the selectors come into view, a short highlight points out where to switch the industry and depth and, on the full architecture, where to pick a use case. It stops showing once you open the selector.

## Full architecture

`index.html` shows the whole architecture at once.

- **Explore:** hover or tap any part for what it does and what it connects to. Hover or tap a connection for an illustrative screen and a sample payload of what flows through it. Open a regulation card to highlight the parts it affects.
- **Guided tours:** the row of tours above the diagram stays visible. Pick one to follow a use case step by step. The tour bar shows the step dots, **Play** and **Exit tour**, and the tour card has **Back** and **Next**. The arrow keys step through; Escape ends the tour.
- **Full screen:** the **Full screen** button sits next to the zoom buttons and works while you explore or during a tour. The tours, tour bar, tour card and zoom stay available. **Exit full screen** or Escape returns to the page.
- **Showing:** the one-line summary above the diagram folds the industry reading and depth choices away. Open it to switch the reading to banking, telecom, airport, government, energy and utilities, or healthcare. The architecture stays the same; labels, roles, tours, samples and regulations change.
- **Depth:** **Executive** hides sample payloads and the payload list in each tour step. **Architect** shows everything.
- **Use cases:** a section further down lists every tour for the current reading, each with **Take the tour**.

## Architecture whiteboarding

`whiteboarding.html` draws the same architecture backwards, starting from the people and systems that use data:

1. **Work back:** eight decisions from consumers to sources, each with options, when to choose them, the IBM product, the mistake to avoid and a question to ask the room.
2. **Add trust:** data intelligence, security, AI governance, build with IBM Bob, and where to run.
3. **Walk forward:** one record crosses the board end to end, in each industry reading.
4. **Choose a path:** start small, start big, modernize an existing estate, or sovereign and regulated, each with its first 90 days.

The board uses the same containers as the full architecture, with Red Hat OpenShift AI and the OpenShift infrastructure layer added.

- **Step through:** the part tabs and step dots above the board stay visible. The guide card next to the board has **Back** and **Next**, and the arrow keys step through. Pointers on the board call out what each step adds.
- **Decision guides:** numbered pins open a guide that compares the options and what each one leads to. **How to read the board** explains the colours, shapes and pins.
- **Showing:** the one-line summary folds the industry and depth choices away, as on the full architecture.
- **Depth:** **Executive** gives each decision as why it matters, the options by name, the decision, what follows, an industry example and a question for the room, with a button to open the full comparison. **Architect** adds products, sources and every option in detail.
- **Present full screen:** shows only the board and the guide. A presenter bar stays at the bottom with **Back**, the current step, the colour key, zoom, the whole-board view and **Next**. Escape leaves full screen.
- **More on the page:** an integration pattern catalogue, a repository chooser and a guide for running a live session. The session guide includes a blank board with the same containers, each labelled with the numbered question it answers. Download it as an SVG for any whiteboard tool that imports images, or print it on A3.

Each step links into the matching tour on the full architecture.

## Tailor a session to its audience

**Set up this session** on either page picks what an audience sees first and gives you a link to share. The link only sets the starting view: anyone who opens it can choose **Show everything** or open any other item.

| Page | You choose | Presets |
| --- | --- | --- |
| Full architecture | Industry readings, use case tours, depth | Executive briefing (three cross-industry tours, without payloads), architecture deep dive, industry workshop (the current reading and its tours), sovereign and regulated (government, healthcare and banking tours on control and location) |
| Architecture whiteboarding | Industries, parts, decision points, depth | Executive briefing (five key decisions and where to start), architecture deep dive, industry workshop (the current industry, every part), sovereign and regulated (location, security and model decisions) |

The same choices work as URL parameters:

| Page | Parameter | Example | Effect |
| --- | --- | --- | --- |
| Both | `ind` | `ind=banking,health` | Industry readings offered first |
| Both | `depth` | `depth=exec` | Executive depth; the switcher and links between the pages keep it |
| Full architecture | `uc` | `uc=bankkyc,hlmpi` | Use case tours offered first. An industry with none of its tours listed keeps all of them |
| Architecture whiteboarding | `parts` | `parts=back,path` | Parts to step through: `back`, `trust`, `forward`, `path` |
| Architecture whiteboarding | `steps` | `steps=1,3,5` | Decision points 1 to 13 to step through |

Examples:
- `index.html?ind=banking&uc=bankkyc,bankcredit&depth=exec`
- `whiteboarding.html?ind=government&parts=back,trust,path&steps=4,7,10,13&depth=exec`

## Sources

Sources sit next to the claims they support, not in a list at the bottom. Product details link to IBM, Red Hat, Confluent and HashiCorp pages. Regulation cards link only to official government and regulator pages for the UAE and Saudi Arabia.

The regulation cards are summaries to guide architecture decisions, not legal advice. Screens and payloads on connections are illustrative, drawn for this page, and not captured from a product.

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
| `src/industries.py` | Industry labels, roles and tours |
| `src/regs.py` | Regulation cards and their official sources |
| `src/samples.py` | Sample payloads per connection and industry |
| `src/screens.py` | Illustrative screens per connection |
| `src/tour3.js` | Full architecture behaviour: hover, pan and zoom, tours, full screen, pickers, depth and session setup |
| `src/theme.py` | Shared top bar, light and dark themes, and the selector highlight |
| `src/build.py` | Assembles `index.html` |
| `src/whiteboarding/wb_content.py` | Whiteboarding step text, industry walks, paths, patterns, repositories and sources |
| `src/whiteboarding/wb2_model.py` | The whiteboard board: the architecture's containers plus OpenShift AI and the OpenShift infrastructure layer |
| `src/whiteboarding/wb2_content.py` | What each step draws, its decision pin, pointers and decision guide |
| `src/whiteboarding/wb2.css`, `wb2.js` | Whiteboard look and behaviour: drawing, camera, decision guides, present mode and presenter bar, pickers, depth and session setup |
| `src/whiteboarding/wb2_build.py` | Assembles `whiteboarding.html`, including the blank board |

Personal project by Samet Kilictas. Not an official IBM publication.
