"""Industry readings: same nodes and edges, different labels, roles, regulations, tours and sample payloads."""

from regs import U as R, REGS, NOTES, TEXT_FIX, reg, SECURE
import countries

def T(id, name, q, who, intro, steps):
    return dict(id=id, name=name, q=q, who=who, intro=intro, steps=steps)

INDUSTRIES = []

INDUSTRIES.append(dict(id="cross", name="Cross-industry",
 sum="The generic reading of the architecture.",
 labels={}, roles={},
 regs=[],
 tours=None))

INDUSTRIES.append(dict(id="banking", name="Banking",
 sum="A retail and corporate bank: card payments in real time, one customer for KYC, and AI models under central bank supervision.",
 labels={"src_db": ("Core banking", "accounts and payments"), "p_cc": ("IBM Content Cortex", "loan and KYC files"),
  "src_evt": ("Cards and payments", "card authorizations"), "src_z": ("IBM Z core", "Db2, IMS, VSAM"),
  "src_crm": ("CRM and onboarding", "KYC, customer records"), "pe_bi": ("Regulatory reporting", "returns, risk dashboards"),
  "pe_ds": ("Credit risk models", "Spark, notebooks"), "pe_biz": ("Relationship managers and apps", "data products, agent chat"),
  "mdm_ent": ("Master entities", "one customer per person or firm"), "wx_gold": ("Curated zone", "regulatory, risk and customer data products")},
 roles={"p_mdm": "Builds the single customer view that KYC, beneficial-owner checks and sanctions screening rely on.",
  "p_cf": "Carries card authorizations and transfers to fraud detection while the payment is still pending.",
  "p_gov": "Holds the AI inventory with each model's name, purpose and risk rating, which CBUAE's 2026 guidance note asks for.",
  "di_lin": "Shows how a reported figure was built, from the core system to the regulatory return.",
  "di_dpr": "Masks account numbers and limits each relationship manager to their own customers."},
 regs=[],
 tours=[
  T("bankfraud", "Stop card fraud", "Can we stop a fraudulent card payment before it settles?", "Fraud operations",
    "You will follow a card authorization through Kafka and Flink to an investigator's agent, then into the lakehouse for retraining.", [
    ("Capture the authorization", "Card authorizations arrive through Kafka Connect, and IBM Data Gate for Confluent streams account changes from Db2 for z/OS on the IBM Z core into Kafka topics on Confluent Platform, so both sit on the same event log. Where later steps use a Confluent Cloud service, Cluster Linking mirrors those topics to the cloud cluster.", ["src_evt", "src_z", "cf_conn", "cf_dg", "cf_kafka"], ["e_evt_conn", "e_z_dg", "e_cf1"], dict(f=["datagate", "clink"])),
    ("Score it in the stream", "Flink joins each authorization with recent account activity and flags patterns, such as a new device and a foreign merchant within minutes, while the payment is still pending.", ["cf_kafka", "cf_flink", "cf_sr"], ["e_cf2"]),
    ("Brief the investigator", "The Real-Time Context Engine hands the live case state to a watsonx Orchestrate agent over MCP, and the agent drafts the case note for a human investigator.", ["cf_rtce", "or_mcp", "or_agents", "pe_biz"], ["e_flink_rtce", "e_rtce_orch", "e_orch_people"],
      dict(sx="Flink keeps the live case state in OpenSearch or Cassandra in watsonx.data. A watsonx Orchestrate agent reads it through MCP tools that you expose, and drafts the case note for a human investigator.")),
    ("Retrain on history", "Tableflow keeps the topic as an Iceberg table that Spark reads in place. The retrained model enters the watsonx.governance inventory with its risk rating before it scores live payments.", ["cf_tf", "wx_ext", "wx_spark", "gv_inv", "gv_eval"], ["e_cf3", "e_tf_ext", "e_read", "e_read2"],
      dict(sn=["cf_tf", "wx_ice", "wx_spark", "gv_inv", "gv_eval"], sx="The Apache Iceberg Sink Connector on Kafka Connect writes the topic into an Iceberg table in watsonx.data, a copy that Spark reads there. The retrained model enters the watsonx.governance inventory with its risk rating before it scores live payments.")),
  ]),
  T("bankkyc", "Know your customer", "Is this the same person who opened three accounts under different spellings?", "Compliance and onboarding",
    "You will follow customer records from onboarding, CRM and the core into one master entity that KYC checks and agents can rely on.", [
    ("Load every customer record", "Onboarding, CRM and card systems each hold their own version of the customer. Engineers load them into IBM Master Data Management.", ["src_crm", "src_db", "mdm_match"], ["e_crm_mdm"]),
    ("Match people and firms", "The matching engine resolves spelling variants and duplicate IDs into one entity, and stewards review uncertain pairs. The 2025 AML executive regulations trace beneficial owners through chains of ownership or control, so entities must link people to the firms they control.", ["mdm_match", "mdm_ent", "di_dq"], []),
    ("Keep identifiers masked", "Data protection rules mask account numbers and IDs for anyone outside compliance, and watsonx.data applies them when the query runs.", ["di_dpr", "wx_presto", "wx_gold"], ["e_rules", "e_mdm_gold"]),
    ("Serve one customer everywhere", "Relationship managers and onboarding agents call the entity API instead of searching three systems.", ["mdm_ent", "or_agents", "pe_biz"], ["e_mdm_orch", "e_orch_people"]),
  ]),
  T("bankcredit", "Explainable credit", "Why did the assistant recommend declining this loan?", "Credit risk and model risk management",
    "You will follow a credit recommendation from the file and the customer record it read, to the model it called, the officer who decided and the controls CBUAE's AI guidance expects.", [
    ("Read the loan file", "The agent reads the applicant's file from Content Cortex over MCP, with repository permissions applied to each request.", ["p_cc", "or_mcp", "or_agents"], ["e_cc_orch"]),
    ("Count the customer once", "The agent calls the master entity API, so the applicant's exposure is counted for one person across accounts and spellings.", ["src_crm", "mdm_match", "mdm_ent", "or_agents"], ["e_crm_mdm", "e_mdm_orch"]),
    ("Ground it in governed data", "It takes income and exposure definitions from the watsonx.data intelligence MCP server, then queries watsonx.data under its own identity so masking rules apply.", ["di_mcp", "or_mcp", "wx_presto", "di_dpr"], ["e_dmcp_orch", "e_orch_wxd", "e_rules"]),
    ("Call a registered model", "The scoring model runs on OpenShift AI and sits in the watsonx.governance inventory with its purpose and risk rating, as the February 2026 guidance expects.", ["m_osai", "gv_inv", "gv_eval", "or_agents"], ["e_models_gov", "e_models_orch"]),
    ("Decide in a workflow", "Content guardrails block non-compliant wording. The agent starts a workflow, lending policy runs as rules in Decisions, and a credit officer approves or rejects the recommendation as a task, the human oversight CBUAE guidance expects.", ["or_guard", "or_agents", "ba_wf", "ba_dec", "pe_biz"], ["e_orch_ba", "e_ba_people"]),
    ("Keep an off switch", "The agentic control plane shows which agents can reach which data, and the bank can promptly suspend the model if it malfunctions, as CBUAE guidance expects.", ["or_cp", "gv_risk", "gv_eval"], ["e_gov_orch"]),
  ]),
 ]))

