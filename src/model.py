"""Data model for the interactive architecture: nodes, edges, use cases."""
from facts import FACTS

W, H = 1700, 1250

# id: (x, y, w, h, title, sub, kind, parent, is_container)
# kind: g gray, b blue, m purple, p teal, s strip, src source
NODES = {}
def N(i, x, y, w, h, t, s=None, k="g", p=None, c=False):
    NODES[i] = dict(x=x, y=y, w=w, h=h, t=t, s=s, k=k, p=p, c=c)

# ---- Data control plane
N("p_dint", 20, 20, 1660, 168, "watsonx.data intelligence", "Data control plane for meaning, quality, lineage, access and sharing", "ctrl", c=True)
N("di_cat", 34, 84, 200, 84, "Catalog and glossary", "data classes, business terms", p="p_dint")
N("di_dq", 246, 84, 170, 84, "Data quality", "profiling, rules, scores", p="p_dint")
N("di_lin", 428, 84, 290, 84, "Lineage graph", "OpenLineage events and scanners", "m", p="p_dint")
N("di_mcp", 730, 84, 176, 84, "MCP server", "context for agents", "m", p="p_dint")
N("di_dpr", 918, 84, 342, 84, "Data protection rules", "mask, filter rows, deny", "p", p="p_dint")
N("di_dph", 1272, 84, 394, 84, "Data Product Hub", "products, contracts", p="p_dint")

# ---- Sources column
N("src_db", 20, 322, 170, 50, "Core databases", "Db2, Oracle, SaaS", "src")
N("p_cc", 20, 382, 170, 50, "IBM Content Cortex", "documents, records", "src")
N("src_evt", 20, 514, 170, 52, "Apps and IoT", "events, clickstream", "src")
N("src_z", 20, 578, 170, 52, "IBM Z", "Db2, IMS, VSAM", "src")
N("src_crm", 20, 726, 170, 52, "CRM and onboarding", "customer records", "src")

# ---- Integration
N("p_int", 246, 268, 560, 176, "watsonx.data integration", "Batch, CDC, streaming and documents in one control plane", "data", c=True)
N("in_rep", 258, 322, 170, 50, "Replication", "CDC, Data Replication", p="p_int")
N("in_batch", 441, 322, 170, 50, "Batch ETL and ELT", "DataStage", p="p_int")
N("in_stream", 624, 322, 170, 50, "Streaming", "StreamSets", p="p_int")
N("in_udi", 258, 382, 170, 50, "Unstructured", "docs to embeddings", p="p_int")
N("in_obs", 441, 382, 170, 50, "Observability", "runs, schema drift", p="p_int")
N("in_remote", 624, 382, 170, 50, "Remote engines", "run near the source", p="p_int")

# ---- Confluent
N("p_cf", 246, 460, 560, 186, "IBM Confluent", "Stream, connect, process, govern, query", "data", c=True)
N("cf_conn", 258, 514, 125, 52, "Kafka Connect", "connectors", p="p_cf")
N("cf_kafka", 395, 514, 125, 52, "Kafka topics", "event log", p="p_cf")
N("cf_flink", 532, 514, 125, 52, "Flink", "enrich, detect", p="p_cf")
N("cf_tf", 669, 514, 125, 52, "Tableflow", "topics to Iceberg", p="p_cf")
N("cf_dg", 258, 578, 125, 52, "IBM Data Gate", "Db2 z/OS to Kafka", p="p_cf")
N("cf_sr", 395, 578, 125, 52, "Schema Registry", "data contracts", p="p_cf")
N("cf_rtce", 532, 578, 262, 52, "Real-Time Context Engine", "live state to agents over MCP", "m", p="p_cf")

# ---- MDM
N("p_mdm", 246, 662, 560, 128, "IBM Master Data Management", "Matching and stewardship for customer records", "data", c=True)
N("mdm_match", 258, 726, 262, 52, "Matching engine", "records become trusted entities", p="p_mdm")
N("mdm_ent", 532, 726, 262, 52, "Master entities", "golden records through APIs", p="p_mdm")

# ---- Lakehouse
N("p_wxd", 916, 268, 400, 522, "watsonx.data", "Open hybrid lakehouse", "data", c=True)
N("wx_ice", 928, 322, 180, 50, "Iceberg tables", "one copy, every engine", "b", p="p_wxd")
N("wx_milvus", 928, 382, 180, 50, "Milvus", "vector embeddings", p="p_wxd")
N("wx_obj", 928, 442, 180, 50, "Object storage", "S3, IBM COS, ADLS", p="p_wxd")
N("wx_ext", 928, 514, 180, 52, "External catalogs", "zero copy, both ways", p="p_wxd")
N("wx_presto", 1124, 322, 180, 50, "Presto", "SQL, query optimizer", p="p_wxd")
N("wx_spark", 1124, 382, 180, 50, "Spark", "batch, ML, Gluten", p="p_wxd")
N("wx_db2", 1124, 442, 180, 50, "Warehouse engines", "Db2, Netezza on shared tables", p="p_wxd")
N("wx_os", 1124, 514, 180, 52, "OpenSearch, Cassandra", "search, operational apps", p="p_wxd")
N("wx_meta", 928, 582, 376, 40, "Shared metastore for every engine", None, "s", p="p_wxd")
N("wx_zones", 928, 638, 376, 52, "Raw and refined zones", "bronze and silver Iceberg tables", p="p_wxd")
N("wx_gold", 928, 726, 376, 52, "Curated zone", "gold tables, master entities, data products", "b", p="p_wxd")

# ---- AI row
N("p_gov", 20, 830, 370, 170, "watsonx.governance", "AI control plane for models and agents", "ctrl", c=True)
N("gv_inv", 32, 884, 167, 50, "AI inventory", "use cases, factsheets", "m", p="p_gov")
N("gv_eval", 211, 884, 167, 50, "Evaluate, monitor", "quality, drift, gen AI", p="p_gov")
N("gv_guard", 32, 942, 167, 50, "Guardrail policies", "define once, reuse", "p", p="p_gov")
N("gv_risk", 211, 942, 167, 50, "Risk and controls", "OpenPages, agents", p="p_gov")

N("p_orch", 430, 830, 480, 170, "watsonx Orchestrate", "Agents and the agentic control plane", "data", c=True)
N("or_agents", 442, 884, 222, 50, "Agents", "multi-agent, ADK, flows", p="p_orch")
N("or_cp", 676, 884, 222, 50, "Agentic control plane", "access, analytics, controls", p="p_orch")
N("or_mcp", 442, 942, 222, 50, "MCP toolkits", "data, content, live streams", "m", p="p_orch")
N("or_guard", 676, 942, 222, 50, "Content guardrails", "block non-compliant output", "p", p="p_orch")

N("p_people", 926, 830, 390, 170, "People and apps", "Analysts, data scientists, business users", "g", c=True)
N("pe_bi", 938, 884, 177, 50, "Analysts", "ad hoc SQL through Presto", p="p_people")
N("pe_ds", 1127, 884, 177, 50, "Data science", "Spark, notebooks", p="p_people")
N("pe_biz", 938, 942, 177, 50, "Business users, apps", "data products, agent chat", p="p_people")
N("pe_int", 1127, 942, 177, 50, "IBM Integration", "APIs, events, AI gateway", p="p_people")

N("p_models", 20, 1050, 500, 120, "Models", "Registered and evaluated before agents use them", "g", c=True)
N("m_osai", 32, 1104, 232, 52, "Red Hat OpenShift AI", "catalog, registry, vLLM", p="p_models")
N("m_3p", 276, 1104, 232, 52, "Third-party models", "AWS, Azure, open weights", p="p_models")

