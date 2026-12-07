"""Illustrative screens for each connection sample: small mock windows drawn in HTML.
They show what a person would see at each end of the connection. Not product screenshots."""
from html import escape as _e

def e(x): return _e(str(x))

def tbl(cols, rows, hl=None, dim=()):
    th = "".join(f"<th>{e(c)}</th>" for c in cols)
    tr = []
    for i, r in enumerate(rows):
        cls = ' class="hl"' if i == hl else (' class="dim"' if i in dim else "")
        tr.append(f"<tr{cls}>" + "".join(f'<td{" class=\"nw\"" if not isinstance(c, Raw) and len(str(c)) <= 14 else ""}>{c if isinstance(c, Raw) else e(c)}</td>' for c in r) + "</tr>")
    return f'<table class="st"><thead><tr>{th}</tr></thead><tbody>{"".join(tr)}</tbody></table>'

class Raw(str): pass

def tag(t, k=""): return Raw(f'<span class="tg {k}">{e(t)}</span>')
def kv(pairs): return '<dl class="kv">' + "".join(f"<dt>{e(a)}</dt><dd>{b if isinstance(b, Raw) else e(b)}</dd>" for a, b in pairs) + "</dl>"
def bar(label, v, mx=1.0, note=""):
    return f'<div class="bl"><span>{e(label)}</span><b>{e(v)}{e(note)}</b></div><div class="bar"><i style="width:{min(100, round(100 * float(v) / mx))}%"></i></div>'
def hd(title, *tags): return f'<div class="hd"><b>{e(title)}</b>{"".join(tags)}</div>'
def ft(t): return f'<div class="ft">{e(t)}</div>'
def qry(t): return f'<div class="qry">{e(t)}</div>'
def tool(name, args): return f'<div class="tool">tool call: {e(name)}({e(args)})</div>'
def bub(t, who): return f'<div class="bub {who}">{t if isinstance(t, Raw) else e(t)}</div>'
def flow(*boxes):
    out = []
    for i, (k, name, sub) in enumerate(boxes):
        if i: out.append('<span class="ar" aria-hidden="true">&rarr;</span>')
        out.append(f'<div class="bx {k}"><small>{e(sub)}</small><b>{e(name)}</b></div>')
    return '<div class="flow">' + "".join(out) + "</div>"

def risk_tag(r): return tag(f"Risk: {r}", {"High": "r", "Medium": "y", "Low": "g"}.get(r, "n"))

def short(d, n=3):
    items = [(k, v) for k, v in d.items() if not isinstance(v, (list, dict))][:n]
    return ", ".join(f"{k}={v}" for k, v in items)

def answer_with_sources(text):
    for sep in ("Sources:", "Source:"):
        if sep in text:
            body, src = text.split(sep, 1)
            chips = "".join(tag(s.strip().rstrip("."), "n") for s in src.split(",") if s.strip())
            return Raw(e(body.strip()) + f'<div class="src">{chips}</div>')
    return Raw(e(text))

def SCR(title, html): return {"ht": title, "h": html}

