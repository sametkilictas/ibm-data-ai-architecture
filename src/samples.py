"""Illustrative payloads for each connection. Formats follow public specs where they exist
(OpenLineage RunEvent, MCP JSON-RPC, Iceberg snapshot summary, OpenAI-compatible API served by vLLM for language models,
Open Inference Protocol for classical models, Flink SQL).
Product-specific field and tool names are illustrative."""
import json

def j(o):
    return json.dumps(o, indent=1, ensure_ascii=False).replace('\n ', '\n  ')

def S(fmt, code, note=None):
    return {"f": fmt, "c": code, "n": note}

GENERIC = {
 "e_int_dw": S("Load job into a reporting mart", "job: load_sales_summary\nsource: CORE.SALES (change data capture)\ntarget: DW.SALES_SUMMARY_15MIN\nschedule: every 15 minutes"),
 "e_dw_wxd": S("One Iceberg table, two engines", "-- created in watsonx.data, read from the warehouse\nSELECT region, total FROM iceberg.gold.sales_summary;"),
 "e_dint_dw": S("Catalog entry", "asset: DW.SALES_SUMMARY_15MIN\nowner: Finance data office\nlineage: CORE.SALES -> load_sales_summary -> DW.SALES_SUMMARY_15MIN"),
 "e_rules_dv": S("Data protection rule on a virtual table", "rule: mask the national ID for analysts\nSELECT name, national_id FROM VIRT.CUSTOMERS;\nanalyst        → XXXXXXXXXXXXXXX\ncompliance     → 784-1990-0000000-1"),
 "e_dv_wxd": S("A virtual table over two stores", "CREATE VIEW VIRT.SALES_ALL AS\n  SELECT * FROM LAKEHOUSE.SALES_2026\n  UNION ALL\n  SELECT * FROM DW.SALES_HISTORY;"),
 "e_dv_dw": S("A query pushed to the warehouse", "SELECT region, SUM(total) FROM DW.SALES_HISTORY\nWHERE year = 2025 GROUP BY region;\n-- runs in the warehouse; only the result travels"),
 "e_dv_people": S("One SQL endpoint for people and apps", "SELECT c.segment, SUM(s.total)\nFROM VIRT.CUSTOMERS c JOIN VIRT.SALES_ALL s ON s.customer_id = c.id\nGROUP BY c.segment;"),
 "e_orch_ba": S("Agents and workflows call each other", "agent to workflow:\nPOST /workflows/loan-exception\n{ \"case\": \"LN-20418\", \"reason\": \"income document mismatch\",\n  \"requested_by\": \"credit-agent\", \"needs\": [\"underwriter approval\"] }\n\nworkflow step to agent:\n\"Summarise the evidence for case LN-20418\" → draft summary returned to the process"),
 "e_ba_people": S("A task for a person", "Task: approve loan exception LN-20418\nAssigned to: underwriting team, due in 2 days\nActions: approve, reject, ask for documents"),
 "e_rules_guard": S("The same rule, enforced at the source", "rule: mask the national ID for analysts\nGuardium rewrites the query at the database:\nSELECT name, MASK(national_id) FROM CUSTOMERS;"),
 "e_dv_src": S("A source queried where it is", "SELECT account_id, balance FROM VIRT.CORE_ACCOUNTS WHERE branch = 'DXB-014';\n-- runs in the core database; nothing is copied"),
 "e_dw_bi": S("Dashboard query on a summary table", "SELECT region, SUM(total) FROM DW.SALES_SUMMARY_15MIN GROUP BY region;"),
 "e_wxd_bi": S("Dashboard query through Presto", "SELECT region, SUM(amount) FROM gold.daily_summary GROUP BY region;"),
 "e_bi_people": S("Dashboard tile", "Sales today: 4.2M, refreshed 09:15"),
 "e_db_rep": S("CDC change record", j({"table": "CORE.ACCOUNTS", "op": "UPDATE", "commit_ts": "2026-11-30T07:42:11Z",
   "before": {"acct_id": 88213, "addr_line1": "Villa 12"}, "after": {"acct_id": 88213, "addr_line1": "Apt 1405"}})),
 "e_int_ice": S("Iceberg snapshot summary", j({"operation": "append", "added-data-files": "12", "added-records": "48211",
   "total-records": "91822310", "snapshot-id": 6214790233018845117})),
 "e_read": S("Same snapshot, three engines", "-- Presto, Spark and Db2 read one copy\nSELECT * FROM silver.transactions\n  FOR VERSION AS OF 6214790233018845117;"),
 "e_int_lin": S("OpenLineage RunEvent", j({"eventType": "COMPLETE", "eventTime": "2026-11-30T02:14:08Z",
   "run": {"runId": "0193f6c2-7a1e-7d40-9c55-2f1e0b6a9d31"}, "job": {"namespace": "wxdi", "name": "nightly_core_load"},
   "inputs": [{"namespace": "db2://core", "name": "CORE.TRANSACTIONS"}],
   "outputs": [{"namespace": "iceberg://lakehouse", "name": "silver.transactions"}]})),
 "e_wxd_lin": S("OpenLineage RunEvent from a query", j({"eventType": "COMPLETE", "job": {"namespace": "presto://wxd", "name": "ctas_daily_summary"},
   "inputs": [{"namespace": "iceberg://lakehouse", "name": "silver.transactions"}],
   "outputs": [{"namespace": "iceberg://lakehouse", "name": "gold.daily_summary"}]})),
 "e_dph": S("Data product contract", j({"product": "customer-360", "version": "1.3", "owner": "data-office",
   "contract": {"freshness": "daily by 06:00", "quality_min": 0.95, "personal_data": "masked"},
   "delivery": "direct access in watsonx.data"})),
 "e_dmcp_orch": S("MCP tools/call", "→ " + json.dumps({"jsonrpc": "2.0", "id": 7, "method": "tools/call",
   "params": {"name": "search_assets", "arguments": {"query": "monthly revenue"}}}) +
   "\n← gold.monthly_revenue\n  term: Recognised revenue (finance glossary)\n  quality: 0.97   lineage: 4 hops\n  rule: mask customer columns for non-finance roles",
   "Tool names are illustrative."),
 "e_wxd_people": S("SQL through Presto", "SELECT region, SUM(amount) AS total\nFROM gold.daily_summary\nWHERE day >= current_date - INTERVAL '7' DAY\nGROUP BY region;"),
 "e_orch_wxd": S("Agent query under its own identity", "-- runs as service ID agent:assistant-01\nSELECT status, last_update\nFROM gold.case_status\nWHERE entity_id = 'ent-40921';\n-- masking rules for agent:assistant-01 apply"),
 "e_read1": None, "e_read2": None, "e_read3": None,
}

