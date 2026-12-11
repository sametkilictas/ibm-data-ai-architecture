"""Whiteboard steps on the full architecture's structure: what each step draws, where its decision pin sits,
the pointers it shows, and the decision guide (why it matters, option comparison, consequences)."""
import copy
import wb_content as C

SRC = dict(C.SRC)
SRC.update({
 "ocp_platforms": ("OpenShift installation overview and supported platforms, Red Hat docs", "https://docs.redhat.com/en/documentation/openshift_container_platform/4.21/html/installation_overview/index"),
 "ocp_disc": ("Installing OpenShift on bare metal, including disconnected networks, Red Hat docs", "https://docs.redhat.com/en/documentation/openshift_container_platform/4.21/html-single/installing_on_bare_metal/index"),
 "ocp_gpu": ("Hardware accelerators on OpenShift, Red Hat docs", "https://docs.redhat.com/en/documentation/openshift_container_platform/4.21/html/hardware_accelerators/index"),
 "ocp_net": ("Network security on OpenShift: network policies and egress rules, Red Hat docs", "https://docs.redhat.com/en/documentation/openshift_container_platform/4.21/html/network_security/index"),
 "rhoai_serve": ("Deploying models on OpenShift AI, including the vLLM runtimes, Red Hat docs", "https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.4/html/deploying_models/deploying_models"),
 "rhoai_rn": ("Red Hat OpenShift AI 3.4 release notes: model catalog, registry, workbenches", "https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.4/pdf/release_notes/Red_Hat_OpenShift_AI_Self-Managed-3.4-Release_notes-en-US.pdf"),
 "hub_rhoai": ("IBM Software Hub services that serve foundation models need OpenShift AI, IBM Docs", "https://www.ibm.com/docs/en/software-hub/5.4.x?topic=software-installing-red-hat-openshift-ai"),
 "hub_storage": ("Storage classes for Software Hub services, IBM Docs", "https://www.ibm.com/docs/en/software-hub/5.4.x?topic=catalog-installing"),
})

INFO2 = {
 "pe_share": ("Consumer", "Other teams, partners and regulators who receive agreed datasets as data products.", "Subscribes to curated data products instead of copies.", SRC["dph"][1]),
 "pe_act": ("Consumer", "Automated reactions to events within seconds: block a payment, open a ticket, reroute a crew.", "Fed by stream processing and live state.", SRC["confluent"][1]),
 "src_legacy": ("Source", "Warehouses, data lakes and other clouds' tables that already hold history.", "Query in place first, then decide what to move.", SRC["wxd_new"][1]),
 "src_partner": ("Source", "Files and APIs from partners, suppliers and open data portals.", "Usually loaded in batch under an agreement.", SRC["wdi"][1]),
 "wx_os": ("Engine in watsonx.data", "OpenSearch for vector and keyword search; Cassandra for fast reads and writes in operational apps.", "Serves retrieval and application workloads from the lakehouse platform.", SRC["wxd"][1]),
 "p_osai": ("Platform", "Red Hat OpenShift AI: model catalog and registry, model serving with vLLM, and workbenches, running on your OpenShift cluster.", "Keeps models and inference inside your environment.", SRC["rhoai_rn"][1]),
 "ai_reg": ("Capability of OpenShift AI", "Model catalog and model registry for curated models and their versions.", "Registered models are added to the watsonx.governance inventory.", SRC["rhoai"][1]),
 "ai_serve": ("Capability of OpenShift AI", "Model serving with the vLLM runtime for KServe, on GPU nodes.", "watsonx Orchestrate agents call these endpoints.", SRC["rhoai_serve"][1]),
 "ai_wb": ("Capability of OpenShift AI", "Workbenches for data scientists to train and tune models, with pipelines.", "Reads curated tables from watsonx.data.", SRC["rhoai_rn"][1]),
 "m_3p": ("Models", "Models hosted by cloud providers or downloaded as open weights.", "Governed in watsonx.governance as external models.", SRC["gov"][1]),
 "p_infra": ("Infrastructure", "Red Hat OpenShift runs the self-managed stack on premises, in public clouds or disconnected.", "One platform to operate, secure and scale every service on the board.", SRC["ocp_platforms"][1]),
 "inf_hub": ("Infrastructure", "IBM Software Hub installs and upgrades the IBM services on OpenShift through operators.", "Services that serve foundation models also need OpenShift AI.", SRC["hub_rhoai"][1]),
 "inf_ocp": ("Infrastructure", "Red Hat OpenShift: the container platform under every self-managed service.", "Runs on bare metal, VMware and public clouds, or disconnected with a mirror registry.", SRC["ocp_platforms"][1]),
 "inf_cpu": ("Infrastructure", "Worker nodes for pipelines, query engines, agents and applications.", "Scale them per workload, not per product.", SRC["ocp_platforms"][1]),
 "inf_gpu": ("Infrastructure", "OpenShift supports NVIDIA, AMD Instinct and Intel Gaudi accelerators; the NVIDIA GPU Operator manages drivers and device plugins.", "Needed where you serve or tune models yourself.", SRC["ocp_gpu"][1]),
 "inf_sto": ("Infrastructure", "Object storage for lakehouse tables, plus file and block storage classes for the services.", "Size for one copy of the data, not one per engine.", SRC["hub_storage"][1]),
 "inf_net": ("Infrastructure", "Network routes, egress rules and single sign-on for every connection on the board.", "Default-deny egress keeps data from leaving unnoticed.", SRC["ocp_net"][1]),
}