N("p_build", 536, 1050, 780, 120, "Build and secure", "How teams ship pipelines and agents safely", "g", c=True)
N("b_bob", 548, 1104, 180, 52, "IBM Bob", "AI development partner", p="p_build")
N("b_sc", 740, 1104, 180, 52, "Concert Secure Coder", "pre-commit risk, fixes", p="p_build")
N("b_vault", 932, 1104, 180, 52, "HashiCorp Vault", "secrets, every connection", p="p_build")
N("b_guard", 1124, 1104, 180, 52, "IBM Guardium", "data and AI security", p="p_build")

N("p_ocp", 20, 1190, 1296, 40, "Self-managed on Red Hat OpenShift through IBM Software Hub, with IBM Fusion and IBM Storage Ceph on premises and IBM Sovereign Core for sovereign control. SaaS on IBM Cloud and AWS.", None, "s")

# ---- Edges: id -> dict(pts, kind, ends, labels[(x,y,text,anchor)], title)
# ---- mock-up: warehouses as a layer of their own, reporting and planning, and (optional) business automation
N("p_dv", 1420, 268, 260, 188, "IBM Data Virtualization", "Query data where it lives", "data", c=True)
N("dv_virt", 1432, 322, 236, 50, "Virtual tables", "one view over many sources", p="p_dv")
N("dv_push", 1432, 382, 236, 50, "Governed queries", "masking, row filters, deny", "p", p="p_dv")
# kept above y=1050 and compact: the whiteboard moves everything below that line
N("p_ba", 1420, 940, 260, 112, "Business automation", "Workflows and decisions", "data", c=True)
N("ba_wf", 1432, 990, 112, 50, "Workflow", "human tasks", p="p_ba")
N("ba_dec", 1556, 990, 112, 50, "Decisions", "business rules", p="p_ba")
N("p_dw", 1420, 500, 260, 188, "Data warehouses", "Standalone, or on shared Iceberg", "data", c=True)
N("dw_db2", 1432, 554, 236, 50, "Db2 Warehouse", "reporting marts, SQL", p="p_dw")
N("dw_nz", 1432, 614, 236, 50, "Netezza", "high-concurrency analytics", p="p_dw")
N("p_bi", 1420, 732, 260, 188, "Reporting and planning", "Dashboards, reports, plans", "data", c=True)
N("bi_cog", 1432, 786, 236, 50, "Cognos Analytics", "dashboards, reports", p="p_bi")
N("bi_pa", 1432, 846, 236, 50, "Planning Analytics", "plans, what-if, write-back", p="p_bi")
# the platform slab spans the wider canvas
NODES["p_ocp"]["w"] = 1660  # the platform slab runs under every layer, the right-hand column included

EDGES = {}
def E(i, pts, k, ends, labels=(), title="", head=True):
    EDGES[i] = dict(pts=pts, k=k, ends=ends, labels=list(labels), title=title, head=head)

E("e_db_rep", [(190, 347), (256, 347)], "data", ["src_db", "in_rep", "in_batch"], [(218, 340, "CDC", "middle")], "Source changes into replication and batch pipelines")
E("e_cc_udi", [(190, 407), (256, 407)], "data", ["p_cc", "in_udi"], [(218, 400, "docs", "middle")], "Documents to Unstructured Data Integration")
E("e_evt_conn", [(190, 540), (256, 540)], "data", ["src_evt", "cf_conn"], [(218, 533, "events", "middle")], "Events into Kafka Connect")
E("e_z_dg", [(190, 604), (256, 604)], "data", ["src_z", "cf_dg"], [(218, 597, "CDC", "middle")], "Mainframe changes into IBM Data Gate")
E("e_crm_mdm", [(190, 752), (256, 752)], "data", ["src_crm", "mdm_match"], [(218, 745, "records", "middle")], "Source records into master data management")
E("e_cf1", [(383, 540), (393, 540)], "data", ["cf_conn", "cf_kafka"], [], "Connectors write to topics")
E("e_cf2", [(520, 540), (530, 540)], "data", ["cf_kafka", "cf_flink"], [], "Flink reads topics")
E("e_cf3", [(657, 540), (667, 540)], "data", ["cf_kafka", "cf_flink", "cf_tf"], [], "Topics, including Flink results, to Tableflow")
E("e_flink_rtce", [(594, 566), (594, 576)], "data", ["cf_flink", "cf_rtce"], [], "Flink results to the Real-Time Context Engine")
E("e_int_ice", [(806, 347), (926, 347)], "data", ["in_rep", "in_batch", "in_stream", "wx_ice"], [(855, 339, "tables", "middle")], "Pipelines write Iceberg tables")
E("e_int_milvus", [(806, 407), (926, 407)], "data", ["in_udi", "wx_milvus"], [(855, 399, "embeddings", "middle")], "Unstructured pipelines populate Milvus")
E("e_tf_ext", [(794, 540), (926, 540)], "data", ["cf_tf", "wx_ext"], [(855, 532, "zero copy", "middle")], "Tableflow tables queried in place")
E("e_mdm_gold", [(806, 752), (926, 752)], "data", ["mdm_ent", "wx_gold"], [(855, 744, "entities", "middle")], "Master entities land in the curated zone")
E("e_read", [(1108, 347), (1116, 347), (1116, 540), (1108, 540)], "data", ["wx_ice", "wx_ext", "wx_presto", "wx_spark", "wx_db2"], [], "Engines read Iceberg and external tables", head=False)
E("e_read1", [(1116, 347), (1122, 347)], "data", ["wx_ice", "wx_presto"], [], "Engines read Iceberg")
E("e_read2", [(1116, 407), (1122, 407)], "data", ["wx_ice", "wx_spark"], [], "Engines read Iceberg")
E("e_read3", [(1116, 467), (1122, 467)], "data", ["wx_ice", "wx_db2"], [], "Engines read Iceberg")
E("e_int_lin", [(470, 268), (470, 170)], "meta", ["p_int", "in_obs", "di_lin"], [(478, 214, "OpenLineage", "start"), (478, 228, "pipeline runs", "start")], "Integration emits OpenLineage events")
E("e_wxd_lin", [(950, 268), (950, 238), (640, 238), (640, 170)], "meta", ["p_wxd", "wx_presto", "wx_spark", "di_lin", "di_cat"], [(652, 230, "query lineage, metadata", "start")], "watsonx.data emits lineage and metadata")
E("e_rules", [(1000, 170), (1000, 266)], "pol", ["di_dpr", "p_wxd", "wx_presto"], [(1008, 214, "rules enforced", "start"), (1008, 228, "at query time", "start")], "Rules defined in intelligence, enforced in watsonx.data")
E("e_dph", [(1290, 170), (1290, 266)], "meta", ["di_dph", "wx_gold", "p_wxd"], [(1282, 222, "data products", "end")], "Data products governed in intelligence, delivered from watsonx.data")
E("e_dmcp_orch", [(896, 170), (896, 828)], "meta", ["di_mcp", "or_mcp", "p_orch"], [(890, 466, "agent", "end"), (890, 480, "context", "end")], "Agents read governed context over MCP")
E("e_rtce_orch", [(794, 604), (814, 604), (814, 828)], "meta", ["cf_rtce", "or_mcp", "p_orch"], [(822, 690, "live state", "start"), (822, 704, "over MCP", "start")], "Live state to agents over MCP")
E("e_mdm_orch", [(700, 778), (700, 828)], "data", ["mdm_ent", "or_agents"], [(708, 812, "entity API", "start")], "Agents call master entities")
E("e_wxd_people", [(1120, 790), (1120, 828)], "data", ["wx_presto", "wx_spark", "wx_milvus", "wx_os", "pe_bi", "pe_ds", "pe_biz"], [(1128, 814, "SQL, Spark, vectors, search", "start")], "Engines serve people and apps")
E("e_orch_wxd", [(860, 830), (860, 808), (950, 808), (950, 792)], "data", ["or_agents", "wx_presto", "p_wxd"], [(958, 812, "governed SQL", "start")], "Agents query through watsonx.data")
E("e_orch_people", [(910, 967), (936, 967)], "data", ["or_agents", "pe_biz"], [], "Agents serve business users")
E("e_gov_orch", [(430, 913), (392, 913)], "meta", ["or_cp", "gv_risk", "gv_eval"], [], "Agent activity linked to risks and controls")
E("e_cc_orch", [(20, 407), (10, 407), (10, 1018), (560, 1018), (560, 1002)], "meta", ["p_cc", "or_mcp"], [(200, 1013, "content over MCP", "start")], "Agents act on content over MCP")
E("e_models_gov", [(110, 1050), (110, 1002)], "meta", ["m_osai", "m_3p", "gv_inv", "gv_eval"], [(118, 1040, "register, evaluate", "start")], "Models registered and evaluated")
E("e_models_orch", [(470, 1050), (470, 1002)], "data", ["m_osai", "m_3p", "or_agents"], [(478, 1040, "inference", "start")], "Agents call models")