# Per-industry ingredients for the templated connections
ING = {
 "banking": dict(
  topic="card.authorizations", key="card-5241",
  value={"auth_id": "a9f2c71e", "amount": 4200.00, "currency": "AED", "mcc": "5732", "merchant_country": "GB", "device": "new", "ts": "2026-11-30T07:42:09Z"},
  flink="SELECT card_id, COUNT(*) AS n, SUM(amount) AS total\nFROM TABLE(TUMBLE(TABLE card_auth,\n  DESCRIPTOR(ts), INTERVAL '10' MINUTES))\nGROUP BY card_id, window_start, window_end\nHAVING COUNT(*) > 5;",
  alert={"alert": "velocity", "card_id": "card-5241", "score": 0.91, "reasons": ["6 authorizations in 10 min", "new device", "foreign merchant"]},
  table="payments.card_authorizations", state={"card_id": "card-5241", "hold": True, "score": 0.91, "last_auth": "07:44:51"},
  ztopic="z.core.balances", zval={"source": "Db2 for z/OS", "table": "BAL", "op": "U", "acct": 88213, "balance": 15230.55},
  src={"source": "crm", "source_id": "C-55120", "name": "Sara Al Ameri", "dob": "1988-03-02", "email": "s.alameri@example.com"},
  ent={"entity_id": "ent-40921", "type": "person", "name": "Sara Al Ameri", "records": [{"source": "crm", "id": "C-55120"}, {"source": "core", "id": "88213"}, {"source": "cards", "id": "CU-9912"}], "confidence": 0.97},
  rule=("mask IBAN unless group fraud_ops", "SELECT iban FROM gold.customers\nWHERE entity_id = 'ent-40921';",
        [("analyst", "AE07 •••• •••• •••• •••• 456"), ("fraud_ops", "AE07 0331 2345 6789 0123 456")]),
  doc={"id": "LN-2026-04471", "cls": "Loan contract", "acl": "credit-ops", "query": "prepayment clause", "passage": "The borrower may prepay all or part of the loan…"},
  model={"name": "credit-risk", "ver": "4.2", "use": "Retail credit decisions", "risk": "High", "metrics": {"auc": 0.81, "disparate_impact": 0.93},
         "kind": "ml", "tool": "score", "rk": "R-114 unfair outcome", "out": ("probability_of_default", 0.07),
         "feats": [("monthly_income", 18500.0), ("total_exposure", 240000.0), ("years_as_customer", 7.0), ("utilisation", 0.62)]},
  chat=("Why was this payment held?", "Six authorizations in ten minutes from a new device at a foreign merchant. Score 0.91. Sources: fraud alert 07:45, policy FR-12."),
 ),
 "telecom": dict(
  topic="network.cell_kpis", key="cell-0412",
  value={"cell": "0412", "rat": "5G", "drop_rate": 0.084, "prb_util": 0.97, "alarm": "LINK_DEGRADED", "ts": "2026-11-30T07:42:09Z"},
  flink="SELECT cell, AVG(drop_rate) AS drops\nFROM TABLE(TUMBLE(TABLE cell_kpis,\n  DESCRIPTOR(ts), INTERVAL '5' MINUTES))\nGROUP BY cell, window_start, window_end\nHAVING AVG(drop_rate) > 0.05;",
  alert={"alert": "cell_degradation", "cell": "0412", "affected_subscribers": 1840, "since": "07:35"},
  table="network.cell_kpis", state={"cell": "0412", "status": "degraded", "eta_fix": "09:30", "affected": 1840},
  ztopic="z.billing.usage", zval={"source": "Db2 for z/OS", "table": "USAGE", "op": "I", "msisdn_hash": "9f1c…", "mb": 512},
  src={"source": "sim", "source_id": "S-77120", "name": "Omar Haddad", "msisdn": "+971 50 000 4512", "id_type": "EID"},
  ent={"entity_id": "sub-1192", "type": "subscriber", "records": [{"source": "prepaid", "id": "S-77120"}, {"source": "fibre", "id": "F-20931"}, {"source": "business", "id": "B-4410"}], "confidence": 0.95},
  rule=("mask MSISDN unless group care_fraud", "SELECT name, msisdn FROM gold.subscribers\nWHERE entity_id = 'sub-1192';",
        [("analyst", "Omar Haddad | +971 5• ••• ••12"), ("care_fraud", "Omar Haddad | +971 50 000 4512")]),
  doc={"id": "CT-2026-1180", "cls": "Service contract", "acl": "care", "query": "early termination fee", "passage": "If the customer ends the plan before 12 months…"},
  model={"name": "churn", "ver": "3.1", "use": "Retention offers", "risk": "Medium", "metrics": {"auc": 0.78, "disparate_impact": 0.95},
         "kind": "ml", "tool": "score", "rk": "R-114 unfair outcome", "out": ("churn_probability", 0.64),
         "feats": [("tenure_months", 26.0), ("monthly_spend", 189.0), ("complaints_90d", 2.0), ("data_gb", 41.5)]},
  chat=("Is there an outage near me?", "Yes. Cell 0412 has been degraded since 07:35. Engineers expect a fix by 09:30. Source: live network state."),
 ),
 "airport": dict(
  topic="acdm.milestones", key="ZZ431-20261130",
  value={"flight": "ZZ431", "milestone": "ELDT", "planned": "07:55", "estimated": "08:40", "stand": "C14", "connecting_pax": 63},
  flink="SELECT m.flight, p.stand, p.next_flight\nFROM milestones AS m\nJOIN stand_plan FOR SYSTEM_TIME AS OF m.proc_time AS p\n  ON m.flight = p.flight\nWHERE m.estimated > p.next_on_block;",
  alert={"alert": "stand_conflict", "stand": "C14", "flights": ["ZZ431", "ZZ208"], "overlap_min": 25},
  table="ops.acdm_milestones", state={"stand": "C14", "conflict": True, "options": ["C16", "D02"]},
  ztopic="z.legacy.resources", zval={"source": "Db2 for z/OS", "table": "RES", "op": "U", "resource": "BELT-07", "status": "down"},
  src={"source": "loyalty", "source_id": "L-90031", "name": "Lina Farouk", "prm": "WCHR"},
  ent={"entity_id": "pax-5120", "type": "passenger", "records": [{"source": "loyalty", "id": "L-90031"}, {"source": "retail", "id": "R-118"}, {"source": "prm", "id": "P-77"}], "confidence": 0.93},
  rule=("ops sees counts, not names", "SELECT flight, passenger, document_no\nFROM gold.connections WHERE flight = 'ZZ431';",
        [("ops_center", "ZZ431 | •••••• | P•••••21"), ("prm_service", "ZZ431 | Lina Farouk | P4400121")]),
  doc={"id": "SOP-OPS-112", "cls": "Stand allocation SOP", "acl": "ops", "query": "remote stand for wide-body", "passage": "Wide-body aircraft may use remote stands D01 to D04 when…"},
  model={"name": "pax-flow", "ver": "2.0", "use": "Security lane staffing", "risk": "Low", "metrics": {"mape": 0.07},
         "kind": "ml", "tool": "forecast", "rk": "R-207 inaccurate forecast", "out": ("passengers_at_security", 1480.0),
         "feats": [("hour", 6.0), ("departures", 14.0), ("booked_passengers", 2310.0), ("weekday", 2.0)]},
  chat=("Where should ZZ431 park?", "Stand C16 is free from 08:30 and fits the aircraft. C14 overlaps ZZ208 by 25 minutes. Source: stand plan, SOP-OPS-112."),
 ),
 "government": dict(
  topic="services.applications", key="app-30917",
  value={"service": "trade-licence-renewal", "channel": "app", "status": "pending_documents", "entity": "economy", "ts": "2026-11-30T07:42:09Z"},
  flink="SELECT service, COUNT(*) AS waiting\nFROM TABLE(TUMBLE(TABLE applications,\n  DESCRIPTOR(ts), INTERVAL '1' HOURS))\nWHERE status = 'pending_documents'\nGROUP BY service, window_start, window_end;",
  alert={"alert": "backlog", "service": "trade-licence-renewal", "waiting": 412, "sla_breach_in": "6h"},
  table="services.applications", state={"service": "trade-licence-renewal", "backlog": 412, "avg_wait_h": 19},
  ztopic="z.registry.changes", zval={"source": "Db2 for z/OS", "table": "PERSON", "op": "U", "registry_id": "R-0091"},
  src={"source": "licensing", "source_id": "LIC-55120", "name": "Sara Al Ameri", "eid": "784-1988-•••••••-1"},
  ent={"entity_id": "res-40921", "type": "resident", "household": "hh-1182", "records": [{"source": "licensing", "id": "LIC-55120"}, {"source": "payments", "id": "PAY-7731"}, {"source": "cases", "id": "CS-210"}], "confidence": 0.96},
  rule=("mask the national ID unless group case_officers", "SELECT name, national_id FROM gold.residents\nWHERE entity_id = 'res-40921';",
        [("analytics", "Sara Al Ameri | 784-••••-•••••••-1"), ("case_officers", "Sara Al Ameri | 784-1988-0000000-1")]),
  doc={"id": "CS-2026-0210", "cls": "Case file", "acl": "case-officers", "query": "previous decisions", "passage": "The committee approved the variation on condition that…"},
  model={"name": "case-summary", "ver": "1.4", "use": "Case file summaries", "risk": "High", "metrics": {"faithfulness": 0.92},
         "kind": "llm", "tool": "summarize", "rk": "R-131 personal data in output"},
  chat=("What is pending on this licence?", "Two documents are missing: the tenancy contract and the NOC. Source: application app-30917."),
 ),
 "energy": dict(
  topic="ami.events", key="mtr-7730021",
  value={"meter": "mtr-7730021", "event": "POWER_FAIL_LAST_GASP", "feeder": "F-221", "transformer": "T-5518", "ts": "2026-11-30T07:42:09Z"},
  flink="SELECT transformer, COUNT(*) AS meters_out\nFROM TABLE(TUMBLE(TABLE ami_events,\n  DESCRIPTOR(ts), INTERVAL '2' MINUTES))\nWHERE event = 'POWER_FAIL_LAST_GASP'\nGROUP BY transformer, window_start, window_end\nHAVING COUNT(*) >= 5;",
  alert={"alert": "outage", "transformer": "T-5518", "feeder": "F-221", "meters_out": 118, "priority_customers": 3},
  table="grid.ami_events", state={"transformer": "T-5518", "status": "out", "crew": "assigned", "eta": "10:15", "customers": 118},
  ztopic="z.billing.accounts", zval={"source": "Db2 for z/OS", "table": "ACCT", "op": "U", "account": "ACC-30122", "tariff": "R2"},
  src={"source": "billing", "source_id": "ACC-30122", "premise": "P-88120", "meter": "mtr-7730021", "phone": "+971 50 000 9988"},
  ent={"entity_id": "prem-88120", "type": "premise", "records": [{"source": "billing", "id": "ACC-30122"}, {"source": "eam", "id": "T-5518"}, {"source": "ami", "id": "mtr-7730021"}], "priority_customer": True},
  rule=("mask phone unless group field_dispatch", "SELECT premise, phone FROM gold.outage_customers\nWHERE transformer = 'T-5518' LIMIT 1;",
        [("analyst", "P-88120 | +971 5• ••• ••88"), ("field_dispatch", "P-88120 | +971 50 000 9988")]),
  doc={"id": "PRM-T5518", "cls": "Work permit", "acl": "field-crews", "query": "isolation procedure", "passage": "Isolate the transformer at switch S-14 before…"},
  model={"name": "transformer-failure", "ver": "2.3", "use": "Maintenance planning", "risk": "Medium", "metrics": {"recall": 0.84},
         "kind": "ml", "tool": "score", "rk": "R-207 inaccurate forecast", "out": ("failure_probability", 0.31),
         "feats": [("age_years", 21.0), ("load_factor", 0.93), ("oil_temp_c", 78.0), ("faults_12m", 3.0)]},
  chat=("When is power back on my street?", "A crew is assigned to transformer T-5518. Estimated restoration 10:15. Source: live outage state."),
 ),
 "health": dict(
  topic="hl7.adt", key="MRN-118204",
  value={"msg": "ADT^A01", "facility": "clinic-03", "mrn": "118204", "ward": "ED", "ts": "2026-11-30T07:42:09Z"},
  flink="SELECT ward, COUNT(*) AS admissions\nFROM TABLE(TUMBLE(TABLE adt,\n  DESCRIPTOR(ts), INTERVAL '30' MINUTES))\nWHERE msg = 'ADT^A01'\nGROUP BY ward, window_start, window_end;",
  alert={"alert": "ed_surge", "ward": "ED", "admissions_30m": 27, "beds_free": 4},
  table="clinical.adt_events", state={"ward": "ED", "occupancy": 0.94, "beds_free": 4},
  ztopic="z.claims.lines", zval={"source": "Db2 for z/OS", "table": "CLAIM", "op": "I", "claim": "CL-55102", "status": "submitted"},
  src={"source": "clinic-03", "mrn": "118204", "name": "Ahmed Saleh", "dob": "1961-07-19"},
  ent={"entity_id": "pat-7731", "type": "patient", "records": [{"source": "hospital-01", "mrn": "5520911"}, {"source": "clinic-03", "mrn": "118204"}], "confidence": 0.98},
  rule=("research sees no names and only birth year", "SELECT name, dob, diagnosis FROM gold.encounters\nWHERE entity_id = 'pat-7731';",
        [("research", "••••• | 1961 | E11.9"), ("care_team", "Ahmed Saleh | 1961-07-19 | E11.9")]),
  doc={"id": "DS-2026-88120", "cls": "Discharge summary", "acl": "care-team", "query": "medication changes", "passage": "Metformin dose increased to…"},
  model={"name": "discharge-summary", "ver": "1.2", "use": "Draft discharge summaries", "risk": "High", "metrics": {"faithfulness": 0.94},
         "kind": "llm", "tool": "summarize", "rk": "R-152 unsafe wording"},
  chat=("Draft the discharge summary", "Draft ready for review. Two medication changes and one follow-up. Sources: notes 28 Nov, lab 29 Nov. Needs clinician sign-off."),
 ),
}
ING["cross"] = ING["banking"]