INDUSTRIES.append(dict(id="telecom", name="Telecom",
 sum="A mobile and fixed operator: network telemetry in real time, one subscriber across products, and subscriber data under TDRA rules.",
 labels={"src_db": ("OSS and BSS", "billing, CRM, orders"), "p_cc": ("IBM Content Cortex", "contracts, ID scans"),
  "src_evt": ("Network events", "telemetry, CDRs, probes"), "src_z": ("Mainframe billing", "Db2, IMS, VSAM, if any"),
  "src_crm": ("Subscriber systems", "SIM, retail, digital"), "pe_bi": ("Network operations", "SQL through Presto"),
  "pe_ds": ("Churn models", "Spark, notebooks"), "pe_biz": ("Care agents and apps", "data products, agent chat"),
  "mdm_ent": ("Master entities", "one subscriber across products"), "wx_gold": ("Curated zone", "network, usage and subscriber data products")},
 roles={"p_cf": "Carries network telemetry and usage records to Flink while a fault is still building.",
  "p_mdm": "Joins prepaid, postpaid and fixed accounts into one subscriber.",
  "di_dpr": "Limits who sees subscriber identifiers, in line with TDRA's subscriber-information rules."},
 regs=[],
 tours=[
  T("telfault", "Network fault", "Which customers will notice this cell outage, and what do we tell them?", "Network operations and customer care",
    "You will follow network telemetry from the probes through Flink to the subscribers affected, a care agent who already knows about the outage, and the notice that reaches customers first.", [
    ("Stream the telemetry", "Probes and network elements send events into Kafka through Kafka Connect, and Schema Registry keeps each feed's format stable.", ["src_evt", "cf_conn", "cf_kafka", "cf_sr"], ["e_evt_conn", "e_cf1"]),
    ("Detect the degradation", "Flink correlates alarms and dropped sessions across cells and flags a degradation as it builds.", ["cf_kafka", "cf_flink"], ["e_cf2"]),
    ("Find who is affected", "Flink's result names the affected cells and sessions. Master entities link each line to one subscriber and household, and data protection rules mask identifiers outside care and fraud teams.", ["src_crm", "mdm_match", "mdm_ent", "di_dpr", "wx_presto"], ["e_crm_mdm", "e_rules"]),
    ("Brief care before the calls", "The Real-Time Context Engine gives care agents in watsonx Orchestrate the live outage state over MCP, so the first caller gets an accurate answer.", ["cf_rtce", "or_mcp", "or_agents", "pe_biz"], ["e_flink_rtce", "e_rtce_orch", "e_orch_people"],
      dict(sx="Flink keeps the live outage state in OpenSearch or Cassandra in watsonx.data. Care agents in watsonx Orchestrate read it through MCP tools that you expose, so the first caller gets an accurate answer.")),
    ("Tell customers first", "The agent starts a workflow for a proactive notice. Rules in Decisions set what each customer is offered, for example a service credit, and a care lead approves the message before it goes out.", ["or_agents", "or_guard", "ba_wf", "ba_dec", "pe_biz"], ["e_orch_ba", "e_ba_people"]),
    ("Review the incident", "Tableflow keeps the telemetry as Iceberg tables that Spark and Presto query in place, and Cognos Analytics shows the incident for the post-incident review.", ["cf_tf", "wx_ext", "wx_presto", "wx_spark", "bi_cog", "pe_bi"], ["e_cf3", "e_tf_ext", "e_read", "e_read1", "e_read2", "e_wxd_bi", "e_bi_people"],
      dict(sn=["cf_tf", "wx_ice", "wx_presto", "wx_spark", "bi_cog", "pe_bi"], sx="The Apache Iceberg Sink Connector on Kafka Connect writes the telemetry into Iceberg tables in watsonx.data, a copy that Spark and Presto query there, and Cognos Analytics shows the incident for the post-incident review.")),
  ]),
  T("telsub", "One subscriber", "Are the prepaid line, the home fibre and the business account the same customer?", "Marketing and customer care",
    "You will follow subscriber records from SIM, retail and digital systems into one master entity, with identifiers masked.", [
    ("Load subscriber records", "SIM registration, retail and digital systems feed IBM Master Data Management, each with its own subscriber ID.", ["src_crm", "src_db", "mdm_match"], ["e_crm_mdm"]),
    ("Match into one subscriber", "The matching engine links lines, accounts and households into one entity, and stewards check uncertain matches.", ["mdm_match", "mdm_ent", "di_dq"], []),
    ("Protect subscriber information", "TDRA's Consumer Protection Regulations count call records and usage details as subscriber information with its own privacy article. Data protection rules mask identifiers outside care and fraud teams.", ["di_dpr", "wx_presto", "wx_gold", "mdm_ent"], ["e_rules", "e_mdm_gold"]),
    ("Serve care and offers", "Care agents call the entity API for the whole relationship, and marketing works from a governed data product.", ["mdm_ent", "or_agents", "pe_biz", "di_dph"], ["e_mdm_orch", "e_orch_people", "e_dph"]),
  ]),
  T("telchurn", "Churn model", "Which churn model decides who gets a retention offer?", "Data science and model risk",
    "You will follow a churn model from training on usage history to an agent that makes retention offers, with registration and evaluation on the way.", [
    ("Build features from history", "Data scientists use Spark on usage and billing tables in watsonx.data, and lineage shows which pipelines built each feature.", ["wx_ice", "wx_spark", "pe_ds", "di_lin"], ["e_read2", "e_wxd_lin"]),
    ("Register the model", "The trained model is versioned in the OpenShift AI model registry and reported to the watsonx.governance inventory.", ["m_osai", "gv_inv"], ["e_models_gov"]),
    ("Watch fairness and drift", "watsonx.governance evaluates quality, fairness and drift, so the team sees when offers start to skew against a customer group.", ["gv_eval", "gv_inv"], []),
    ("Offer within guardrails", "An Orchestrate agent makes the retention offer through the registered model, and content guardrails block offers that break policy.", ["or_agents", "or_guard", "m_osai", "pe_biz"], ["e_models_orch", "e_orch_people"]),
  ]),
 ]))