# old id -> new id, for industry labels
CMAP = {"c_bi": "pe_bi", "c_ds": "pe_ds", "c_share": "pe_share", "c_agent": "or_agents", "c_app": "pe_biz", "c_act": "pe_act"}
SMAP = {"src_legacy": "src_legacy", "src_partner": "src_partner", "src_apps": "src_crm", "src_core": "src_db", "src_events": "src_evt", "src_docs": "p_cc"}

PEOPLE = ["pe_bi", "pe_ds", "pe_share", "pe_biz", "pe_act", "or_agents"]
NEW = {
 "back-1": dict(draw=["pe_bi", "pe_ds", "pe_share", "pe_biz", "pe_act", "or_agents", "ba_wf", "ba_dec", "e_orch_ba", "e_ba_people"], hl=PEOPLE, pin=(1296, 852),
   co=[("or_agents", "Agents are consumers too. They need tools and permissions, not database access.", "l"), ("pe_bi", "One line per consumer: decision, freshness, access path, sensitivity.", "t")],
   why="Every later choice inherits these answers. The consumer list, with freshness and sensitivity, decides the serving paths, the stores and the integration styles.",
   cmp=(["Consumer", "Typical freshness", "Access path", "Shape of data"], [["Analysts and BI", "hours", "SQL", "aggregates"], ["Data scientists", "hours to days", "Spark, notebooks", "large history"], ["Partners, regulators", "daily or monthly", "data product", "agreed datasets"], ["AI agents", "minutes, live state", "MCP tools", "records, documents, context"], ["Apps and business users", "seconds", "API", "one record"], ["Automated actions", "seconds", "events", "one event"]]),
   then=["Each consumer becomes a row in a consumption contract that later steps read.", "Agents count as consumers: plan their tools and permissions now, not after launch.", "If no consumer needs seconds, you can leave streaming for later."]),
 "back-2": dict(draw=["fresh"], hl=PEOPLE, pin=(1296, 1040),
   co=[("pe_act", "Seconds: only for decisions that act immediately.", "b"), ("pe_bi", "Hours: enough for most reports and models.", "t")],
   why="Freshness is the biggest cost driver on the board. Seconds need always-on streaming; hours need a schedule.",
   cmp=(["Budget", "Integration style", "Runs", "Effort to operate", "Load on the source"], [["Seconds", "event streaming, stream processing", "always on", "highest: schemas, replay, monitoring", "low, events published"], ["Minutes", "change data capture", "always on, light", "medium", "low, reads the log"], ["Hours", "batch ETL or ELT", "on a schedule", "lowest", "during the load window"]]),
   then=["Seconds: plan Schema Registry contracts and a replay policy.", "Minutes: confirm log access on each source database.", "Hours: agree on load windows with each source owner."]),
 "back-3": dict(draw=["wx_presto", "wx_spark", "wx_milvus", "wx_os", "di_dph", "di_mcp", "or_mcp", "cf_rtce", "pe_int", "e_wxd_people", "e_orch_people", "e_share", "e_orch_wxd", "e_dmcp_orch", "e_rtce_orch"],
   hl=["wx_presto", "wx_spark", "di_dph", "di_mcp", "or_mcp", "wx_milvus", "wx_os", "cf_rtce", "pe_int"], pin=(1120, 808),
   co=[("or_mcp", "Agents call tools that apply the same rules as a person in that role.", "l"), ("wx_presto", "Presto serves SQL and can federate to other sources.", "t")],
   why="The serving path sets response time and who enforces access. The wrong path pushes load onto the wrong system.",
   cmp=(["Path", "Response", "Who enforces access", "Best for"], [["SQL through Presto", "seconds per query", "protection rules at query time", "analysts, BI"], ["Data product", "scheduled or on demand", "contract and subscription", "partners, other teams"], ["MCP tools", "per call", "tool permissions and rules", "agents"], ["Search and retrieval", "milliseconds", "index and document access rules", "grounded answers"], ["Live state or API", "milliseconds", "API and tool policies", "apps, automated actions"]]),
   then=["Agents get tools, never credentials.", "Partners get data products, never direct table access.", "Apps never ask the analytical engine for single records."]),
 "back-reports": dict(draw=["bi_cog", "bi_pa", "e_wxd_bi", "e_bi_people"], hl=["bi_cog", "bi_pa", "wx_presto"], pin=(1664, 748),
   co=[("bi_cog", "A live query is as fresh as the store it reads.", "l"), ("bi_pa", "Loaded on a schedule; plans are written back.", "l")],
   why="Reporting is where freshness is promised to people. The store behind a dashboard decides how many can use it and how old its figures are.",
   cmp=(["Reads from", "Freshness", "Many users at once", "Best for"], [["Warehouse summary table", "minutes to hours", "yes", "standard dashboards and reports"], ["Live SQL through Presto", "as fresh as the tables", "some", "exploration, detail on demand"], ["Virtual tables", "as fresh as the source", "few", "data that must not move"], ["Planning cube", "hourly or daily", "yes", "plans, forecasts, what-if"]]),
   then=["Every dashboard states how old its figures are.", "A summary table is built only for a question many people ask.", "Plans state the date of their actuals."]),
 "back-4": dict(draw=["wx_ext", "src_legacy", "dv_virt", "dv_push", "e_legacy_ext", "e_dv_wxd", "e_dv_people"], hl=["wx_ext", "wx_presto", "src_legacy", "dv_virt", "dv_push"], pin=(900, 500),
   co=[("wx_ext", "Zero copy: read Iceberg tables from other catalogs where they are.", "r"), ("src_legacy", "Query existing platforms in place before building pipelines.", "r")],
   why="Moving data costs pipelines, storage and governance. Leaving it in place costs query speed and load on the source.",
   cmp=(["Approach", "Data moved", "Query speed", "Load on the source", "Choose when"], [["Query in place", "none", "as fast as the slowest source", "every query", "exploring, low volume, must stay put"], ["Zero copy", "none", "fast, open tables", "none", "already in Iceberg elsewhere"], ["Bring it in", "once per change", "fast, tuned", "once per change", "repeated heavy joins, history"]]),
   then=["A federated query that runs every day is a candidate to replicate.", "Zero copy depends on the other catalog staying available and governed.", "Bringing data in adds lineage and quality checks to run."]),
 "back-5": dict(draw=["wx_ice", "wx_obj", "wx_db2", "wx_meta", "cf_kafka", "mdm_ent", "p_cc", "dw_db2", "dw_nz", "e_read", "e_read1", "e_read2", "e_read3", "e_mdm_orch", "e_dw_wxd", "e_dw_bi", "e_dv_dw"],
   hl=["wx_ice", "wx_obj", "wx_db2", "wx_os", "wx_milvus", "cf_kafka", "mdm_ent", "p_cc", "dw_db2", "dw_nz"], pin=(1296, 290),
   co=[("wx_ice", "One copy in Apache Iceberg. Every engine reads it.", "l"), ("mdm_ent", "One trusted record per customer, patient or asset.", "t")],
   why="The store decides which reads are cheap. One store for everything makes some workloads slow and others expensive.",
   cmp=(["Store", "Cheap to read", "Written by", "IBM option"], [["Lakehouse tables", "large scans, many engines", "batches, appends", "watsonx.data, Iceberg"], ["Warehouse engines", "many concurrent BI queries", "batches", "Db2, Netezza on Iceberg"], ["Operational", "single records", "many small writes", "Db2, Cassandra"], ["Event log", "ordered replay", "appends", "Kafka"], ["Vector and search", "similarity, keywords", "rebuilt from sources", "Milvus, OpenSearch"], ["Content", "documents with rights", "versions", "Content Cortex"], ["Master data", "one entity", "matching", "IBM MDM"]]),
   then=["Every derived store needs lineage back to its source of truth.", "Vector indexes must keep the documents' access rules.", "One Iceberg copy means one place to secure and govern."]),
 "back-6": dict(draw=["wx_zones", "wx_gold", "e_zones", "e_mdm_gold", "mdm_match"], hl=["wx_zones", "wx_gold", "mdm_match", "mdm_ent"], pin=(1290, 664),
   co=[("wx_zones", "Raw as landed; refined with types, master IDs and quality rules.", "l"), ("wx_gold", "Curated tables become data products with owners.", "l")],
   why="Layers turn a data quality problem into something you can locate and fix.",
   cmp=(["Layer", "Who reads it", "Rules applied", "Kept for"], [["Raw", "engineers only", "none, as landed", "replay and audit"], ["Refined", "engineers, data scientists", "types, duplicates, master IDs, quality", "reuse"], ["Curated", "everyone, agents, partners", "business logic, masking, contracts", "decisions"]]),
   then=["Fields that may not land unmasked push those sources to ETL.", "Curated tables need an owner and a contract before they become data products."]),
 "back-7": dict(draw=["in_rep", "in_batch", "in_stream", "in_udi", "in_obs", "in_remote", "cf_conn", "cf_flink", "cf_tf", "cf_dg", "cf_sr", "e_int_ice", "e_int_milvus", "e_cf1", "e_cf2", "e_cf3", "e_flink_rtce", "e_tf_ext", "e_int_dw"],
   hl=["in_rep", "in_batch", "in_stream", "in_udi", "cf_conn", "cf_flink", "cf_dg", "in_remote"], pin=(786, 290),
   co=[("in_rep", "One source, several paths: changes captured once feed Iceberg tables in minutes and Kafka in seconds.", "b"), ("in_remote", "Remote engines run pipelines next to the data.", "t"), ("cf_sr", "Schema Registry enforces event contracts.", "b")],
   why="The integration style decides freshness, load on the source and what breaks when a schema changes.",
   cmp=(["Style", "Freshness", "Load on the source", "Breaks when", "IBM product"], [["Batch ETL or ELT", "hours", "load window", "volumes spike", "DataStage"], ["Replicate changes", "minutes", "low, reads the log", "log access changes", "Data Replication, Data Gate"], ["Stream events", "seconds", "none, events published", "schemas drift", "StreamSets, Kafka Connect"], ["Prepare documents", "hours", "file reads", "formats change", "Unstructured Data Integration"]]),
   then=["Write one row per flow in the flow sheet: source, consumer, pattern, freshness and owner.", "Capture each source once and fan out, so no consumer runs its own extract.", "Give every table one writer, and keep one contract and one set of rules across all paths.", "Run every style from one control plane, so observability and lineage cover all of them.", "Use remote engines when data may not leave its location."]),
 "back-8": dict(draw=["src_db", "src_evt", "src_z", "src_crm", "src_partner", "e_db_rep", "e_cc_udi", "e_evt_conn", "e_z_dg", "e_crm_mdm"],
   hl=["src_db", "src_evt", "src_z", "src_crm", "src_partner", "src_legacy", "p_cc"], pin=(176, 300),
   co=[("src_z", "Db2 for z/OS changes stream to Kafka through Data Gate for Confluent.", "r"), ("src_crm", "Name an owner before you integrate.", "r")],
   why="Sources set the limits: what can change, how sensitive it is and where it may go.",
   cmp=(["Question", "Why it matters"], [["Who owns it?", "someone must fix bad data and approve access"], ["How does it change?", "sets replication, streaming or batch"], ["How sensitive is it?", "sets masking and where it may land"], ["May it leave its location?", "sets self-managed, remote engines or SaaS"]]),
   then=["Sources with no owner wait.", "Sensitivity and location rules travel with the data to every layer above."]),
 "trust-1": dict(draw=["di_cat", "di_dq", "di_lin", "di_dpr", "e_int_lin", "e_wxd_lin", "e_rules", "e_dph", "e_dint_dw", "e_rules_dv"],
   hl=["di_cat", "di_dq", "di_lin", "di_mcp", "di_dpr", "di_dph"], pin=(1296, 42),
   co=[("di_dpr", "Rules defined once, enforced when watsonx.data is queried.", "b"), ("di_lin", "Lineage arrives from pipelines and engines through OpenLineage.", "b")],
   why="Without shared meaning and lineage, every consumer re-checks the data, and trust breaks at the first wrong number.",
   cmp=(["Capability", "Answers the question", "Where it runs"], [["Catalog and glossary", "what is this, and who owns it?", "watsonx.data intelligence"], ["Data quality", "can I trust it today?", "watsonx.data intelligence"], ["Lineage", "where did it come from?", "OpenLineage from pipelines and engines"], ["Protection rules", "who may see which columns?", "enforced in watsonx.data"], ["Data products", "how do I get it?", "Data Product Hub"]]),
   then=["Automate enrichment and lineage capture; catalogs filled by hand go stale.", "Define each rule once; every engine and agent inherits it."]),
 "trust-2": dict(draw=["b_vault", "b_sc", "b_guard"], hl=["b_vault", "b_sc", "b_guard", "di_dpr", "in_remote", "inf_net"], pin=(1296, 1142),
   co=[("b_vault", "Short-lived credentials for every pipeline and agent.", "t"), ("b_sc", "Exposed credentials flagged before commit.", "t")],
   why="Every arrow on the board is an attack path: a credential, a network route and code someone wrote.",
   cmp=(["Layer", "Control", "Product"], [["Credentials", "short-lived, per pipeline and agent", "HashiCorp Vault"], ["Data", "masking and row filters at query time", "watsonx.data intelligence"], ["Network", "egress denied by default", "watsonx.data on IBM Cloud"], ["Code", "scanned before commit", "Concert Secure Coder, IBM Bob"]]),
   then=["Move off shared passwords before the first production pipeline.", "Give agents the same identity and audit trail as people."]),
 "trust-3": dict(draw=["gv_inv", "gv_eval", "gv_guard", "gv_risk", "ai_reg", "ai_serve", "ai_wb", "m_3p", "or_cp", "or_guard", "e_models_gov", "e_models_orch", "e_gov_orch", "e_cc_orch"],
   hl=["gv_inv", "gv_eval", "ai_reg", "ai_serve", "ai_wb", "m_3p", "or_cp", "or_guard"], pin=(370, 852),
   co=[("ai_serve", "Serve models in your own cluster with vLLM on GPU nodes.", "t"), ("gv_inv", "Every model and agent registered with an owner and a risk rating.", "r")],
   why="Models and agents turn data into decisions. They need the same ownership, evaluation and audit as the data they use.",
   cmp=(["Choice", "Choose when", "Governed in"], [["Serve on OpenShift AI", "data or models must stay in your environment", "watsonx.governance inventory"], ["Third-party models", "a managed service is allowed for the data class", "watsonx.governance, as external models"], ["Agents in Orchestrate", "agents act for people", "agentic control plane, guardrails"]]),
   then=["Register a model before its first user, with an owner and a risk rating.", "Evaluate it on the curated data it will actually see.", "In-country designs serve models on GPU nodes in the country."]),
 "trust-4": dict(draw=["b_bob"], hl=["b_bob", "b_sc", "in_batch", "in_rep", "in_stream"], pin=(884, 1182),
   co=[("b_bob", "Plans, writes and reviews pipeline code. People approve it.", "t")],
   why="Delivery speed is limited by how fast safe code ships. AI helps only if every change still passes the checks.",
   cmp=(["Task", "Drafted by", "Approved by"], [["Pipeline from a description", "watsonx.data integration", "data engineer"], ["Code, SQL and tests", "IBM Bob", "reviewer"], ["Legacy job documentation", "IBM Bob", "owner of the job"], ["Security findings and fixes", "Concert Secure Coder", "developer"]]),
   then=["Keep AI-written pipelines in the same repository and review flow.", "Never paste production data into prompts."]),
 "trust-5": dict(draw=["inf_hub", "inf_ocp", "inf_cpu", "inf_gpu", "inf_sto", "inf_net"], hl=["inf_hub", "inf_ocp", "inf_cpu", "inf_gpu", "inf_sto", "inf_net"], pin=(1330, 1372),
   co=[("inf_hub", "Software Hub installs and upgrades the IBM services.", "t"), ("inf_gpu", "GPU nodes serve the models from OpenShift AI.", "t")],
   why="Where each piece runs decides residency, cost and who operates it.",
   cmp=(["Option", "Operated by", "Data stays in", "Choose when"], [["SaaS on IBM Cloud or AWS", "IBM", "the provider's region", "speed matters and the data class allows it"], ["Self-managed on OpenShift", "you", "your data center or cloud account", "control or sovereignty"], ["Bring your own cloud", "IBM, in your account", "your cloud account", "managed operations with residency"], ["Disconnected", "you", "a sealed site", "no internet allowed"]]),
   then=["GPU nodes are needed only where you serve or tune models yourself.", "Size storage for one copy of the data, not one per engine.", "Check managed services such as Tableflow against each data class."]),
}
EXTRA_SRC = {"trust-3": ["rhoai_serve", "rhoai_rn"], "trust-5": ["ocp_platforms", "ocp_disc", "ocp_gpu", "ocp_net", "hub_rhoai"]}