# ---------- connections that do not change with the industry ----------
GENERIC = {
 "e_db_rep": SCR("Replication monitor: CORE.ACCOUNTS",
   hd("Subscription core-to-lakehouse", tag("Mirroring", "g")) +
   tbl(["Column", "Before", "After"], [["addr_line1", Raw('<s>Villa 12</s>'), "Apt 1405"]], hl=0) +
   ft("UPDATE on acct_id 88213, committed 07:42:11. Latency 1.8 s.")),
 "e_int_ice": SCR("Table history: silver.transactions",
   tbl(["Snapshot", "Operation", "Added rows", "Committed"],
       [["6214…5117", "append", "48,211", "today 02:14"], ["5980…2201", "append", "47,903", "yesterday 02:12"], ["5512…0934", "append", "46,577", "28 Nov 02:15"]], hl=0, dim=(1, 2)) +
   ft("Total rows 91,822,310. Older snapshots stay readable for time travel.")),
 "e_read": SCR("Query workspace: one table, three engines",
   tbl(["Engine", "Snapshot", "Rows", "Time"],
       [[tag("Presto"), "6214…5117", "91,822,310", "1.2 s"], [tag("Spark"), "6214…5117", "91,822,310", "38 s"], [tag("Db2"), "6214…5117", "91,822,310", "2.4 s"]]) +
   ft("Same snapshot, same answer. No engine keeps its own copy.")),
 "e_int_lin": SCR("Lineage: nightly_core_load",
   flow(("", "CORE.TRANSACTIONS", "Db2 source"), ("job", "nightly_core_load", "DataStage job"), ("", "silver.transactions", "Iceberg table")) +
   ft("Run 0193f6c2 completed 02:14. Click a node to see column-level lineage.")),
 "e_wxd_lin": SCR("Lineage: ctas_daily_summary",
   flow(("", "silver.transactions", "Iceberg table"), ("job", "ctas_daily_summary", "Presto query"), ("", "gold.daily_summary", "Iceberg table")) +
   ft("Captured from the query engine, no manual mapping.")),
 "e_dph": SCR("Data product: customer-360",
   hd("customer-360", tag("v1.3"), tag("Personal data masked", "n")) +
   kv([("Owner", "data-office"), ("Delivery", "direct access in watsonx.data"), ("Freshness", Raw(e("delivered 05:41, due 06:00 ") + tag("On time", "g")))]) +
   bar("Quality (contract minimum 0.95)", 0.97) +
   '<div class="sbtn">Request access</div>'),
 "e_dmcp_orch": SCR("Agent trace: search_assets",
   bub("Find our monthly revenue data", "u") + tool("search_assets", "query: monthly revenue") +
   '<div class="card">' + hd("gold.monthly_revenue", tag("Quality 0.97", "g"), tag("Lineage 4 hops")) +
   kv([("Business term", "Recognised revenue"), ("Rule", Raw(tag("Mask customer columns outside finance", "y")))]) + "</div>"),
 "e_wxd_people": SCR("SQL editor: Presto",
   qry("SELECT region, SUM(amount) AS total FROM gold.daily_summary …") +
   tbl(["region", "total"], [["Abu Dhabi", "18,204,330.10"], ["Dubai", "24,118,902.55"], ["Sharjah", "6,402,118.00"], ["Northern Emirates", "3,950,441.75"]]) +
   ft("4 rows, 0.8 s")),
 "e_orch_wxd": SCR("Query history: agent:assistant-01",
   hd("agent:assistant-01", tag("Masking applied", "y")) + qry("SELECT status, last_update FROM gold.case_status …") +
   tbl(["status", "last_update"], [["in review", "2026-11-30 07:10"]]) +
   ft("The agent's own identity, so its access is logged and limited like a person's.")),
}

# ---------- connections that change with the industry ----------
FRES = {
 "banking": (["card_id", "n", "total"], [["card-5241", "6", "9,870.00 AED"]]),
 "telecom": (["cell", "drops"], [["0412", "0.084"], ["0388", "0.061"]]),
 "airport": (["flight", "stand", "next_flight"], [["ZZ431", "C14", "ZZ208"]]),
 "government": (["service", "waiting"], [["trade-licence-renewal", "412"], ["visa-renewal", "96"]]),
 "energy": (["transformer", "meters_out"], [["T-5518", "118"], ["T-5520", "7"]]),
 "health": (["ward", "admissions"], [["ED", "27"], ["Maternity", "4"]]),
}
FRES["cross"] = FRES["banking"]