# ---- Node details (hover and tap)
U = {
    "dint": "https://www.ibm.com/products/watsonx-data-intelligence",
    "int": "https://www.ibm.com/products/watsonx-data-integration",
    "wxd": "https://www.ibm.com/products/watsonx-data",
    "cf": "https://www.ibm.com/products/confluent",
    "mdm": "https://www.ibm.com/products/match-360",
    "cc": "https://www.ibm.com/products/content-cortex",
    "gov": "https://www.ibm.com/docs/en/DSXDOC/wsj/analyze-data/xgov-external-models.html",
    "orch": "https://www.ibm.com/new/announcements/introducing-the-agentic-control-plane",
    "osai": "https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.4/html/managing_model_registries/overview-of-model-registries_managing-model-registries",
    "bob": "https://newsroom.ibm.com/2026-04-28-introducing-ibm-bob-ai-development-partner-that-takes-enterprises-from-ai-assisted-coding-to-production-ready-software",
    "sc": "https://www.ibm.com/products/concert/secure-coder",
    "vault": "https://www.ibm.com/docs/SSNFH6_5.4.x/hub/admin/vaults.html",
}
# ---- mock-up lines
E("e_int_dw", [(760, 268), (760, 252), (1362, 252), (1362, 594), (1418, 594)], "data", ["in_batch", "in_rep", "p_dw", "dw_db2", "dw_nz"], [(1140, 246, "batch, CDC", "start")], "Pipelines load the warehouses")
E("e_dw_wxd", [(1316, 640), (1430, 640)], "data", ["wx_db2", "wx_ice", "wx_meta", "dw_db2", "dw_nz"], [(1368, 632, "shared", "middle"), (1368, 656, "Iceberg", "middle")], "Warehouses and the lakehouse share Iceberg tables")
E("e_dint_dw", [(1470, 190), (1470, 266)], "meta", ["di_cat", "di_lin", "p_dv", "dv_virt", "p_dw"], [(1478, 228, "catalog, lineage", "start")], "Virtual tables and warehouse tables are catalogued and traced")
E("e_rules_dv", [(1596, 190), (1596, 266)], "pol", ["di_dpr", "p_dv", "dv_push"], [(1604, 222, "rules", "start"), (1604, 236, "enforced", "start")], "Rules defined in intelligence, enforced on virtual tables")
E("e_dv_wxd", [(1318, 345), (1430, 345)], "data", ["wx_ice", "wx_presto", "dv_virt"], [(1372, 337, "query", "start"), (1372, 361, "in place", "start")], "Virtual tables query the lakehouse in place")
E("e_dv_dw", [(1550, 498), (1550, 458)], "data", ["dw_db2", "dw_nz", "dv_virt"], [(1558, 482, "query in place", "start")], "Virtual tables query the warehouses in place")
E("e_dw_bi", [(1510, 688), (1510, 730)], "data", ["dw_db2", "dw_nz", "bi_cog", "bi_pa"], [(1518, 714, "summary tables", "start")], "Reports read summary tables in the warehouses")
E("e_wxd_bi", [(1316, 760), (1418, 760)], "data", ["wx_presto", "bi_cog"], [(1368, 752, "SQL", "middle")], "Reports query the lakehouse through Presto")
E("e_bi_people", [(1420, 880), (1318, 880)], "data", ["bi_cog", "bi_pa", "pe_bi", "pe_biz"], [(1368, 872, "reports,", "middle"), (1368, 896, "plans", "middle")], "Dashboards, reports and plans reach people")
E("e_orch_ba", [(880, 1000), (880, 1030), (1400, 1030), (1400, 1015), (1430, 1015)], "data", ["or_agents", "ba_wf", "ba_dec"], [(1000, 1024, "agents and workflows call each other", "start")], "Agents start workflows over MCP, and workflows invoke agents for single steps", head="both")
E("e_ba_people", [(1420, 975), (1318, 975)], "data", ["ba_wf", "pe_biz"], [(1368, 968, "tasks", "middle")], "Workflows give people tasks and approvals")
E("e_rules_guard", [(1330, 190), (1330, 1130), (1306, 1130)], "pol", ["di_dpr", "b_guard"], [(1338, 1100, "rules at", "start"), (1338, 1114, "the source", "start")], "Rules defined in intelligence, enforced at the data source by Guardium Data Protection")
E("e_dv_src", [(20, 347), (8, 347), (8, 196), (1404, 196), (1404, 300), (1418, 300)], "data", ["src_db", "src_z", "src_crm", "dv_virt"], [(16, 262, "query in place", "start")], "Virtual tables query the sources in place")
E("e_dv_people", [(1420, 430), (1392, 430), (1392, 950), (1318, 950)], "data", ["dv_push", "dv_virt", "pe_bi", "pe_ds", "pe_biz"], [(1346, 942, "SQL", "start")], "People and apps query virtual tables and see only what the rules allow")