INDUSTRIES.append(dict(id="airport", name="Airport",
 sum="An airport operator: flight and sensor events in real time, operational documents for agents, and passenger data kept apart from operations.",
 labels={"src_db": ("Operations database", "AODB, stands, resources"), "p_cc": ("IBM Content Cortex", "SOPs, incident reports"),
  "src_evt": ("Flight events", "A-CDM, bags, queues"), "src_z": ("Mainframe systems", "Db2, IMS, VSAM, if any"),
  "src_crm": ("Passenger records", "loyalty, retail, PRM"), "pe_bi": ("Airport ops center", "SQL through Presto"),
  "pe_ds": ("Forecasting models", "passenger flow, Spark"), "pe_biz": ("Ops staff and passenger apps", "data products, agent chat"),
  "mdm_ent": ("Master entities", "one passenger, one asset"), "wx_gold": ("Curated zone", "flight, passenger and asset data products")},
 roles={"p_cf": "Carries flight milestones, bag scans and queue sensors to Flink while a disruption unfolds.",
  "p_cc": "Holds SOPs and incident reports that operations agents read in place over MCP.",
  "di_dpr": "Keeps passenger identifiers masked for operational users who only need flight-level counts."},
 regs=[],
 tours=[
  T("airdisrupt", "Disruption recovery", "Which flights, stands and connections does this fog delay hit first?", "Airport operations center",
    "You will follow flight milestones and sensor events through Flink to an operations agent that proposes stand and gate changes.", [
    ("Stream the milestones", "A-CDM milestones, bag scans and queue sensors arrive through Kafka Connect into Kafka topics.", ["src_evt", "cf_conn", "cf_kafka"], ["e_evt_conn", "e_cf1"]),
    ("See the knock-on effects", "Flink joins delayed arrivals with the stand plan and connection times and flags conflicts as they form.", ["cf_kafka", "cf_flink", "cf_sr"], ["e_cf2"]),
    ("Propose the recovery", "An Orchestrate agent reads the live state over MCP and the stand allocation SOP from Content Cortex, then proposes changes for the duty manager to approve.", ["cf_rtce", "or_mcp", "or_agents", "p_cc", "pe_biz"], ["e_flink_rtce", "e_rtce_orch", "e_cc_orch", "e_orch_people"],
     dict(sx="An Orchestrate agent reads the live state that Flink keeps in OpenSearch or Cassandra, through MCP tools, and the stand allocation SOP from Content Cortex, then proposes changes for the duty manager to approve.")),
    ("Review the day", "Tableflow keeps the events as Iceberg tables, and the ops center reviews the disruption in Presto without a separate export.", ["cf_tf", "wx_ext", "wx_presto", "pe_bi"], ["e_cf3", "e_tf_ext", "e_read", "e_read1", "e_wxd_people"],
      dict(sn=["cf_tf", "wx_ice", "wx_presto", "pe_bi"], sx="The Apache Iceberg Sink Connector on Kafka Connect writes the events into Iceberg tables in watsonx.data, and the ops center reviews the disruption in Presto from that copy.")),
  ]),
  T("airflow", "Passenger flow", "How many security lanes do we need at 6 a.m. tomorrow?", "Terminal planning",
    "You will follow flight and queue history into a forecasting model, through registration and evaluation, to the planners who staff the lanes and the change they make on the day.", [
    ("Build the history", "Pipelines land schedules from the operations database and queue history as Iceberg tables, with lineage recorded for each run.", ["src_db", "in_batch", "wx_ice", "di_lin"], ["e_db_rep", "e_int_ice", "e_int_lin"]),
    ("Add the live queues", "Queue sensors send events through Kafka Connect into Kafka topics, and Tableflow keeps them as Iceberg tables beside the history.", ["src_evt", "cf_conn", "cf_kafka", "cf_tf", "wx_ext"], ["e_evt_conn", "e_cf1", "e_cf3", "e_tf_ext"],
      dict(sn=["src_evt", "cf_conn", "cf_kafka", "cf_tf", "wx_ice"], sx="Queue sensors send events through Kafka Connect into Kafka topics, and the Apache Iceberg Sink Connector writes them into Iceberg tables in watsonx.data beside the history.")),
    ("Train the forecast", "Data scientists train the model with Spark and version it in the OpenShift AI model registry.", ["wx_spark", "pe_ds", "m_osai"], ["e_read2"]),
    ("Register and evaluate", "The model joins the watsonx.governance inventory, and evaluations track accuracy and drift as seasons and airline schedules change.", ["m_osai", "gv_inv", "gv_eval"], ["e_models_gov"]),
    ("Plan the lanes", "Planners build the staffing plan in Planning Analytics and test what-ifs, and an agent answers staffing questions from the same governed tables.", ["bi_pa", "pe_bi", "or_agents", "wx_presto"], ["e_bi_people", "e_orch_wxd", "e_models_orch"]),
    ("Adjust on the day", "Flink compares live queues with the forecast. When they drift, an agent reads the live state over MCP and proposes opening a lane, and the shift lead approves it as a workflow task.", ["cf_flink", "cf_rtce", "or_mcp", "or_agents", "ba_wf", "pe_biz"], ["e_cf2", "e_flink_rtce", "e_rtce_orch", "e_orch_ba", "e_ba_people"],
      dict(sx="Flink compares live queues with the forecast and keeps the live state in OpenSearch or Cassandra in watsonx.data. When they drift, an agent reads it through MCP tools that you expose and proposes opening a lane, and the shift lead approves it as a workflow task.")),
  ]),
  T("airdocs", "SOPs for agents", "Can an ops agent quote the right procedure without exposing restricted documents?", "Safety and quality",
    "You will follow SOPs and incident reports from Content Cortex to an operations agent, with permissions and lineage intact.", [
    ("Govern the documents", "SOPs, manuals and incident reports live in IBM Content Cortex under its retention and access rules.", ["p_cc"], []),
    ("Answer in place", "Agents query Content Cortex over MCP, and repository security applies to every request, so restricted reports stay restricted.", ["p_cc", "or_mcp", "or_agents"], ["e_cc_orch"]),
    ("Index for retrieval", "Unstructured Data Integration turns approved manuals into embeddings in Milvus, with lineage back to each source document.", ["in_udi", "wx_milvus", "di_lin"], ["e_cc_udi", "e_int_milvus", "e_int_lin"]),
    ("Keep answers in policy", "Content guardrails block answers that cite restricted material, and the watsonx.governance inventory records which model the agent used.", ["or_guard", "gv_inv", "gv_guard"], []),
  ]),
 ]))