STEPS = []
for s in C.STEPS:
    n = copy.deepcopy(s); n.update(NEW[s["id"]]); n["src"] = s["src"] + EXTRA_SRC.get(s["id"], [])
    STEPS.append(n)
# OpenShift AI and infrastructure in the step text
for s in STEPS:
    if s["id"] == "trust-3":
        s["title"] = "Choose, serve and govern the models"
        s["plain"] = "AI is another consumer, with higher stakes. Decide where each model runs, register every model and agent before it reaches people, evaluate it on the data it will see, and watch it in production."
        s["opts"] = [("Red Hat OpenShift AI", "Catalog and registry for your models, serving with vLLM on GPU nodes, and workbenches to train and tune.", [C.P("Serving with vLLM", "rhoai_serve"), C.P("Registry", "rhoai")]),
                     ("Third-party models", "Cloud-hosted or open-weight models, registered as external models.", [C.P("External models", "gov")]),
                     ("Inventory and evaluation", "Every model and agent with its owner, purpose and risk.", [C.P("watsonx.governance", "gov")]),
                     ("Run-time control", "Agents managed from one control plane with policies and guardrails.", [C.P("watsonx Orchestrate", "orch")])]
        s["detail"] = s["detail"] + ["IBM Software Hub services that serve foundation models need Red Hat OpenShift AI to start and serve them."]
        s["src"] = s["src"] + ["hub_rhoai"]
    if s["id"] == "trust-5":
        s["title"] = "Run it on one platform, where it must run"
        s["plain"] = "Underneath the board sits Red Hat OpenShift. IBM Software Hub installs the IBM services on it, GPU nodes serve the models, and storage holds one copy of the data. Decide location per data class: SaaS for speed, self-managed for control, remote engines where data must stay."
        s["opts"] = [("Self-managed on OpenShift", "IBM Software Hub installs and upgrades the services; runs on bare metal, VMware or public clouds.", [C.P("Supported platforms", "ocp_platforms")]),
                     ("Disconnected", "Install from a mirror registry where the site has no internet access.", [C.P("Disconnected installs", "ocp_disc"), C.P("Private container registry", "airgap")]),
                     ("GPU nodes", "NVIDIA, AMD Instinct or Intel Gaudi accelerators for model serving.", [C.P("Hardware accelerators", "ocp_gpu")]),
                     ("SaaS or bring your own cloud", "watsonx services on IBM Cloud and AWS, or managed in your own cloud account.", [C.P("Deployment options", "wdi_deploy"), C.P("watsonx.data", "wxd")])]