INFO = {
 "p_ba": ("IBM product", "IBM Cloud Pak for Business Automation: workflow automation and decisions for processes that run for days and need people to approve steps.", "It works both ways with watsonx Orchestrate: agents start workflows over MCP, and a workflow invokes agents for steps such as reading a document or drafting a reply.", "https://www.ibm.com/products/cloud-pak-for-business-automation"),
 "ba_wf": ("IBM product", "IBM Business Automation Workflow: processes, cases and human tasks that run for days or weeks.", "A step can invoke a watsonx Orchestrate agent, and agents can start workflows over MCP.", "https://www.ibm.com/products/business-automation-workflow"),
 "ba_dec": ("Component", "Decisions: business rules that return the same answer for the same facts.", "", None),
 "p_dv": ("IBM product", "IBM Data Virtualization: one SQL view over data that stays where it is, in source databases, the lakehouse and the warehouses.", "Use it when data must not move. It enforces the data protection rules from watsonx.data intelligence.", "https://www.ibm.com/docs/en/ws-and-kc?topic=rules-authorization-model-views"),
 "dv_virt": ("Capability", "Virtual tables: views that join data across sources without copying it, governed through the catalog.", "", None),
 "dv_push": ("Capability", "Governed queries: each query runs in place, and masking, row filter and deny rules apply to the result.", "", None),
 "p_dw": ("IBM products", "IBM's data warehouses, as stores in their own right. They hold curated and summarised tables for reporting, and they can share Iceberg tables and metadata with watsonx.data, so a copy is optional.", "", "https://www.ibm.com/data-warehouse"),
 "dw_db2": ("IBM product", "Db2 Warehouse: reporting marts and SQL analytics, as a service or as software.", "", "https://www.ibm.com/products/db2-warehouse"),
 "dw_nz": ("IBM product", "Netezza: high-concurrency analytics, as an appliance, as software or as a service.", "", "https://www.ibm.com/products/netezza"),
 "p_bi": ("IBM products", "Where people read and plan: Cognos Analytics for dashboards and reports, Planning Analytics for plans and what-if analysis.", "", None),
 "bi_cog": ("IBM product", "Cognos Analytics: dashboards and reports. A live query is as fresh as the store it reads. A cached data set is as fresh as its last refresh.", "", "https://www.ibm.com/products/cognos-analytics"),
 "bi_pa": ("IBM product", "Planning Analytics: plans, forecasts and what-if analysis in in-memory cubes that are loaded on a schedule. It writes plan data back.", "", "https://www.ibm.com/products/planning-analytics"),
 "p_dint": ("IBM product", "Catalog and glossary, data quality, lineage, data protection rules and Data Product Hub, with a managed MCP server for AI agents.", "The data control plane. It holds what each table means, where it came from and who may see it.", U["dint"]),
 "di_cat": ("Capability of watsonx.data intelligence", "Profiling assigns predefined data classes, such as IBAN, to columns, and stewards link columns to business terms.", "", None),
 "di_dq": ("Capability of watsonx.data intelligence", "Automated profiling, quality rules and scores, shown on each asset next to its lineage and business terms.", "", None),
 "di_lin": ("Capability of watsonx.data intelligence", "Formerly IBM Manta Data Lineage. Consumes OpenLineage events from watsonx.data integration and watsonx.data, and scans third-party tools.", "", None),
 "di_mcp": ("Capability of watsonx.data intelligence", "Exposes catalog, quality scores, lineage, glossary, protection rules and data products as tools agents can call. Managed with the SaaS edition; an open-source version is available to self-host.", "", None),
 "di_dpr": ("Capability of watsonx.data intelligence", "Rules that mask values, filter rows or deny access, evaluated every time someone reads a governed asset. Presto in watsonx.data, Data Virtualization and Guardium Data Protection enforce them.", "", "https://dataplatform.cloud.ibm.com/docs/content/wsj/governance/data-protection-rules-enforcement.html"),
 "di_dph": ("Capability of watsonx.data intelligence", "Packages curated tables as data products with an owner, a domain and a data contract. Subscribers can get direct access to watsonx.data resources.", "", None),
 "src_db": ("Source", "Operational databases and SaaS systems that hold accounts, balances and transactions.", "Feed watsonx.data integration through log-based CDC and batch loads.", None),
 "p_cc": ("IBM product, GA " + FACTS["cortex"]["since"], "Unifies FileNet Content Manager, Content Manager OnDemand and Content Manager Enterprise Edition, with records, retention and fine-grained access. Ships production MCP servers.", "Holds contracts and statements. Agents act on documents in place over MCP, and pipelines take copies for retrieval.", U["cc"]),
 "src_evt": ("Source", "Mobile apps, card networks and devices that emit events.", "Enter IBM Confluent through Kafka Connect.", None),
 "src_z": ("Source", "Mainframe systems of record: Db2 for z/OS, IMS and VSAM.", "IBM Data Gate for Confluent streams Db2 for z/OS changes into Kafka topics. For IMS and VSAM, IBM Data Replication can write changes to Kafka.", "https://www.ibm.com/products/data-replication"),
 "src_crm": ("Source", "CRM, onboarding and card systems, each with its own customer ID.", "Feed IBM Master Data Management.", None),
 "p_int": ("IBM product", "DataStage batch, StreamSets streaming, IBM Data Replication and Unstructured Data Integration in one control plane, with data observability.", "Moves data into the lakehouse and emits an OpenLineage event for every run.", U["int"]),
 "in_rep": ("Capability of watsonx.data integration", "IBM Data Replication: log-based change data capture with near-real-time delivery and low load on the source.", "", None),
 "in_batch": ("Capability of watsonx.data integration", "DataStage batch ETL and ELT flows, with pushdown to the target when it is cheaper.", "", None),
 "in_stream": ("Capability of watsonx.data integration", "StreamSets streaming flows that adapt to schema changes and data drift.", "", None),
 "in_udi": ("Capability of watsonx.data integration", "Unstructured Data Integration: ingests, transforms and enriches documents, then populates embeddings in vector stores such as Milvus.", "", None),
 "in_obs": ("Capability of watsonx.data integration", "Data observability across pipelines: late runs, failures and schema drift.", "", None),
 "in_remote": ("Capability of watsonx.data integration", "Remote engines run a pipeline inside the network where the data lives.", "", None),
 "p_cf": ("IBM product, acquired " + FACTS["confluent"]["since"], "Data streaming platform built on Apache Kafka. Confluent groups its platform as stream, connect, process, govern and query.", "Carries events in real time to Flink, to agents and, through Tableflow, to the lakehouse.", U["cf"]),
 "cf_conn": ("Component of IBM Confluent", "Kafka Connect: source and sink connectors that move data between systems and Kafka without custom code.", "", None),
 "cf_kafka": ("Component of IBM Confluent", "Kafka topics: the durable, ordered event log that every consumer reads.", "", None),
 "cf_flink": ("Component of IBM Confluent", "Apache Flink joins, enriches and derives business context from streams as data changes.", "", None),
 "cf_tf": ("Component of IBM Confluent", "Tableflow, a Confluent Cloud feature, materializes Kafka topics as Apache Iceberg tables without a separate batch pipeline.", "", "https://docs.confluent.io/cloud/current/topics/tableflow/overview.html"),
 "cf_dg": ("IBM component", "IBM Data Gate for Confluent: change data capture from Db2 for z/OS, published as Kafka events through a Kafka Connect source connector for Confluent Platform.", "", "https://www.ibm.com/products/data-gate-for-confluent"),
 "cf_sr": ("Component of IBM Confluent", "Schema Registry stores each topic's schema in Avro, JSON Schema or Protobuf and checks that producers write data that matches it.", "", None),
 "cf_rtce": ("Component of IBM Confluent", "Real-Time Context Engine: a fully managed Confluent Cloud service that serves current data from Kafka topics to AI agents over MCP.", "", "https://docs.confluent.io/cloud/current/ai/confluent-intelligence/overview.html"),
 "p_mdm": ("IBM product", "IBM's master data management service, renamed from IBM Match 360 with version 2.3 in February 2026.", "Resolves customer records from many systems into master entities. IBM lists watsonx.data intelligence as required for profiling, automapping, data quality workflows and governance; matching runs without it.", U["mdm"]),
 "mdm_match": ("Capability of IBM Master Data Management", "Generates a data model from new sources, then matches records into entities. Stewards review suspect pairs and fix quality issues.", "", None),
 "mdm_ent": ("Capability of IBM Master Data Management", "The golden record for each customer, available to business users and systems through APIs.", "", None),
 "p_wxd": ("IBM product", "Open hybrid lakehouse: Apache Iceberg tables on object storage, a shared metastore, and Presto, Spark, Db2, Netezza and Milvus engines.", "Keeps one copy of each table and enforces data protection rules when queries run.", U["wxd"]),
 "wx_ice": ("Capability of watsonx.data", "Apache Iceberg tables in Parquet on object storage. Every engine reads the same copy.", "", None),
 "wx_milvus": ("Capability of watsonx.data", "Milvus, the vector database built into watsonx.data, stores and queries embeddings for retrieval-augmented generation.", "", None),
 "wx_obj": ("Capability of watsonx.data", "Object storage on Amazon S3, IBM Cloud Object Storage or Azure Data Lake Storage holds the table files.", "", None),
 "wx_ext": ("Capability of watsonx.data", "Zero copy in both directions. watsonx.data reads Confluent Tableflow tables in place with Spark and Presto. watsonx.data as a Service also reads Databricks Unity Catalog and Snowflake Open Catalog tables through their catalogs. Other engines can read watsonx.data tables through its Iceberg REST catalog.", "Nothing is copied: each platform keeps its own tables and the engines read them in place.", "https://dataplatform.cloud.ibm.com/docs/content/wsj/wx-data/whats_new-wdp.html?context=wxd&audience=wdp"),
 "wx_presto": ("Engine in watsonx.data", "Presto (Java and C++) for interactive SQL, with IBM's Db2 cost-based optimizer applied to its query plans. Data protection rules apply to the queries it runs.", "", None),
 "wx_spark": ("Engine in watsonx.data", "Spark for batch transformation and machine learning, including the Gluten-accelerated engine.", "", None),
 "wx_db2": ("Engines in watsonx.data", "Db2 and Netezza warehouse engines sharing the same Iceberg data and metadata.", "", None),
 "wx_os": ("Engines in watsonx.data", "OpenSearch serves search and AI retrieval, and Apache Cassandra serves scalable operational applications, next to Presto and Spark.", "Self-managed, they can also hold live state that Flink keeps current, in place of the cloud-only Real-Time Context Engine.", U["wxd"]),
 "wx_meta": ("Capability of watsonx.data", "The metadata service every engine uses, so all of them see the same tables and schemas.", "", None),
 "wx_zones": ("Design pattern", "Raw and refined Iceberg zones in a medallion layout, which IBM describes for watsonx.data with Data Product Hub.", "", None),
 "wx_gold": ("Design pattern", "Gold tables, master entities and the tables behind published data products.", "", None),
 "p_gov": ("IBM product", "AI inventory and factsheets, evaluations and monitoring, guardrail policies, and risk and compliance through OpenPages.", "The AI control plane. Models and agents get registered, evaluated and tied to risks here.", U["gov"]),
 "gv_inv": ("Capability of watsonx.governance", "AI use cases and a model inventory with factsheets. External models from AWS, Azure and other platforms enter through the API or Python client.", "", None),
 "gv_eval": ("Capability of watsonx.governance", "Quality, fairness, drift and explainability for ML models, and generative AI metrics for prompt templates. Results land in factsheets.", "", None),
 "gv_guard": ("Capability of watsonx.governance", "Guardrails defined once in the governance inventory and reused across use cases. They can block or mask a response when a risk is detected.", "", None),
 "gv_risk": ("Capability of watsonx.governance", "OpenPages model risk governance. The Orchestrate integration previewed at Think 2026 links agent activity and breaches to risks and controls.", "", None),
 "p_orch": ("IBM product", "IBM's agent platform. At Think 2026 IBM positioned the next generation as an agentic control plane for agents that different teams build on different frameworks.", "Runs the agents that read governed context over MCP and query data through watsonx.data.", U["orch"]),
 "or_agents": ("Capability of watsonx Orchestrate", "Agents and multi-agent flows, built without code or with the Agent Development Kit.", "", None),
 "or_cp": ("Capability of watsonx Orchestrate", "The agentic control plane shows which agents can reach which integrations and data sources. On IBM Cloud and AWS since June 2026, and on premises with IBM Software Hub 5.4.", "", None),
 "or_mcp": ("Capability of watsonx Orchestrate", "MCP toolkits connect agents to MCP servers such as watsonx.data intelligence, Content Cortex and the Confluent Real-Time Context Engine.", "", None),
 "or_guard": ("Capability of watsonx Orchestrate", "Content guardrails detect and block non-compliant outputs before they reach users.", "", None),
 "p_people": ("Consumers", "Analysts, data scientists, business users and the apps they use.", "", None),
 "pe_bi": ("Consumer", "Analysts who run ad hoc SQL through Presto. Dashboards and reports come from Cognos Analytics, in Reporting and planning.", "", None),
 "pe_ds": ("Consumer", "Data scientists running Spark from notebooks, for example in watsonx.ai.", "", None),
 "pe_biz": ("Consumer", "Business users who subscribe to data products or work through agent chat, and the apps they use.", "", None),
 "pe_int": ("IBM product", "IBM Integration (formerly webMethods Hybrid Integration and Cloud Pak for Integration) connects applications, APIs, events and data. Event Endpoint Management publishes Kafka topics as governed, reusable event products, a gateway governs agent calls to models and MCP servers, and IBM MQ carries transactional messages.", "Apps reach data products and events through managed APIs instead of direct database access.", "https://www.ibm.com/products/webmethods-hybrid-integration"),
 "p_models": ("Model layer", "Models that agents and applications call, whether IBM-hosted, self-hosted or third-party.", "", None),
 "m_osai": ("Red Hat product", "Red Hat OpenShift AI. Administrators control which catalog models users can see, the model registry stores and versions models, and KServe runtimes serve them: vLLM for language models, others for classical models.", "Each new model version gets reported to the watsonx.governance inventory before agents use it.", U["osai"]),
 "m_3p": ("Third-party", "Models hosted on AWS, Azure or other platforms, and open-weight models from Hugging Face.", "Registered in watsonx.governance as external models and evaluated there.", None),
 "p_build": ("Delivery layer", "The tools teams use to write, check and connect pipelines and agents.", "", None),
 "b_bob": ("IBM product, GA " + FACTS["bob"]["since"], "IBM's AI development partner. Bob 2 has Agent, Plan and Ask modes, MCP support and BobShell, and a self-hosted option.", "Builds pipelines, agents and MCP servers, and can query watsonx.data intelligence lineage for impact analysis. In spec-driven development the whole team works with it, from product owner to operations.", U["bob"]),
 "b_sc": ("IBM product, generally available", "IBM Concert Secure Coder finds vulnerabilities, insecure dependencies and misconfigurations before commit and guides the fix inside the IDE, including Bob and VS Code.", "", U["sc"]),
 "b_vault": ("IBM company since 2025", "HashiCorp Vault stores credentials as secrets. IBM Software Hub reads connection credentials from it, and administrators can require secrets for every connection.", "", U["vault"]),
 "p_ocp": ("Red Hat platform", "Red Hat OpenShift runs the self-managed editions on premises or in public clouds through IBM Software Hub. On premises, IBM Fusion HCI with IBM Storage Ceph provides the object storage for watsonx.data. IBM Sovereign Core adds a customer-operated control plane with continuous compliance evidence for sovereign environments. SaaS editions run on IBM Cloud and AWS.", "", "https://www.ibm.com/products/sovereign-core"),
 "b_guard": ("IBM product", "IBM Guardium Data Security Center covers data monitoring, detection and response, data and AI security posture, and cryptography management in one place.", "Guardium watches how data and AI are used. Guardium Data Protection also enforces the data protection rules from watsonx.data intelligence at the data source, by rewriting queries, for example to mask a column.", "https://www.ibm.com/products/guardium-data-security-center"),
}

