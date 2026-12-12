"""End-to-end journeys: one longer tour per industry that crosses most of the map.

A journey has four acts of two steps each. It uses only parts and connections the model already has, and the
regulation points repeat what the industry's shorter tours and rule cards already state. The page lists a journey
first among an industry's use cases and shows the act beside the step number.
"""

ACTS = ["Capture", "Trust", "Decide and act", "Prove and learn"]


def J(id, name, q, who, intro, acts):
    assert len(acts) == len(ACTS), id
    steps, marks = [], []
    for title, group in zip(ACTS, acts):
        marks.append({"n": title, "at": len(steps)})
        steps += group
    return dict(id=id, name=name, q=q, who=who, intro=intro, steps=steps, acts=marks)


JOURNEYS = {}

JOURNEYS["banking"] = J("banke2e", "Application to audit",
 "Can the bank show every step of a loan decision, from application to audit?",
 "Retail lending, credit risk and internal audit",
 "You will follow one loan application from the documents and core records, through the customer match, the model and the credit officer, to the report a supervisor reads.", [
 [("Take in the application", "The applicant's documents land in IBM Content Cortex under its retention and access rules. Account history arrives from core banking through IBM Data Replication, and from the IBM Z core through IBM Data Gate into Kafka topics.",
   ["p_cc", "src_db", "in_rep", "src_z", "cf_dg", "cf_kafka"], ["e_db_rep", "e_z_dg"]),
  ("Land it once", "Pipelines write the history as Iceberg tables in watsonx.data and record lineage for each run. Unstructured Data Integration turns approved documents into embeddings in Milvus, with lineage back to each file.",
   ["in_rep", "wx_ice", "in_udi", "wx_milvus", "di_lin"], ["e_int_ice", "e_cc_udi", "e_int_milvus", "e_int_lin"])],
 [("Know the customer", "IBM Master Data Management matches the applicant against existing customers, so exposure is counted for one person across accounts. Stewards review uncertain matches.",
   ["src_crm", "mdm_match", "mdm_ent", "wx_gold"], ["e_crm_mdm", "e_mdm_gold"]),
  ("Agree the definitions and the rules", "The catalog holds the bank's definitions of income and exposure with their quality scores. Data protection rules mask account numbers for anyone outside the case, and watsonx.data applies them when a query runs.",
   ["di_cat", "di_dq", "di_dpr", "wx_presto"], ["e_rules", "e_wxd_lin"])],
 [("Recommend with a registered model", "A watsonx Orchestrate agent reads the file over MCP, calls the master entity and queries watsonx.data under its own identity. It calls a scoring model on OpenShift AI that sits in the watsonx.governance inventory with its purpose and risk rating.",
   ["or_agents", "or_mcp", "p_cc", "mdm_ent", "m_osai", "gv_inv"], ["e_cc_orch", "e_mdm_orch", "e_orch_wxd", "e_models_orch"]),
  ("Let a person decide", "Content guardrails block non-compliant wording. The agent starts a workflow, lending policy runs as rules in Decisions, and a credit officer approves or rejects the recommendation as a task, the human oversight CBUAE guidance expects.",
   ["or_guard", "or_agents", "ba_wf", "ba_dec", "pe_biz"], ["e_orch_ba", "e_ba_people"])],
 [("Report the portfolio", "Cognos Analytics reads the curated tables through Presto, so risk and regulatory reports use the same figures the decision used.",
   ["wx_gold", "wx_presto", "bi_cog", "pe_bi"], ["e_wxd_bi", "e_bi_people"]),
  ("Answer the supervisor", "For any case the bank can show the lineage of each figure, the model version in the inventory with its evaluations, and the officer's decision. It can promptly suspend the model if it malfunctions, as CBUAE guidance expects.",
   ["di_lin", "gv_inv", "gv_eval", "gv_risk"], ["e_wxd_lin", "e_models_gov"])],
 ])