def remap_ex(ex): return ex
INDUSTRIES = []
WALK = {
 "cross": [["src_db", "in_rep"], ["in_rep", "wx_ice", "wx_zones"], ["src_crm", "mdm_match", "mdm_ent"], ["wx_gold", "di_dph", "pe_share"], ["di_mcp", "or_mcp", "or_agents", "pe_biz"], ["wx_gold", "dw_db2", "bi_cog", "di_lin", "pe_biz"], ["src_crm", "dv_virt", "dv_push", "pe_bi"]],
 "banking": [["src_evt", "cf_conn"], ["cf_conn", "cf_kafka", "cf_flink"], ["cf_flink", "cf_rtce", "pe_act"], ["cf_rtce", "or_mcp", "or_agents"], ["or_agents", "ba_wf", "ba_dec", "pe_biz"], ["cf_flink", "cf_tf", "wx_ext", "wx_zones", "wx_gold"], ["wx_gold", "dw_db2", "bi_cog", "wx_spark", "pe_ds"]],
 "telecom": [["src_evt", "cf_conn"], ["cf_conn", "cf_kafka", "cf_flink"], ["cf_flink", "cf_rtce", "pe_act"], ["cf_rtce", "or_mcp", "or_agents", "pe_biz"], ["src_crm", "mdm_match", "mdm_ent"], ["wx_gold", "wx_presto", "bi_cog", "wx_spark", "pe_ds"], ["dw_nz", "bi_pa", "pe_biz"]],
 "airport": [["src_evt", "cf_conn"], ["cf_kafka", "cf_flink"], ["cf_flink", "cf_rtce", "pe_biz"], ["p_cc", "or_mcp", "or_agents", "ba_wf", "pe_biz"], ["cf_tf", "wx_ext", "wx_gold"], ["wx_gold", "di_dph", "pe_share"], ["wx_gold", "wx_presto", "bi_cog", "pe_bi"]],
 "government": [["src_db", "in_rep"], ["in_rep", "wx_ice", "wx_zones"], ["mdm_match", "mdm_ent", "wx_gold"], ["src_legacy", "dv_virt", "dv_push", "pe_biz"], ["p_cc", "in_udi", "wx_milvus"], ["wx_milvus", "or_mcp", "or_agents", "ba_wf", "ba_dec"], ["wx_gold", "di_dph", "pe_share"]],
 "energy": [["src_evt", "cf_conn"], ["cf_kafka", "cf_flink"], ["cf_flink", "cf_rtce", "pe_act"], ["mdm_ent", "or_agents", "pe_biz"], ["cf_tf", "wx_ext", "wx_zones", "wx_gold"], ["wx_gold", "wx_spark", "pe_ds", "dw_db2", "bi_cog", "bi_pa"]],
 "health": [["src_evt", "in_stream"], ["in_stream", "wx_ice", "wx_zones"], ["src_crm", "mdm_match", "mdm_ent"], ["wx_gold", "wx_presto", "bi_cog", "pe_bi"], ["p_cc", "or_mcp", "or_agents", "ai_serve"], ["wx_gold", "di_dph", "pe_share"], ["src_legacy", "dv_virt", "dv_push", "pe_biz"]],
}
for I in C.INDUSTRIES:
    n = copy.deepcopy(I)
    n["c"] = {CMAP[k]: v for k, v in I["c"].items()}
    n["s"] = {SMAP[k]: v for k, v in I["s"].items()}
    n["walk"] = [(t, x, WALK[I["id"]][i]) for i, (t, x, p) in enumerate(I["walk"])]
    INDUSTRIES.append(n)