UCS = [
 dict(id="audit", intro="You will follow a balance from the core banking database to an auditor's dashboard, and see where each hop gets recorded.", name="Audit a number", q="Where did this number come from?", who="Internal audit", steps=[
  ("Capture changes at the source", "IBM Data Replication reads changes from the core database log in near real time, with low load on the source. DataStage runs the nightly batch loads. Both run in the watsonx.data integration control plane.", ["src_db", "in_rep", "in_batch"], ["e_db_rep"]),
  ("Land one open copy", "Pipelines write Apache Iceberg tables to object storage, registered in the metastore that Presto, Spark, Db2 and Netezza all share.", ["in_rep", "in_batch", "wx_ice", "wx_obj", "wx_meta", "wx_zones"], ["e_int_ice"]),
  ("Record what ran", "Since March 2026, watsonx.data integration and watsonx.data emit OpenLineage events at run time. watsonx.data intelligence joins them into one lineage graph.", ["in_obs", "di_lin", "wx_presto", "wx_spark"], ["e_int_lin", "e_wxd_lin"], dict(f=["openlineage"])),
  ("Give columns a meaning", "A data steward catalogs the tables. Profiling assigns data classes, and quality rules score each table, so analysts see the score beside the lineage.", ["di_cat", "di_dq", "wx_ice"], ["e_wxd_lin"]),
  ("Show it on the dashboard", "Cognos Analytics queries the gold table through Presto, so the figure on the dashboard is the figure in the governed table. A cached data set is as fresh as its last refresh.", ["wx_gold", "wx_presto", "bi_cog", "pe_bi"], ["e_wxd_bi", "e_bi_people"]),
  ("Answer the auditor", "The analyst starts from the gold table behind the dashboard and walks the graph back to the job run and the source table it read.", ["pe_bi", "wx_gold", "wx_presto", "di_lin", "src_db"], ["e_wxd_people"]),
 ]),
 dict(id="customer360", intro="You will follow customer records from separate systems into one master entity that apps and agents can rely on.", name="Customer 360", q="Which of these three customer IDs is the real customer?", who="Onboarding and CRM teams", steps=[
  ("Load customer records", "Engineers load records from CRM, onboarding and card systems into IBM Master Data Management, the service known as IBM Match 360 before version 2.3.", ["src_crm", "mdm_match"], ["e_crm_mdm"], dict(f=["mdm_name"])),
  ("Profile and map", "MDM generates a data model from each new source. Profiling, automapping and quality workflows run through watsonx.data intelligence, which IBM lists as required for them.", ["mdm_match", "di_cat", "di_dq"], [], dict(f=["mdm_needs"])),
  ("Match into entities", "The matching engine consolidates records into master entities. Stewards review suspect pairs before a merge goes live.", ["mdm_match", "mdm_ent"], []),
  ("Publish the golden record", "A flow lands the entities in the curated zone, and the steward publishes them as a governed data product.", ["mdm_ent", "wx_gold", "di_dph"], ["e_mdm_gold", "e_dph"]),
  ("Mask the identifiers", "Data protection rules mask IDs and account numbers for anyone who does not need them. watsonx.data applies them when a query runs, so more teams can use the data product without seeing raw identifiers.", ["di_dpr", "wx_presto", "wx_gold"], ["e_rules"]),
  ("Serve apps and agents", "Agents and applications call the entity API for one customer instead of choosing between three IDs.", ["mdm_ent", "or_agents", "pe_biz"], ["e_mdm_orch", "e_orch_people"]),
 ]),
 dict(id="fraud", intro="You will follow a card authorization through Kafka and Flink to an agent and the investigator who confirms the hold, then into the lakehouse for history.", name="Real-time fraud", q="Can we flag a suspicious card payment while it is still pending?", who="Fraud operations", steps=[
  ("Capture events", "Card authorizations arrive as events through Kafka Connect. IBM Data Gate for Confluent streams account changes from Db2 for z/OS on IBM Z into Kafka topics on Confluent Platform. Where later steps use a Confluent Cloud service, Cluster Linking mirrors those topics to the cloud cluster.", ["src_evt", "src_z", "cf_conn", "cf_dg", "cf_kafka"], ["e_evt_conn", "e_z_dg", "e_cf1"], dict(f=["datagate", "clink"])),
  ("Enforce data contracts", "Schema Registry keeps the schema for each topic and rejects producers that write data that does not match it.", ["cf_sr", "cf_kafka"], []),
  ("Detect in the stream", "Flink joins the card stream with account context and flags patterns as each event arrives.", ["cf_kafka", "cf_flink"], ["e_cf2"]),
  ("Give agents live state", "The Real-Time Context Engine serves the current risk state to watsonx Orchestrate agents over MCP.", ["cf_flink", "cf_rtce", "or_mcp", "or_agents"], ["e_flink_rtce", "e_rtce_orch"],
   dict(f=["rtce"], sx="Flink keeps the current risk state in OpenSearch or Cassandra in watsonx.data, and watsonx Orchestrate agents read it through MCP tools that you expose.")),
  ("Let a person confirm", "The agent starts a workflow. Rules in Decisions set the action for the score, for example hold the payment, and an investigator confirms or releases the hold as a task, so each blocked payment has a named decision.", ["or_agents", "ba_wf", "ba_dec", "pe_biz"], ["e_orch_ba", "e_ba_people"]),
  ("Analyze history in place", "Tableflow materializes topics as Iceberg tables. watsonx.data 2.4.2 registers them as an external catalog, and Presto or Spark query them with nothing copied.", ["cf_tf", "wx_ext", "wx_presto", "wx_spark"], ["e_cf3", "e_tf_ext", "e_read", "e_read1", "e_read2"],
   dict(f=["tableflow", "wxd_tableflow"], st="Analyze history from your own copy", sn=["cf_tf", "wx_ice", "wx_presto", "wx_spark"],
        sx="The Apache Iceberg Sink Connector on Kafka Connect writes the topics into Iceberg tables in watsonx.data, and Presto or Spark query them there. It is a copy, so schema changes and table maintenance are yours to run.")),
 ]),
    dict(id="blend", name="One source, many paths", who="Data architects", q="One database, several consumers: how many pipelines do we need?",
         intro="You will follow one core database as its changes reach analysts in minutes, a fraud agent in seconds and a rare question in place, and see what keeps those paths consistent.",
         steps=[
  ("Capture the changes once", "IBM Data Replication reads the core database log once. The same changes can land in Iceberg tables and, through the CDC Replication Engine for Kafka, in Kafka topics, so no consumer runs its own extract against the source.", ["src_db", "in_rep"], ["e_db_rep"]),
  ("Minutes: history in the lakehouse", "Replication writes the changes into Iceberg tables in watsonx.data. Reports and models read that history through Presto and Spark.", ["in_rep", "wx_ice", "wx_presto", "pe_bi"], ["e_int_ice", "e_read1", "e_wxd_people"]),
  ("Seconds: the same changes as events", "The same changes, published to Kafka topics, feed Flink. Flink scores each card payment and keeps the current risk state that the fraud agent reads over MCP.", ["cf_kafka", "cf_flink", "cf_rtce", "or_mcp"], ["e_cf2", "e_flink_rtce", "e_rtce_orch"],
   dict(sx="The same changes, published to Kafka topics on Confluent Platform, feed Flink. Flink scores each card payment and keeps the current risk state in OpenSearch or Cassandra in watsonx.data, where the fraud agent reads it through MCP tools.")),
  ("Batch: first load and nightly checks", "DataStage loads the full history once, up to a known log position, and replication carries on from there. A nightly job compares totals from the event path with the lakehouse tables and flags any difference.", ["src_db", "in_batch", "wx_ice"], ["e_db_rep", "e_int_ice"]),
  ("In place: the rare question", "Tables nobody reads every day stay in the source. Presto in watsonx.data queries them in place when someone asks, instead of copying everything.", ["src_db", "wx_presto"], []),
  ("One consumer, several paths", "The fraud agent blends four paths in one answer: live risk state, card history over SQL, the customer from IBM Master Data Management and the card policy from IBM Content Cortex.", ["or_agents", "cf_rtce", "wx_presto", "mdm_ent", "p_cc"], ["e_rtce_orch", "e_orch_wxd", "e_mdm_orch", "e_cc_orch"],
   dict(sx="The fraud agent blends four paths in one answer: live risk state from the serving engine that Flink keeps current, card history over SQL, the customer from IBM Master Data Management and the card policy from IBM Content Cortex.")),
  ("Keep the paths consistent", "Each table has one writer. Schema Registry holds one contract per topic, the same data protection rules should cover SQL and agent tools, and lineage from every pipeline lands in watsonx.data intelligence.", ["cf_sr", "di_dpr", "di_lin", "in_obs"], ["e_rules", "e_int_lin", "e_wxd_lin"]),
         ]),
    dict(id="reports", name="Fresh reports", who="Analytics leads", q="How fresh can a dashboard be, and what does each step cost?",
         intro="You will follow the same figures into a dashboard in hours, in minutes and with no copy, and see why seconds needs another path.",
         steps=[
  ("Start from the decision", "A finance lead opens a dashboard in Cognos Analytics. How old the figures may be decides the path, so settle that before choosing a store.", ["bi_cog", "pe_biz"], ["e_bi_people"]),
  ("Hours: summary tables by batch", "Batch jobs build summary tables in Db2 Warehouse or Netezza on a schedule. Many people can read them at once, and the figures are as old as the last load.", ["in_batch", "dw_db2", "dw_nz", "bi_cog"], ["e_int_dw", "e_dw_bi"]),
  ("Minutes: replicate the changes", "Replication applies source changes to the warehouse tables as they happen. A live query then trails the source by minutes; a cached data set trails it by its last refresh.", ["src_db", "in_rep", "dw_db2", "dw_nz", "bi_cog"], ["e_db_rep", "e_int_dw", "e_dw_bi"]),
  ("No copy: share the Iceberg tables", "The warehouses and watsonx.data can share Iceberg tables through the shared metastore, and Cognos can query the lakehouse through Presto. Data Virtualization queries sources, lakehouse and warehouses in place.", ["wx_ice", "wx_meta", "dw_db2", "dw_nz", "wx_presto", "bi_cog", "dv_virt"], ["e_dw_wxd", "e_wxd_bi", "e_dv_wxd", "e_dv_dw"]),
  ("Seconds is another path", "No warehouse makes data fresher than the pipeline that feeds it. A view that must be seconds old reads the event stream, Kafka topics and Flink, as the Real-time fraud tour shows.", ["cf_kafka", "cf_flink"], ["e_cf2"]),
  ("Plans run on their own clock", "Planning Analytics loads actuals into its cubes on a schedule and writes plans back. Treat it as hourly or daily, and say so on the plan.", ["bi_pa", "dw_db2", "pe_biz"], ["e_dw_bi", "e_bi_people"]),
  ("Keep the figure traceable", "The catalog and the lineage graph cover the warehouse tables too, so a number on a dashboard can be walked back to the table and the job behind it.", ["di_cat", "di_lin", "p_dw"], ["e_dint_dw"]),
         ]),
 dict(id="documents", intro="You will follow a loan contract from Content Cortex to an agent and into a retrieval index, and see where retention has to follow it.", name="Document AI", q="Can an agent read a loan contract without breaking retention rules?", who="Legal and records management", steps=[
  ("Keep content governed", "Contracts live in IBM Content Cortex, generally available since 26 June 2026, under its records, retention and access rules.", ["p_cc"], [], dict(f=["cortex"])),
  ("Let agents act in place", "Content Cortex ships MCP servers, so watsonx Orchestrate agents search, classify or redact documents with repository security enforced on each request.", ["p_cc", "or_mcp", "or_agents"], ["e_cc_orch"], dict(f=["cortex_ai"])),
  ("Prepare for retrieval", "For retrieval across large document sets, Unstructured Data Integration parses documents and populates embeddings in Milvus inside watsonx.data.", ["p_cc", "in_udi", "wx_milvus"], ["e_cc_udi", "e_int_milvus"]),
  ("Trace documents too", "Pipelines that process unstructured data emit OpenLineage events as well, so the lineage graph covers documents along with tables.", ["in_udi", "di_lin", "di_cat"], ["e_int_lin"]),
  ("Keep answers in policy", "Content guardrails block non-compliant answers before they reach the reader, and the watsonx.governance inventory records which model the agent used.", ["or_guard", "gv_guard", "gv_inv"], []),
  ("Align retention", "Content Cortex extends retention, deletion and permissions to the AI-derived data it manages. Embeddings copied into Milvus need their own deletion path when a contract is disposed.", ["p_cc", "wx_milvus"], [], dict(f=["cortex_ai"])),
 ]),
 dict(id="agents", intro="You will follow an agent from the developer's IDE to a production query, and see each control that applies on the way.", name="Governed agents", q="What stops an agent from seeing data its user cannot?", who="CISO and AI platform owners", steps=[
  ("Build with checks", "Developers build agents and MCP tools with IBM Bob. Concert Secure Coder flags vulnerable dependencies and misconfigurations before commit, inside Bob and VS Code.", ["b_bob", "b_sc", "or_agents"], [], dict(f=["secure_coder"])),
  ("Connect through secrets", "Connections reference secrets in HashiCorp Vault instead of stored passwords. On IBM Software Hub an administrator can require secrets for every connection.", ["b_vault", "or_mcp", "p_int", "p_wxd"], [], dict(f=["vault"])),
  ("Ground answers in governed context", "Agents call the watsonx.data intelligence MCP server for definitions, lineage, quality scores and protection rules before they query.", ["di_mcp", "or_mcp"], ["e_dmcp_orch"]),
  ("Query under the same rules", "When an agent queries through watsonx.data under its own governed identity, the masking and row rules apply to it as they do to any user.", ["or_agents", "wx_presto", "di_dpr"], ["e_orch_wxd", "e_rules"]),
  ("Control at run time", "The agentic control plane shows which agents can reach which integrations and data sources. Content guardrails block non-compliant outputs before users see them.", ["or_cp", "or_guard", "pe_biz"], ["e_orch_people"], dict(f=["control_plane"])),
  ("Hand long work to a workflow", "When a request needs approvals or runs for days, the agent starts a workflow. The workflow calls agents back for single steps, applies its rules in Decisions, and puts approvals in people's task lists.", ["or_agents", "ba_wf", "ba_dec", "pe_biz"], ["e_orch_ba", "e_ba_people"]),
  ("Tie activity to risk", "The Orchestrate and watsonx.governance integration, previewed at Think 2026, links agent activity and breaches to the risks, controls and mitigation plans they affect.", ["or_cp", "gv_risk", "gv_eval"], ["e_gov_orch"], dict(f=["gov_orch"])),
 ]),
 dict(id="models", intro="You will follow a model from the OpenShift AI catalog or a third-party provider into the watsonx.governance inventory and on to an agent.", name="Model governance", q="Which model is this agent calling, and who approved it?", who="Model risk management", steps=[
  ("Curate the model catalog", "OpenShift AI administrators decide which catalog models, third-party ones included, data scientists can see. The model registry stores and versions what teams deploy, and vLLM serves it.", ["m_osai"], []),
  ("Register OpenShift AI models", "A pipeline step reports each new model version to the watsonx.governance inventory, where it links to an AI use case.", ["m_osai", "gv_inv"], ["e_models_gov"]),
  ("Register third-party models", "Models hosted on AWS, Azure or elsewhere enter the inventory as external models through the API or Python client.", ["m_3p", "gv_inv"], ["e_models_gov"], dict(f=["external_models"])),
  ("Evaluate and monitor", "Evaluations measure quality, fairness and drift for ML models and generative metrics for prompts. Results land in factsheets, and external models evaluated there join the inventory automatically.", ["gv_eval", "gv_inv", "m_osai", "m_3p"], ["e_models_gov"]),
  ("Define guardrails once", "Guardrail policies live in the governance inventory and get reused across use cases. Orchestrate's content guardrails block non-compliant output at run time.", ["gv_guard", "or_guard"], []),
  ("Wire only approved models", "Make an approved use case in the inventory the condition for connecting a model to an Orchestrate agent.", ["gv_inv", "or_agents", "m_osai", "m_3p"], ["e_models_orch"]),
 ]),
 dict(id="pipeline", intro="You will follow a pipeline change from impact analysis and an agreed spec to its first observed runs, with no credential in the code.", name="Ship a pipeline", q="How does a developer change a pipeline without leaking a credential?", who="Platform and data engineering", steps=[
  ("Check the impact first", "Before changing a pipeline, the developer asks IBM Bob for impact analysis. IBM demonstrates Bob querying lineage in watsonx.data intelligence for this.", ["b_bob", "di_lin", "di_mcp"], [], dict(f=["bob_lineage"])),
  ("Agree the spec", "In spec-driven development the whole team works with Bob, from product owner to operations. They agree the change as a spec in Plan mode before any code is written.", ["b_bob", "pe_biz"], [], dict(f=["bob_modes"])),
  ("Write it with checks", "Bob makes the change in Agent mode. Concert Secure Coder checks code and dependencies before commit and proposes fixes.", ["b_bob", "b_sc"], [], dict(f=["bob_modes", "secure_coder"])),
  ("Reference a secret", "The pipeline's connection points to a Vault secret, so no credential sits in the repository or the job definition.", ["b_vault", "in_batch", "p_int"], []),
  ("Run it where the data lives", "If residency rules require it, the pipeline runs on a remote engine inside the network where the data lives.", ["src_db", "in_remote", "in_batch"], ["e_db_rep"]),
  ("Watch the first runs", "Data observability flags a late or failed run and schema drift. The OpenLineage events put the new run in the lineage graph, and quality rules score the table it wrote.", ["in_obs", "di_lin", "di_dq", "wx_ice"], ["e_int_lin", "e_int_ice"], dict(f=["openlineage"])),
 ]),
]