INDUSTRIES.append(dict(id="government", name="Government",
 sum="A government entity: case files under records rules, one record per resident across services, and data shared between entities under emirate data laws.",
 labels={"src_db": ("Entity systems", "licensing, cases, fees"), "p_cc": ("IBM Content Cortex", "case files, archives"),
  "src_evt": ("Service channels", "portal, app, kiosks"), "src_z": ("Legacy registries", "Db2, IMS, VSAM"),
  "src_crm": ("Resident records", "ID, address, household"), "pe_bi": ("Policy dashboards", "SQL through Presto"),
  "pe_ds": ("Policy analytics", "Spark, notebooks"), "pe_biz": ("Service staff and citizen apps", "data products, agent chat"),
  "mdm_ent": ("Master entities", "one resident, one business"), "wx_gold": ("Curated zone", "data products shared with other entities")},
 roles={"di_dph": "Publishes data products other government entities can subscribe to, with classification and owner recorded.",
  "p_mdm": "Resolves the same resident or business across licensing, cases and payments.",
  "p_cc": "Holds case files and archives under records retention rules."},
 regs=[],
 tours=[
  T("govshare", "Share between entities", "Can the licensing department reuse the address a resident already gave another entity?", "Chief data officers across entities",
    "You will follow a resident's record from one entity's systems, through the match, the classification and the owner's approval, to a governed data product another entity subscribes to.", [
    ("Land the source data", "Pipelines replicate licensing and case data into watsonx.data, with lineage recorded for each run.", ["src_db", "in_rep", "wx_ice", "di_lin"], ["e_db_rep", "e_int_ice", "e_int_lin"]),
    ("Match the resident first", "IBM Master Data Management links the record to one resident, so both entities mean the same person before anything is shared. Stewards resolve uncertain pairs.", ["src_crm", "mdm_match", "mdm_ent", "wx_gold"], ["e_crm_mdm", "e_mdm_gold"]),
    ("Classify before sharing", "Stewards catalog and classify the tables before anything leaves the entity, as Dubai's data policies require.", ["di_cat", "di_dq", "wx_ice"], ["e_wxd_lin"]),
    ("Publish a data product", "The curated table becomes a data product with an owner and a contract in Data Product Hub.", ["wx_gold", "di_dph"], ["e_dph"]),
    ("Approve the request", "The other entity's request becomes a workflow task for the data owner. Sharing rules run in Decisions, so each approval and its basis are recorded.", ["ba_wf", "ba_dec", "pe_biz"], ["e_ba_people"]),
    ("Subscribe without copying", "The other entity queries the product through watsonx.data, or reads it in place through IBM Data Virtualization. Protection rules mask the fields it has no basis to see on both routes.", ["wx_presto", "di_dpr", "dv_virt", "dv_push", "pe_biz"], ["e_rules", "e_rules_dv", "e_dv_people"]),
  ]),
  T("govresident", "One resident record", "Why does the same resident appear five times across our services?", "Service delivery teams",
    "You will follow resident records from several services into one master entity that service staff and agents use.", [
    ("Load records", "Licensing, payments and case systems each feed IBM Master Data Management with their own version of the resident.", ["src_crm", "src_db", "mdm_match"], ["e_crm_mdm"]),
    ("Match people and households", "The matching engine links records into one resident and one household, and stewards resolve uncertain pairs.", ["mdm_match", "mdm_ent", "di_dq"], []),
    ("Restrict what each service sees", "Data protection rules show each service only the fields it needs, and watsonx.data enforces them on every query.", ["di_dpr", "wx_presto", "wx_gold"], ["e_rules", "e_mdm_gold"]),
    ("Pre-fill, don't re-ask", "Service agents call the entity API to pre-fill applications instead of asking the resident again.", ["mdm_ent", "or_agents", "pe_biz"], ["e_mdm_orch", "e_orch_people"]),
  ]),
  T("govcase", "AI on case files", "Can an assistant summarize a case file without breaking records rules?", "Case officers and records management",
    "You will follow a case file from Content Cortex to an assistant, under retention rules, guardrails and the national assurance baseline.", [
    ("Keep the file governed", "Case files and archives live in IBM Content Cortex under retention and access rules.", ["p_cc"], []),
    ("Summarize in place", "An Orchestrate agent reads the file over MCP with repository security enforced, and drafts a summary for the case officer.", ["p_cc", "or_mcp", "or_agents", "pe_biz"], ["e_cc_orch", "e_orch_people"]),
    ("Guard the output", "Guardrail policies defined in watsonx.governance and content guardrails in Orchestrate block personal details the officer's role does not allow.", ["gv_guard", "or_guard", "gv_inv"], []),
    ("Keep it inside the boundary", "Running the stack self-managed on OpenShift in the entity's own environment, with connections using Vault secrets, keeps case data inside the entity's boundary.", ["b_vault", "p_ocp", "in_remote"], []),
  ]),
 ]))