def industry(ind, g):
    d, m, ent, src = g["doc"], g["model"], g["ent"], g["src"]
    rule_t, rule_q, rows = g["rule"]
    v = g["value"]
    cols, res = FRES[ind]
    a = g["alert"]
    alert_kv = [(k, x) for k, x in a.items() if k not in ("alert", "reasons")]
    name = ent.get("name") or src.get("name") or ent["entity_id"]
    out = {
     "e_evt_conn": SCR(f"Topic messages: {g['topic']}",
       hd(g["topic"], tag("Schema v3, Avro")) +
       tbl(["Offset", "Key", "Value", "Time"],
           [["918202", g["key"], "…", "07:41:52"], ["918203", g["key"], "…", "07:42:01"], ["918204", g["key"], short(v), "07:42:09"]], hl=2, dim=(0, 1))),
     "e_cf1": SCR(f"Connector: source-{g['topic'].split('.')[0]}",
       hd(f"source-{g['topic'].split('.')[0]}", tag("Running", "g")) +
       kv([("Tasks", "2 of 2 running"), ("Writes to", g["topic"]), ("Throughput", "1,240 messages/s"), ("Last offset", "918204")])),
     "e_z_dg": SCR("Change capture from IBM Z",
       hd(g["zval"].get("source", "IBM Z"), tag("Replicating", "g")) +
       tbl(["Object", "Op", "Change"], [[g["zval"].get("table") or g["zval"].get("segment"), g["zval"]["op"], short({k: x for k, x in g["zval"].items() if k not in ("source", "table", "segment", "op")})]], hl=0) +
       ft(f"Published to {g['ztopic']}. Latency under 2 s.")),
     "e_cf2": SCR("Flink statement output",
       hd("Statement running", tag("Running", "g"), tag("Window closed 07:50", "n")) +
       tbl(cols, res, hl=0) + ft("New rows appear as each window closes.")),
     "e_cf3": SCR(f"Tableflow: {g['topic']}",
       flow(("", g["topic"], "Kafka topic"), ("job", "Tableflow", "materializes"), ("", g["table"], "Iceberg table")) +
       kv([("Schema", "from Schema Registry"), ("Last commit", "07:42:15"), ("Status", Raw(tag("Materializing", "g")))])),
     "e_flink_rtce": SCR(f"Alert: {a['alert']}",
       hd(a["alert"].replace("_", " "), tag("Open", "r")) + kv(alert_kv) +
       ("<div class=\"src\">" + "".join(tag(r, "n") for r in a.get("reasons", [])) + "</div>" if a.get("reasons") else "")),
     "e_rtce_orch": SCR("Agent trace: get_current_state",
       tool("get_current_state", f"key: {g['key']}") + '<div class="card">' + kv(list(g["state"].items())) + "</div>" +
       ft("Live state, read as the agent asks. No batch delay.")),
     "e_tf_ext": SCR("SQL editor: Presto",
       qry(f"SELECT * FROM tableflow.{g['table']} …") +
       tbl(list(v.keys())[:3], [list(v.values())[:3]]) + ft("1 of 100 rows. Read in place, no copy.")),
     "e_crm_mdm": SCR(f"Source record: {src.get('source')}",
       kv([(k, x) for k, x in src.items() if k != "source"]) + '<div class="src">' + tag("Sent to matching") + "</div>"),
     "e_mdm_orch": SCR(f"Master entity: {ent['entity_id']}",
       hd(name, tag(ent["type"]), *( [tag("Priority customer", "r")] if ent.get("priority_customer") else [] )) +
       (bar("Match confidence", ent["confidence"]) if "confidence" in ent else "") +
       tbl(["Source", "Record"], [[r["source"], r.get("id") or r.get("mrn")] for r in ent["records"]])),
     "e_mdm_gold": SCR("Curated table: master entities",
       tbl(["entity_id", "type", "sources", "updated"], [[ent["entity_id"], ent["type"], len(ent["records"]), "2026-11-30"]], hl=0)),
     "e_rules": SCR("Same query, two roles",
       qry(rule_q.replace("\n", " ")) +
       '<div class="panes">' + "".join(f"<div>{tag(who, 'g' if i else 'n')}<div class=\"mono\">{e(val)}</div></div>" for i, (who, val) in enumerate(rows)) + "</div>" +
       ft(f"Rule: {rule_t}")),
     "e_cc_udi": SCR(f"Document: {d['id']}",
       '<div class="doc"><div class="pg">' + hd(d["cls"], tag(f"Access: {d['acl']}", "n")) +
       '<div class="ln"></div><div class="ln" style="width:85%"></div><div class="ln" style="width:92%"></div><div class="ln" style="width:60%"></div></div></div>' +
       kv([("Retention", "per records schedule"), ("Status", Raw(tag("Sent to pipeline", "g")))])),
     "e_int_milvus": SCR(f"Vector search: {d['cls'].lower()}",
       qry(d["query"]) +
       tbl(["#", "Chunk", "Score", "Text"], [["1", d["id"] + "#c3", "0.89", d["passage"]], ["2", d["id"] + "#c7", "0.81", "…"]], hl=0, dim=(1,))),
     "e_cc_orch": SCR("Agent trace: search_documents",
       tool("search_documents", f"query: {d['query']}") +
       '<div class="card">' + hd(d["id"], tag(f"Access checked: {d['acl']}", "g")) + f'<div><mark>{e(d["passage"])}</mark></div></div>' +
       ft("3 passages returned, each with its source document.")),
     "e_models_gov": SCR(f"Factsheet: {m['name']} v{m['ver']}",
       hd(f"{m['name']} v{m['ver']}", risk_tag(m["risk"]), tag("Approved", "g")) +
       kv([("Use case", m["use"]), ("Source", "OpenShift AI model registry")]) +
       "".join(bar(k.replace("_", " "), x) for k, x in m["metrics"].items())),
     "e_models_orch": SCR(f"Model endpoint: {m['name']}-{m['ver']}",
       (bub(g["chat"][0], "u") + bub(answer_with_sources(g["chat"][1]), "a") + ft("Served by vLLM on OpenShift AI. 212 tokens, 0.9 s.")) if m["kind"] == "llm" else
       (hd(f"{m['name']} v{m['ver']}", tag("Prediction", "g")) + tbl(["Input", "Value"], [[k, x] for k, x in m["feats"]]) +
        kv([(m["out"][0].replace("_", " "), m["out"][1])]) + ft("Served by a KServe runtime on OpenShift AI. 14 ms."))),
     "e_gov_orch": SCR("Agent monitoring: assistant-01",
       hd("assistant-01", tag(f"Model {m['name']} v{m['ver']}"), tag("Within tolerance", "g")) +
       tbl(["Time", "Event", "Risk", "Control"], [["07:44", f"tool_call {m['tool']}", m["rk"], "C-31 human review"], ["07:41", "tool_call search", "none", "none"]], hl=0, dim=(1,)) +
       ft("Each call is tied to a risk and a control in the governance console.")),
     "e_orch_people": SCR("Assistant chat",
       bub(g["chat"][0], "u") + bub(answer_with_sources(g["chat"][1]), "a")),
    }
    return out