JOURNEYS["telecom"] = J("tele2e", "Fault to follow-up",
 "A cell site degrades. Can we tell the right customers before they call, and learn from it after?",
 "Network operations, customer care and customer experience",
 "You will follow a network fault from the first events, through the subscribers it affects and the care agents who answer, to the review and the customers at risk of leaving.", [
 [("Stream the telemetry", "Probes and network elements send events into Kafka through Kafka Connect, and Schema Registry keeps each feed's format stable.",
   ["src_evt", "cf_conn", "cf_kafka", "cf_sr"], ["e_evt_conn", "e_cf1"]),
  ("Detect the degradation", "Flink correlates alarms and dropped sessions across cells and flags a degradation as it builds. Tableflow keeps the same events as Iceberg tables.",
   ["cf_kafka", "cf_flink", "cf_tf"], ["e_cf2", "e_cf3"])],
 [("Find the subscribers", "Flink's result names the affected cells and sessions. Master entities link each line to one subscriber and household, so care sees customers instead of SIM numbers.",
   ["src_crm", "mdm_match", "mdm_ent"], ["e_crm_mdm"]),
  ("Protect subscriber information", "TDRA's Consumer Protection Regulations count call records and usage details as subscriber information. Data protection rules mask identifiers outside care and fraud teams, and watsonx.data applies them on each query.",
   ["di_cat", "di_dpr", "wx_presto"], ["e_rules"])],
 [("Brief care before the calls", "The Real-Time Context Engine gives care agents in watsonx Orchestrate the live outage state over MCP, and the agent calls the entity API for the caller's whole relationship.",
   ["cf_rtce", "or_mcp", "or_agents", "mdm_ent", "pe_biz"], ["e_flink_rtce", "e_rtce_orch", "e_mdm_orch", "e_orch_people"]),
  ("Notify and make it right", "The agent starts a workflow for a proactive notice. Rules in Decisions set what each customer is offered, for example a service credit, and a care lead approves the message before it goes out.",
   ["or_agents", "or_guard", "ba_wf", "ba_dec", "pe_biz"], ["e_orch_ba", "e_ba_people"])],
 [("Review the incident", "watsonx.data reads the Tableflow tables in place with Spark and Presto, and Cognos Analytics shows the incident to network operations without a separate export.",
   ["cf_tf", "wx_ext", "wx_presto", "wx_spark", "bi_cog", "pe_bi"], ["e_tf_ext", "e_read", "e_wxd_bi", "e_bi_people"]),
  ("Watch who might leave", "A churn model trained on usage history scores the affected customers. It is versioned in OpenShift AI and evaluated in watsonx.governance for fairness and drift before any retention offer.",
   ["wx_spark", "pe_ds", "m_osai", "gv_inv", "gv_eval"], ["e_read2", "e_wxd_people", "e_models_gov"])],
 ])

JOURNEYS["airport"] = J("aire2e", "A fog morning",
 "Fog closes in at dawn. Can the airport recover the day and explain every change?",
 "Airport operations center, terminal planning and the duty manager",
 "You will follow a fog delay from the first late arrivals, through the stand plan, the procedures and the duty manager's approval, to the security lanes and the review of the day.", [
 [("Stream the milestones", "A-CDM milestones, bag scans and queue sensors arrive through Kafka Connect into Kafka topics.",
   ["src_evt", "cf_conn", "cf_kafka"], ["e_evt_conn", "e_cf1"]),
  ("Keep the schedule and the history", "Pipelines land schedules from the operations database as Iceberg tables, with lineage recorded for each run. Tableflow keeps the events as tables beside them.",
   ["src_db", "in_batch", "wx_ice", "cf_tf", "wx_ext", "di_lin"], ["e_db_rep", "e_int_ice", "e_cf3", "e_tf_ext", "e_int_lin"])],
 [("See the knock-on effects", "Flink joins delayed arrivals with the stand plan and connection times and flags conflicts as they form.",
   ["cf_kafka", "cf_flink", "cf_rtce"], ["e_cf2", "e_flink_rtce"]),
  ("Govern the procedures", "The stand allocation SOP and incident reports live in IBM Content Cortex under its retention and access rules. Data protection rules keep passenger data masked for operations staff.",
   ["p_cc", "di_dpr", "wx_presto"], ["e_rules"])],
 [("Propose the recovery", "An Orchestrate agent reads the live state over MCP and the SOP from Content Cortex, then proposes stand and gate changes. Content guardrails block answers that cite restricted material.",
   ["cf_rtce", "or_mcp", "or_agents", "p_cc", "or_guard"], ["e_rtce_orch", "e_cc_orch"]),
  ("Approve the changes", "The proposal becomes a workflow task. Allocation rules run in Decisions, and the duty manager approves or changes the plan before it goes to the stands.",
   ["or_agents", "ba_wf", "ba_dec", "pe_biz"], ["e_orch_ba", "e_ba_people"])],
 [("Re-plan the lanes", "The passenger-flow forecast, registered in the watsonx.governance inventory, runs again on the new arrival times. Planners adjust the staffing plan in Planning Analytics.",
   ["wx_spark", "m_osai", "gv_inv", "gv_eval", "bi_pa", "pe_bi"], ["e_read2", "e_models_gov", "e_bi_people"]),
  ("Review the day", "The ops center reviews the disruption in Cognos Analytics on the same tables, without a separate export, and lineage shows which feeds built each figure.",
   ["wx_presto", "bi_cog", "pe_bi", "di_lin"], ["e_wxd_bi", "e_bi_people", "e_wxd_lin"])],
 ])