import screens as _scr
for _k, _v in _scr.GENERIC.items():
    if GENERIC.get(_k): GENERIC[_k].update(_v)

def model_call(g):
    """A language model answers a chat request through vLLM; a classical model scores a row of features through KServe."""
    m = g["model"]
    if m["kind"] == "llm":
        return S("OpenAI-compatible request served by vLLM", "POST /v1/chat/completions\n" + j({"model": m["name"] + "-" + m["ver"],
                 "messages": [{"role": "user", "content": g["chat"][0]}], "max_tokens": 300}))
    req = {"inputs": [{"name": "features", "shape": [1, len(m["feats"])], "datatype": "FP64", "data": [v for _, v in m["feats"]]}]}
    res = {"outputs": [{"name": m["out"][0], "shape": [1], "datatype": "FP64", "data": [m["out"][1]]}]}
    return S("Open Inference Protocol request to a KServe runtime", f"POST /v2/models/{m['name']}/infer\n" + json.dumps(req) + "\n← " + json.dumps(res),
             "Features, in order: " + ", ".join(k for k, _ in m["feats"]) + ". Names are illustrative.")


def industry_samples(ind):
    g = ING[ind]
    rule_t, rule_q, rows = g["rule"]
    d = g["doc"]; m = g["model"]
    out = {
     "e_evt_conn": S("Kafka record, value in Avro via Schema Registry", f"topic: {g['topic']}\nkey:   {g['key']}\nvalue: " + j(g["value"])),
     "e_cf1": S("Connector writes to a topic", f"connector: source-{g['topic'].split('.')[0]}\ntopic: {g['topic']}  partition 3\noffset: 918204  status: RUNNING"),
     "e_z_dg": S("CDC from IBM Z into Kafka", f"topic: {g['ztopic']}\nvalue: " + j(g["zval"])),
     "e_cf2": S("Flink SQL over the topic", g["flink"]),
     "e_cf3": S("Tableflow materialization", f"topic {g['topic']}\n  → Iceberg table {g['table']}\nschema: from Schema Registry\ncommits: continuous"),
     "e_flink_rtce": S("Derived event from Flink", j(g["alert"])),
     "e_rtce_orch": S("MCP tools/call for live state", "→ " + json.dumps({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
        "params": {"name": "get_current_state", "arguments": {"key": g["key"]}}}) + "\n← " + json.dumps(g["state"]), "Tool names are illustrative."),
     "e_tf_ext": S("Presto query on a Tableflow table, no copy", f"SELECT *\nFROM tableflow.{g['table']}\nWHERE ts > current_date - INTERVAL '30' DAY\nLIMIT 100;", "Catalog names are illustrative."),
     "e_crm_mdm": S("Source record sent to MDM", j(g["src"])),
     "e_mdm_orch": S("Entity API response", f"GET /entities/{g['ent']['type']}/{g['ent']['entity_id']}\n" + j(g["ent"]), "Path and fields are illustrative."),
     "e_mdm_gold": S("Row in the curated zone", j({"entity_id": g["ent"]["entity_id"], "type": g["ent"]["type"], "source_count": len(g["ent"]["records"]), "updated": "2026-11-30"})),
     "e_rules": S("Data protection rule at query time", f"rule: {rule_t}\n{rule_q}\n" + "\n".join(f"{who:<14}→ {val}" for who, val in rows)),
     "e_cc_udi": S("Document handed to the pipeline", j({"doc_id": d["id"], "class": d["cls"], "acl": [d["acl"]], "retention": "per records schedule"})),
     "e_int_milvus": S("Chunk and embedding into Milvus", j({"collection": d["cls"].lower().replace(" ", "_"), "id": d["id"] + "#c3", "text": d["passage"], "vector": "[0.0132, -0.0441, 0.0897, …]", "source_doc": d["id"]})),
     "e_cc_orch": S("MCP call to Content Cortex", "→ " + json.dumps({"jsonrpc": "2.0", "id": 9, "method": "tools/call",
        "params": {"name": "search_documents", "arguments": {"query": d["query"], "doc": d["id"]}}}) +
        f"\n← 3 passages, access checked for role {d['acl']}\n  \"{d['passage']}\"", "Tool names are illustrative."),
     "e_models_gov": S("Inventory and factsheet entry", j({"model": m["name"], "version": m["ver"], "source": "OpenShift AI model registry",
        "use_case": m["use"], "risk_rating": m["risk"], "approved": True, "metrics": m["metrics"]}), "Field names are illustrative."),
     "e_models_orch": model_call(g),
     "e_gov_orch": S("Agent activity linked to risk", j({"agent": "assistant-01", "event": "tool_call", "tool": m["tool"],
        "model": f"{m['name']} v{m['ver']}", "risk": m["rk"], "control": "C-31 human review", "status": "within tolerance"}), "Field names are illustrative."),
     "e_orch_people": S("Agent answer with sources", f"user:  {g['chat'][0]}\nagent: {g['chat'][1]}"),
    }
    for _k, _v in _scr.industry(ind, g).items():
        if out.get(_k): out[_k].update(_v)
    return out