CSS = r"""
.scr{border:1px solid #c6c6c6;margin:8px 0 4px;background:#fff;font-size:12px;line-height:1.35;color:#161616}
.scrbar{background:#161616;color:#f4f4f4;font-size:11.5px;padding:4px 8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.scrb{padding:8px}
.scr .st{width:100%;border-collapse:collapse;margin:0 0 4px;table-layout:auto}
.scr .st th{background:#e0e0e0;text-align:left;font-weight:600;padding:3px 6px;font-size:11px}
.scr .st td{border-bottom:1px solid #e0e0e0;padding:3px 6px;font:11px/1.35 'IBM Plex Mono',Menlo,monospace;overflow-wrap:anywhere;vertical-align:top}
.scr .st td.nw{white-space:nowrap}.scr .st tr.hl td{background:#edf5ff}.scr .st tr.dim td{color:#8d8d8d}
.scr .tg{display:inline-block;font:11px/1.5 'IBM Plex Sans',sans-serif;padding:0 7px;border-radius:9px;background:#d0e2ff;color:#0043ce;margin:0 4px 2px 0;white-space:nowrap}
.scr .tg.g{background:#a7f0ba;color:#0e6027}.scr .tg.r{background:#ffd7d9;color:#a2191f}.scr .tg.y{background:#fcf4d6;color:#684e00}.scr .tg.n{background:#e0e0e0;color:#393939}
.scr .kv{display:grid;grid-template-columns:auto 1fr;gap:2px 10px;margin:0 0 4px}
.scr .kv dt{color:#525252}.scr .kv .tg{white-space:normal}.scr .kv dd{margin:0;font:11px/1.35 'IBM Plex Mono',Menlo,monospace;overflow-wrap:anywhere;align-self:center}
.scr .bl{display:flex;justify-content:space-between;gap:8px;font-size:11.5px}.scr .bl b{font-weight:600}
.scr .bar{height:6px;background:#e0e0e0;margin:2px 0 6px}.scr .bar i{display:block;height:100%;background:#0f62fe}
.scr .flow{display:flex;align-items:stretch;gap:4px;margin:0 0 4px}
.scr .flow .bx{border:1px solid #8d8d8d;padding:4px 6px;flex:1;min-width:0}
.scr .flow .bx small{display:block;font-size:10.5px;color:#525252}
.scr .flow .bx b{display:block;font:600 11px/1.3 'IBM Plex Mono',Menlo,monospace;overflow-wrap:anywhere}
.scr .flow .bx.job{border-color:#0f62fe;background:#edf5ff}
.scr .flow .ar{color:#0f62fe;font-weight:600;align-self:center}
.scr .bub{max-width:88%;padding:6px 8px;margin:0 0 6px}
.scr .bub.u{margin-left:auto;background:#e0e0e0}.scr .bub.a{background:#edf5ff;border-left:3px solid #0f62fe}
.scr .src{margin-top:4px}
.scr .tool{font:11px/1.35 'IBM Plex Mono',Menlo,monospace;background:#f4f4f4;border:1px dashed #8d8d8d;padding:3px 6px;margin:0 0 6px;overflow-wrap:anywhere}
.scr .card{border:1px solid #e0e0e0;padding:6px;margin:0 0 4px}
.scr .doc{background:#f4f4f4;padding:8px;margin:0 0 6px}.scr .doc .pg{background:#fff;padding:8px;box-shadow:0 1px 3px rgba(0,0,0,.15)}
.scr .doc .ln{height:5px;background:#e0e0e0;margin:5px 0}
.scr mark{background:#fcf4d6;padding:0 2px}
.scr .panes{display:flex;gap:6px;margin:0 0 4px}.scr .panes>div{flex:1;border:1px solid #e0e0e0;padding:6px;min-width:0}
.scr .mono{font:11px/1.35 'IBM Plex Mono',Menlo,monospace;overflow-wrap:anywhere;margin-top:2px}
.scr .qry{font:11px/1.35 'IBM Plex Mono',Menlo,monospace;background:#f4f4f4;padding:4px 6px;margin:0 0 6px;overflow-wrap:anywhere}
.scr .ft{font-size:11px;color:#6f6f6f;margin-top:2px}
.scr .hd{display:flex;align-items:center;gap:4px 6px;margin:0 0 6px;flex-wrap:wrap}.scr .hd b{font-size:12.5px;margin-right:2px}
.scr .sbtn{display:inline-block;background:#0f62fe;color:#fff;font-size:11.5px;padding:3px 10px;margin-top:2px}
.scr s{color:#a2191f}
.tip pre.code.short{max-height:120px}
.pinhint{font-size:12px;color:#0043ce;margin:0}
"""