LIT = {
 "start-small": ["pe_bi", "or_agents", "wx_presto", "or_mcp", "di_mcp", "wx_ext", "src_legacy", "in_rep", "in_batch", "wx_ice", "wx_obj", "wx_zones", "wx_gold", "di_cat", "di_dpr", "b_vault", "src_db", "src_crm"],
 "start-big": None,
 "modernize": ["src_legacy", "src_db", "dv_virt", "dw_db2", "dw_nz", "bi_cog", "wx_db2", "wx_ext", "wx_ice", "wx_obj", "wx_zones", "wx_gold", "in_batch", "in_rep", "wx_presto", "wx_spark", "pe_bi", "di_cat", "di_lin", "b_bob"],
 "sovereign": ["inf_hub", "inf_ocp", "inf_cpu", "inf_gpu", "inf_sto", "inf_net", "b_vault", "gv_inv", "gv_eval", "ai_reg", "ai_serve", "ai_wb", "di_dpr", "in_remote", "in_rep", "in_batch", "in_stream", "wx_ice", "wx_zones", "wx_gold", "or_mcp", "or_agents", "p_cc"],
}
JOURNEYS = []
for j in C.JOURNEYS:
    n = copy.deepcopy(j); n["lit"] = LIT[j["id"]]
    if j["id"] == "sovereign":
        n["phases"][2] = (n["phases"][2][0], ["Serve models with Red Hat OpenShift AI on GPU nodes in the country, and register them in watsonx.governance.", n["phases"][2][1][1]])
        n["src"] = n["src"] + ["ocp_disc", "ocp_gpu", "rhoai_serve"]
    JOURNEYS.append(n)