INDUSTRIES.append(dict(id="energy", name="Energy and utilities",
 sum="A power and water utility: meter and sensor data in real time, one view of customers, premises and assets, and critical infrastructure security rules.",
 labels={"src_db": ("Utility systems", "billing, ERP, EAM"), "p_cc": ("IBM Content Cortex", "drawings, permits"),
  "src_evt": ("Meters and sensors", "AMI reads, OT historians"), "src_z": ("Mainframe billing", "Db2, IMS, VSAM, if any"),
  "src_crm": ("Customer accounts", "premises, meters, assets"), "pe_bi": ("Grid operations", "SQL through Presto"),
  "pe_ds": ("Forecasting models", "load, failure, Spark"), "pe_biz": ("Field crews and customer apps", "data products, agent chat"),
  "mdm_ent": ("Master entities", "customer, premises, asset"), "wx_gold": ("Curated zone", "outage, asset and consumption data products")},
 roles={"p_cf": "Carries meter events and sensor data to Flink so outages show up as they happen.",
  "in_remote": "Runs pipelines inside the plant or substation network instead of pulling OT data out.",
  "p_mdm": "Links customers, premises, meters and assets so an outage maps to the right accounts."},
 regs=[],
 tours=[
  T("enoutage", "Outage detection", "Which customers lost power, and when will a crew get there?", "Grid operations and customer service",
    "You will follow smart meter power-loss events through Flink to a dispatch agent and the customers affected.", [
    ("Stream meter events", "Smart meters and OT historians send reads and power-loss events through Kafka Connect into Kafka topics.", ["src_evt", "cf_conn", "cf_kafka"], ["e_evt_conn", "e_cf1"]),
    ("Locate the fault", "Flink groups power-loss events by feeder and transformer and flags an outage inside the stream.", ["cf_kafka", "cf_flink", "cf_sr"], ["e_cf2"]),
    ("Map it to customers", "Master entities link meters to premises and accounts, so the outage maps to the right customers, priority customers first.", ["mdm_ent", "cf_rtce", "or_agents"], ["e_mdm_orch", "e_flink_rtce", "e_rtce_orch"],
     dict(sx="Master entities link meters to premises and accounts, so the outage, held as live state in OpenSearch or Cassandra, maps to the right customers, priority customers first.")),
    ("Dispatch and inform", "An Orchestrate agent proposes a crew dispatch and drafts customer updates from the live state, and a dispatcher approves them.", ["or_agents", "or_mcp", "pe_biz"], ["e_rtce_orch", "e_orch_people"],
     dict(sx="An Orchestrate agent proposes a crew dispatch and drafts customer updates from the live state, which it reads through MCP tools over the serving engine, and a dispatcher approves them.")),
  ]),
  T("enasset", "Asset failure", "Which transformers are most likely to fail this summer?", "Asset management",
    "You will follow sensor history and maintenance records into a failure model, through registration and evaluation, to the field crews, the permits and next year's plan.", [
    ("Bring OT data in safely", "Remote engines run the pipelines inside the plant network, every connection references a HashiCorp Vault secret, and only curated sensor and maintenance history lands in watsonx.data.", ["in_remote", "in_batch", "wx_ice", "src_db", "b_vault"], ["e_db_rep", "e_int_ice"]),
    ("Add the live signal", "Sensors also stream readings through Kafka Connect, and Flink flags an asset that starts to degrade between model runs.", ["src_evt", "cf_conn", "cf_kafka", "cf_flink"], ["e_evt_conn", "e_cf1", "e_cf2"]),
    ("Train on one asset view", "Spark joins sensor history with maintenance records and the master asset entity to train the failure model.", ["wx_spark", "mdm_ent", "pe_ds", "wx_gold"], ["e_mdm_gold", "e_read2"]),
    ("Register and monitor", "The model is versioned in OpenShift AI and evaluated in watsonx.governance for accuracy and drift as load patterns change.", ["m_osai", "gv_inv", "gv_eval"], ["e_models_gov"]),
    ("Plan the work", "Crews get a ranked work list through an agent, with drawings and permits for each asset read from Content Cortex.", ["or_agents", "p_cc", "pe_biz"], ["e_models_orch", "e_cc_orch", "e_orch_people"]),
    ("Approve and budget", "Permits for each job run as a workflow with approvals, and Planning Analytics turns the ranking into next year's maintenance plan.", ["or_agents", "ba_wf", "ba_dec", "bi_pa", "pe_biz", "pe_bi"], ["e_orch_ba", "e_ba_people", "e_bi_people"]),
  ]),
  T("ensecure", "Critical infrastructure", "How do we use plant data for analytics without opening the OT network?", "OT security and platform engineering",
    "You will follow the controls that keep a critical infrastructure data platform inside the CIIP and IA baselines.", [
    ("Run near the plant", "Remote engines process data inside the OT network, so analytics jobs do not need direct access to control systems.", ["in_remote", "src_evt"], []),
    ("No stored passwords", "Every connection references a HashiCorp Vault secret, and administrators can make secrets mandatory.", ["b_vault", "p_int", "p_wxd"], []),
    ("Check code before commit", "IBM Bob writes pipeline code, and Concert Secure Coder flags vulnerable dependencies and misconfigurations before commit.", ["b_bob", "b_sc"], [], dict(f=["secure_coder"])),
    ("Self-manage on OpenShift", "The stack runs self-managed on Red Hat OpenShift in the utility's own environment, with lineage and observability on every run for audits.", ["p_ocp", "in_obs", "di_lin"], ["e_int_lin"]),
  ]),
 ]))

