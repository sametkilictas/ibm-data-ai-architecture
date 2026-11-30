# How watsonx.data intelligence, watsonx.data integration and watsonx.data work together

An interactive architecture page. It shows how data moves through watsonx.data integration, IBM Confluent and IBM Master Data Management into the watsonx.data lakehouse, how watsonx.data intelligence governs it, and how watsonx.governance, watsonx Orchestrate, Red Hat OpenShift AI, IBM Content Cortex, HashiCorp Vault, IBM Bob and IBM Concert Secure Coder fit around it.

Live page: https://sametkilictas.github.io/ibm-data-ai-architecture/

## What you can do on the page

- Hover or tap any part for what it does and what it connects to.
- Hover or tap a connection for an illustrative screen and a sample payload of what flows through it.
- Pick a use case and follow its guided tour step by step.
- Switch the industry reading: banking, telecom, airport, government, energy and utilities, or healthcare. The architecture stays the same; labels, roles, tours, samples and regulations change.
- Open a regulation card to highlight the parts of the architecture it affects.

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

Personal project by Samet Kilictas. Not an official IBM publication.