SOURCES = [
 ("IBM completes acquisition of Confluent, IBM Newsroom, 17 March 2026", "https://newsroom.ibm.com/2026-03-17-ibm-completes-acquisition-of-confluent,-making-real-time-data-the-engine-of-enterprise-ai-and-agents"),
 ("What's new in watsonx.data: Confluent Tableflow integration (2.4.2), IBM Docs", "https://dataplatform.cloud.ibm.com/docs/content/wsj/wx-data/whats_new-wdp.html?context=wxd&audience=wdp"),
 ("IBM Data Gate for Confluent, IBM", "https://www.ibm.com/products/data-gate-for-confluent"),
 ("IBM Data Gate for Confluent: turning Z data into real-time action, IBM announcement", "https://www.ibm.com/new/announcements/ibm-data-gate-for-confluent-turning-z-data-into-real-time-action"),
 ("IBM Data Replication sources and targets, IBM", "https://www.ibm.com/products/data-replication"),
 ("Tableflow in Confluent Cloud, Confluent documentation", "https://docs.confluent.io/cloud/current/topics/tableflow/overview.html"),
 ("Real-Time Context Engine in Confluent Intelligence, Confluent documentation", "https://docs.confluent.io/cloud/current/ai/confluent-intelligence/overview.html"),
 ("watsonx.data integration overview, IBM Docs", "https://www.ibm.com/docs/SSNFH6_5.4.x/svc-welcome/wxd-integ.html"),
 ("watsonx.data integration solution brief, IBM", "https://www.ibm.com/downloads/documents/sa-ar/1379d32d17daea05"),
 ("Unstructured data pipelines into Milvus, IBM", "https://www.ibm.com/new/announcements/building-data-pipelines-that-ingest-preprocess-transform-unstructured-data-enable-rag-use-cases"),
 ("OpenLineage producers in watsonx.data and watsonx.data integration, IBM, March 2026", "https://www.ibm.com/new/announcements/openlineage-for-a-unified-lineage-view-across-structured-and-unstructured-data-to-enable-explainable-ai"),
 ("watsonx.data intelligence product page, IBM", "https://www.ibm.com/products/watsonx-data-intelligence"),
 ("Agentic Data Intelligence and the managed MCP server, IBM Community", "https://community.ibm.com/community/user/blogs/diana-toma/2026/04/23/ibm-introduces-agentic-data-intelligence"),
 ("Masking watsonx.data assets in watsonx.data intelligence, IBM Docs", "https://www.ibm.com/docs/en/DSXDOC/wsj/governance/wkc-wxd-integration.html"),
 ("Data Product Hub and watsonx.data, IBM", "https://www.ibm.com/new/product-blog/data-product-hub-strategy-reusable-data"),
 ("Managing master data with IBM Master Data Management, IBM Docs", "https://www.ibm.com/docs/en/DSXDOC/wsj/mdm/getting-started.html"),
 ("From Match 360 to IBM Master Data Management, IBM Community, February 2026", "https://community.ibm.com/community/user/blogs/lin-alzein/2026/02/06/from-match-360-to-ibm-master-data-management"),
 ("GA of IBM Content Cortex 26.0.0, IBM Community", "https://community.ibm.com/community/user/blogs/marel-osterwald/2026/06/26/ga-of-ibm-content-cortex-2600"),
 ("IBM Content Cortex product page", "https://www.ibm.com/products/content-cortex"),
 ("Governing external models, watsonx.governance, IBM Docs", "https://www.ibm.com/docs/en/DSXDOC/wsj/analyze-data/xgov-external-models.html"),
 ("From AI governance to AI assurance at Think 2026, IBM", "https://www.ibm.com/think/insights/ai-governance-to-assurance-what-we-shared-think-2026"),
 ("watsonx.governance technical touchpoint, March 2026, IBM Community", "https://community.ibm.com/community/user/blogs/rohana-sosa/2026/03/02/watsonxgovernance-technical-touchpoints"),
 ("Model catalog and model registries, Red Hat OpenShift AI docs", "https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.4/html/managing_model_registries/overview-of-model-registries_managing-model-registries"),
 ("Manage and govern model catalog sources, Red Hat OpenShift AI docs", "https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.5/html/manage_and_govern_model_catalog_sources/manage-model-catalog-sources-in-dashboard_manage-govern-model-catalog-sources"),
 ("IBM watsonx.ai with Red Hat OpenShift AI, Red Hat", "https://www.redhat.com/it/blog/ibm-watsonxai-with-red-hat-openshift-ai"),
 ("Introducing the agentic control plane, watsonx Orchestrate, IBM", "https://www.ibm.com/new/announcements/introducing-the-agentic-control-plane"),
 ("Introducing IBM Bob, IBM Newsroom, 28 April 2026", "https://newsroom.ibm.com/2026-04-28-introducing-ibm-bob-ai-development-partner-that-takes-enterprises-from-ai-assisted-coding-to-production-ready-software"),
 ("Bob V2 release announcement", "https://bob.ibm.com/blog/bob-v2-release-announcement"),
 ("watsonx.data intelligence demo library (Bob and lineage), IBM", "https://www.ibm.com/products/watsonx-data-intelligence/demo-library"),
 ("Announcing IBM Concert Secure Coder, IBM", "https://www.ibm.com/new/announcements/announcing-ibm-concert-secure-coder-bringing-security-to-the-moment-code-is-written"),
 ("Managing secrets and vaults, IBM Software Hub 5.4 Docs", "https://www.ibm.com/docs/SSNFH6_5.4.x/hub/admin/vaults.html"),
 ("Requiring secrets for connections, IBM Docs", "https://www.ibm.com/docs/SSQNUZ_4.7.x/cpd/admin/vaults-credentials.html"),
]