JOURNEYS["government"] = J("gove2e", "Ask once",
 "Can a resident apply once and have every entity work from the same record?",
 "Service delivery, data offices and case officers",
 "You will follow one application from the resident's record, through data another entity already holds and the case file, to the officer's decision and the audit trail.", [
 [("Receive the application", "The application's documents go into IBM Content Cortex under retention and access rules. Pipelines replicate licensing and case data into watsonx.data, with lineage recorded for each run.",
   ["p_cc", "src_db", "in_rep", "wx_ice", "di_lin"], ["e_db_rep", "e_int_ice", "e_int_lin"]),
  ("Match the resident", "IBM Master Data Management links the applicant to one resident and one household across licensing, payments and case systems, and stewards resolve uncertain pairs.",
   ["src_crm", "mdm_match", "mdm_ent"], ["e_crm_mdm"])],
 [("Classify before sharing", "Stewards catalog and classify the tables before anything leaves the entity, as Dubai's data policies require, and quality rules score each table.",
   ["di_cat", "di_dq", "wx_ice"], ["e_wxd_lin"]),
  ("Read the other entity's data in place", "The address the resident gave another entity is read through IBM Data Virtualization where it lives. Data protection rules mask the fields this service has no basis to see.",
   ["src_db", "dv_virt", "dv_push", "di_dpr"], ["e_dv_src", "e_rules_dv"])],
 [("Summarize the case", "An Orchestrate agent reads the file over MCP with repository security enforced, pre-fills the application from the entity API and drafts a summary. Guardrails block personal details the officer's role does not allow.",
   ["p_cc", "or_mcp", "or_agents", "mdm_ent", "or_guard", "gv_guard"], ["e_cc_orch", "e_mdm_orch"]),
  ("Decide in a workflow", "The officer approves or rejects the application as a workflow task, with eligibility rules in Decisions, so the decision and its reason are recorded.",
   ["or_agents", "ba_wf", "ba_dec", "pe_biz"], ["e_orch_ba", "e_ba_people"])],
 [("Publish what others can reuse", "The curated table becomes a data product with an owner and a contract in Data Product Hub, so the next entity subscribes instead of asking the resident again.",
   ["wx_gold", "di_dph", "wx_presto", "pe_biz"], ["e_dph", "e_wxd_people"]),
  ("Keep it inside the boundary", "The stack runs self-managed on OpenShift in the entity's own environment, with connections using Vault secrets. Guardium Data Protection enforces the same rules at the source databases, and lineage shows every hop for audit.",
   ["p_ocp", "b_vault", "b_guard", "di_dpr", "di_lin"], ["e_rules_guard"])],
 ])