PATTERNS, REPOS = C.PATTERNS, C.REPOS


def used_sources():
    """(title, url) for every page the board, its tables and its decision guides cite, without repeats. The facts page lists them."""
    import wb2_model as M
    used = []
    for s in STEPS: used += s["src"]
    for j in JOURNEYS: used += j["src"]
    for row in PATTERNS: used += [k for _, k in row[4]]
    for row in REPOS: used += [k for _, k in row[3]]
    for row in BLENDS: used += [k for _, k in row[4]]
    out = [SRC[k] for k in dict.fromkeys(used)]
    seen = {u for _, u in out}
    info = {k: v for k, v in M.A.INFO.items() if k in M.N}
    info.update(INFO2)
    for v in info.values():
        if v[3] and v[3] not in seen:
            t = next((a_t for a_t, a_u in M.A.SOURCES if a_u == v[3]), None) or next((t for t, u in SRC.values() if u == v[3]), None)
            if t: out.append((t, v[3])); seen.add(v[3])
    return out


# Common blends: one source or one consumer often needs several patterns at once.
BLENDS = [
    ("Snapshot, then changes", "Load the full table once in batch, then keep it current from the change log.", "Any new database source with years of history.",
     "Gaps or duplicates at the hand-over. Record the log position the snapshot matches and start replication from it.", [["DataStage", "wdi_doc"], ["IBM Data Replication", "dr"]]),
    ("Capture once, fan out", "One change capture per source, published to Kafka and read by every consumer that needs it.", "Several consumers need the same changes at different speeds.",
     "Consumers reading the events differently. Keep one schema per topic and version it.", [["IBM Data Replication to Kafka", "drkafka"], ["IBM Confluent", "confluent"]]),
    ("Stream and keep history", "The same topic serves live consumers in seconds and lands as Iceberg tables for history.", "Decisions need the current state and the record of what came before.",
     "Two copies drifting apart. Build the history table from the topic, never from a second extract.", [["Tableflow (cloud)", "tableflow"], ["watsonx.data", "wxd"]]),
    ("Copy what is used, query the rest in place", "Replicate the tables read every day and leave the rest in the source, queried with Presto when needed.", "Large sources where only a few tables are busy.",
     "Federated queries loading the source at peak hours. Watch query patterns and promote busy tables to replication.", [["watsonx.data", "wxd"], ["IBM Data Replication", "dr"]]),
    ("Entity plus facts", "Join the master record from master data management with transactions from the lakehouse, on the same entity ID.", "Customer, supplier or asset views for people and agents.",
     "Facts keyed by source IDs that never get mapped to the master ID.", [["IBM Master Data Management", "mdm"], ["watsonx.data", "wxd"]]),
    ("Documents, passages and tables in one answer", "Agents read a document, retrieve passages by meaning and check figures in tables for the same answer.", "Answers that quote policies or contracts and numbers together.",
     "Documents served without the access rules that protect the tables. Apply permissions when passages are retrieved.", [["IBM Content Cortex", "cc"], ["Milvus", "milvus"], ["watsonx.data intelligence", "wdi"]]),
]
BLEND_RULES = [
    "One writer per table: a replication pipeline and a batch job never write the same Iceberg table.",
    "One contract per stream or table, with the same keys, so live state and history join.",
    "The same data protection rules on every path, including agent tools and live-state stores, not only SQL.",
    "A scheduled reconciliation between paths that should agree, such as stream totals and lakehouse totals.",
    "Lineage from every pipeline into watsonx.data intelligence, so an auditor sees each route.",
]