INDUSTRIES.append(dict(id="health", name="Healthcare",
 sum="A hospital group: one patient across facilities, clinical documents for AI, and health data that must stay in the UAE.",
 labels={"src_db": ("Clinical systems", "EHR, lab, pharmacy"), "p_cc": ("IBM Content Cortex", "clinical notes, consents"),
  "src_evt": ("Clinical events", "HL7, devices, admissions"), "src_z": ("Legacy claims", "Db2, IMS, VSAM, if any"),
  "src_crm": ("Patient registration", "MRNs across facilities"), "pe_bi": ("Quality reporting", "claims, KPIs, Presto"),
  "pe_ds": ("Clinical research", "de-identified, Spark"), "pe_biz": ("Clinicians and patient apps", "data products, agent chat"),
  "mdm_ent": ("Master entities", "one patient across facilities"), "wx_gold": ("Curated zone", "de-identified research data products")},
 roles={"p_mdm": "Acts as the master patient index, linking medical record numbers across facilities.",
  "di_dpr": "Masks patient identifiers for research and reporting users.",
  "p_ocp": "Runs the stack inside the UAE, where Federal Law No. 2 of 2019 requires health data to be stored and processed.",
  "m_3p": "A model hosted outside the UAE can receive health data only in cases set by a decision of the health authority under Federal Law No. 2 of 2019."},
 regs=[],
 tours=[
  T("hlmpi", "One patient", "Is the patient in the emergency department the same one seen at our clinic last month?", "Health information management",
    "You will follow patient registrations from several facilities into one master patient record that clinicians and agents can trust, kept inside the UAE.", [
    ("Load registrations", "Each facility's registration system feeds IBM Master Data Management with its own medical record number.", ["src_crm", "src_db", "mdm_match"], ["e_crm_mdm"]),
    ("Match the patient", "The matching engine links records into one patient and sets uncertain matches aside for review.", ["mdm_match", "mdm_ent", "di_dq"], []),
    ("Review before merging", "An agent opens a workflow task for each uncertain match. Health information staff decide, with merge rules in Decisions, so every merge has a reviewer and a reason.", ["mdm_ent", "or_agents", "ba_wf", "ba_dec", "pe_biz"], ["e_mdm_orch", "e_orch_ba", "e_ba_people"]),
    ("Protect identifiers", "Data protection rules mask identifiers for anyone outside direct care, and watsonx.data enforces them on each query.", ["di_dpr", "wx_presto", "mdm_ent", "wx_gold"], ["e_rules", "e_mdm_gold"]),
    ("Serve the care team", "Clinicians and patient apps call the entity API for the full record across facilities, and an agent brings the patient's documents from Content Cortex over MCP.", ["mdm_ent", "or_agents", "or_mcp", "p_cc", "pe_biz"], ["e_mdm_orch", "e_orch_people", "e_cc_orch"]),
    ("Keep it in country", "The curated record sits on object storage inside the UAE, as Federal Law No. 2 of 2019 requires for health data, and the lineage graph records which sources fed the curated tables.", ["wx_gold", "wx_obj", "di_lin", "p_ocp"], ["e_wxd_lin"]),
  ]),
  T("hlresearch", "Research data", "Can researchers study outcomes without seeing who the patients are?", "Clinical research and data governance",
    "You will follow clinical data from the EHR into a de-identified data product, with every hop recorded and the data kept in the UAE.", [
    ("Land clinical data", "Pipelines replicate EHR and lab data into Iceberg tables on object storage inside the UAE, as Federal Law No. 2 of 2019 requires.", ["src_db", "in_rep", "wx_ice", "wx_obj"], ["e_db_rep", "e_int_ice"]),
    ("Classify and score", "Profiling flags identifiers and clinical data classes, and quality rules score each table.", ["di_cat", "di_dq", "wx_ice"], ["e_wxd_lin"]),
    ("Publish a masked product", "The steward publishes a research data product, and protection rules mask direct identifiers for every subscriber.", ["wx_gold", "di_dph", "di_dpr"], ["e_dph", "e_rules"]),
    ("Analyze with lineage", "Researchers query the product with Spark, and the lineage graph shows which source tables fed each result.", ["pe_ds", "wx_spark", "di_lin"], ["e_wxd_people", "e_wxd_lin"]),
  ]),
  T("hlassist", "Clinical assistant", "Which model drafted this discharge summary, and was it allowed to?", "Clinical leadership and AI governance",
    "You will follow a clinical assistant from the documents it reads to the model it calls, under Abu Dhabi's Responsible AI Standard and the health data residency rule.", [
    ("Read documents in place", "The assistant reads clinical documents from Content Cortex over MCP, with repository permissions applied to each request.", ["p_cc", "or_mcp", "or_agents"], ["e_cc_orch"]),
    ("Use an in-country model", "It calls a model served on OpenShift AI inside the UAE. Under Federal Law No. 2 of 2019, health data can leave the country only in cases set by a decision of the health authority.", ["m_osai", "m_3p", "or_agents"], ["e_models_orch"]),
    ("Register and evaluate", "The model sits in the watsonx.governance inventory with evaluations in its factsheet, which gives the hospital evidence to show against the DoH Responsible AI Standard.", ["gv_inv", "gv_eval", "m_osai"], ["e_models_gov"]),
    ("Keep a clinician in the loop", "Guardrails block unsafe wording, and a clinician reviews and signs the summary before it enters the record.", ["or_guard", "gv_guard", "pe_biz"], ["e_orch_people"]),
  ]),
 ]))

from journeys import JOURNEYS

for _I in INDUSTRIES:
    if _I["id"] in JOURNEYS:
        _I["tours"].insert(0, JOURNEYS[_I["id"]])
    _I["regs"] = countries.by_industry(_I["id"])
    _I["regnote"] = NOTES.get(_I["id"])