JOURNEYS["energy"] = J("ene2e", "Before it fails",
 "Can we fix the transformer before it fails, and keep customers informed if it does?",
 "Asset management, grid operations and customer service",
 "You will follow plant and meter data from the OT network, through a failure model and the work it triggers, to the crews, the customers and the plan for next summer.", [
 [("Read plant data near the source", "Remote engines run the pipelines inside the plant network, and only curated sensor and maintenance history lands in watsonx.data.",
   ["src_db", "in_remote", "in_batch", "wx_ice"], ["e_db_rep", "e_int_ice"]),
  ("Stream the meters", "Smart meters and OT historians send reads and power-loss events through Kafka Connect into Kafka topics.",
   ["src_evt", "cf_conn", "cf_kafka"], ["e_evt_conn", "e_cf1"])],
 [("One view of assets and customers", "Master entities hold one record for each asset and link meters to premises and accounts.",
   ["src_crm", "mdm_match", "mdm_ent", "wx_gold"], ["e_crm_mdm", "e_mdm_gold"]),
  ("Secure every connection", "Every connection references a HashiCorp Vault secret. IBM Bob writes the pipeline code, and Concert Secure Coder flags vulnerable dependencies and misconfigurations before commit.",
   ["in_remote", "b_vault", "b_bob", "b_sc"], [])],
 [("Rank the risk", "Spark joins sensor history with maintenance records and the master asset entity to train the failure model. It is versioned in OpenShift AI and evaluated in watsonx.governance for accuracy and drift.",
   ["wx_spark", "wx_gold", "pe_ds", "m_osai", "gv_inv", "gv_eval"], ["e_read2", "e_models_gov"]),
  ("Plan and approve the work", "An agent turns the ranking into work orders. Permits run as a workflow with approvals, and crews get the drawings for each asset from Content Cortex.",
   ["or_agents", "or_mcp", "p_cc", "ba_wf", "ba_dec", "pe_biz"], ["e_models_orch", "e_cc_orch", "e_orch_ba", "e_ba_people"])],
 [("Catch what still fails", "Flink groups power-loss events by feeder and transformer and flags an outage inside the stream. The agent maps it to customers through the master entities and drafts updates for a dispatcher to approve.",
   ["cf_kafka", "cf_flink", "cf_rtce", "or_agents", "mdm_ent"], ["e_cf2", "e_flink_rtce", "e_rtce_orch", "e_mdm_orch"]),
  ("Plan next summer", "Cognos Analytics reports asset health and outages from the same tables, and Planning Analytics turns the ranking into next year's maintenance plan.",
   ["wx_presto", "bi_cog", "bi_pa", "pe_bi"], ["e_wxd_bi", "e_bi_people"])],
 ])

JOURNEYS["health"] = J("hle2e", "Emergency admission",
 "A patient arrives in the emergency department. Can the care team see one record and trust what the assistant drafts?",
 "Emergency care, health information management and clinical AI governance",
 "You will follow one emergency admission from registration, through the patient match and the clinical documents, to the summary a clinician signs and the research data it later feeds.", [
 [("Register the arrival", "Each facility's registration system feeds IBM Master Data Management with its own medical record number.",
   ["src_crm", "mdm_match"], ["e_crm_mdm"]),
  ("Land clinical data in country", "Pipelines replicate EHR and lab data into Iceberg tables on object storage inside the UAE, as Federal Law No. 2 of 2019 requires, with lineage recorded for each run.",
   ["src_db", "in_rep", "wx_ice", "wx_obj", "di_lin"], ["e_db_rep", "e_int_ice", "e_int_lin"])],
 [("Match the patient", "The matching engine links the records into one patient, and health information staff review uncertain matches before a merge.",
   ["mdm_match", "mdm_ent", "wx_gold"], ["e_mdm_gold"]),
  ("Protect identifiers", "Profiling flags identifiers and clinical data classes. Data protection rules mask identifiers for anyone outside direct care, and watsonx.data enforces them on each query.",
   ["di_dq", "di_cat", "di_dpr", "wx_presto"], ["e_rules"])],
 [("Read the record in place", "The clinical assistant reads documents from Content Cortex over MCP, with repository permissions applied to each request, and calls the entity API for the full record across facilities.",
   ["p_cc", "or_mcp", "or_agents", "mdm_ent"], ["e_cc_orch", "e_mdm_orch"]),
  ("Draft with an in-country model", "The assistant calls a model served on OpenShift AI inside the UAE. The model sits in the watsonx.governance inventory with evaluations in its factsheet, and guardrails block unsafe wording.",
   ["or_agents", "or_guard", "m_osai", "gv_inv", "gv_eval"], ["e_models_orch", "e_models_gov"])],
 [("A clinician signs", "The draft goes to a clinician as a workflow task. The clinician reviews and signs the summary before it enters the record.",
   ["or_agents", "ba_wf", "pe_biz"], ["e_orch_ba", "e_ba_people"]),
  ("Serve research without identities", "A steward publishes a de-identified research data product. Protection rules mask direct identifiers for every subscriber, and the lineage graph shows which source tables fed each result.",
   ["wx_gold", "di_dph", "di_dpr", "wx_spark", "pe_ds", "di_lin"], ["e_dph", "e_wxd_people", "e_wxd_lin"])],
 ])