# Which board parts each option stands for, so recorded decisions can redraw the board.
DMAP = {
    "back-1": {"Analysts and BI": ["pe_bi"], "Data scientists": ["pe_ds"], "Partners and regulators": ["pe_share"], "AI agents": ["or_agents"],
               "Applications": ["pe_biz", "pe_int"], "Automated actions": ["pe_act"]},
    "back-2": {"Seconds": ["cf_conn", "cf_kafka", "cf_flink"], "Minutes": ["in_rep", "cf_dg"], "Hours or daily": ["in_batch"]},
    "back-3": {"SQL for analytics": ["wx_presto", "wx_spark"], "Data products": ["di_dph"], "Agent tools over MCP": ["or_mcp", "di_mcp"],
               "Search and retrieval": ["wx_milvus", "wx_os"], "APIs and live state": ["cf_rtce", "pe_int"]},
    "back-reports": {"Warehouse summary tables": ["dw_db2", "dw_nz"], "Live SQL on the lakehouse": ["bi_cog", "wx_presto"], "Virtual tables": ["dv_virt"], "Planning cubes": ["bi_pa"]},
    "back-4": {"Query in place": ["src_legacy", "dv_virt", "dv_push"], "Bring it in": ["in_rep", "in_batch"], "Read with zero copy": ["wx_ext"]},
    "back-5": {"Lakehouse tables": ["wx_ice", "wx_obj", "wx_meta"], "Warehouse": ["wx_db2", "dw_db2", "dw_nz"], "Operational store": ["wx_os"], "Event log": ["cf_kafka"],
               "Vector and search": ["wx_milvus", "wx_os"], "Content repository": ["p_cc"], "Master data": ["mdm_match", "mdm_ent"]},
    "back-6": {"Raw": ["wx_zones"], "Refined": ["wx_zones", "mdm_match"], "Curated": ["wx_gold", "di_dph"]},
    "back-7": {"Batch ETL and ELT": ["in_batch"], "Replicate changes": ["in_rep", "cf_dg"], "Stream events": ["in_stream", "cf_conn", "cf_flink"],
               "Prepare documents": ["in_udi"]},
    "back-8": {"Existing platforms": ["src_legacy"], "Partner and open data": ["src_partner"], "Business apps": ["src_crm"], "Core systems": ["src_db", "src_z"],
               "Events and devices": ["src_evt"], "Documents": ["p_cc"]},
    "trust-1": {"Catalog and meaning": ["di_cat"], "Quality": ["di_dq"], "Lineage": ["di_lin"], "Protection at use": ["di_dpr"]},
    "trust-2": {"Secrets": ["b_vault"], "Data protection": ["di_dpr", "b_guard"], "Network": ["inf_net"], "Code": ["b_sc"]},
    "trust-3": {"Red Hat OpenShift AI": ["ai_reg", "ai_serve", "ai_wb"], "Third-party models": ["m_3p"], "Inventory and evaluation": ["gv_inv", "gv_eval", "gv_risk"],
                "Run-time control": ["or_cp", "or_guard", "gv_guard"]},
    "trust-4": {"IBM Bob": ["b_bob"], "Agentic pipelines": ["in_obs"], "Secure Coder": ["b_sc"]},
    "trust-5": {"Self-managed on OpenShift": ["inf_hub", "inf_ocp", "inf_cpu", "inf_sto"], "Disconnected": ["inf_net"], "GPU nodes": ["inf_gpu"],
                "SaaS or bring your own cloud": []},
}
