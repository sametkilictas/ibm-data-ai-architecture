"""The short answer each tour ends on.

Every tour opens with a question. Its summary card repeats the question and answers it in a sentence or two, using only
what the tour's own steps showed. The build stops when a tour has no answer here or an answer names a tour that is gone.
"""

ANSWERS = {
 # cross-industry
 "audit": "From a source table and a job run you can name. Lineage links the dashboard figure to the gold table, the pipeline run and the core database it read.",
 "customer360": "None of them alone. The master entity links all three, and apps and agents call it instead of choosing.",
 "fraud": "Yes. Flink flags it as the event arrives, an agent briefs the investigator from live state, and the investigator confirms or releases the hold.",
 "blend": "One capture of the changes, then one path per freshness need: minutes into the lakehouse, seconds as events, and in place for the rare question.",
 "reports": "Hours with batch and minutes with replication. Sharing Iceberg tables removes the extra copy, and a view that must be seconds old reads the event stream.",
 "documents": "Yes, when it reads the contract in place under the repository's rules, and any embeddings copied out get their own deletion path.",
 "agents": "The masking and row rules that apply to people, because the agent queries under its own governed identity. The control plane shows what it can reach.",
 "models": "The inventory holds both: the model version the agent is wired to, and the approved use case that allowed it.",
 "pipeline": "By pointing the connection at a Vault secret, so there is no password to leak. The code is checked before commit and the first runs are watched.",
 # banking
 "banke2e": "Yes. Each figure has lineage, the model has an inventory entry with its evaluations, and the officer's decision sits in a workflow, so one case can be replayed from application to report.",
 "bankfraud": "Yes. Flink scores the payment while it is still pending, a rule places the hold, and an investigator confirms or releases it with the whole customer in view.",
 "bankkyc": "The master entity answers that once for every system. Matching links the three records, a steward settles the uncertain pairs, and compliance decides the flagged cases on record.",
 "bankcredit": "For reasons the bank can show: the file it read, the governed figures, the registered model version, and the credit officer who made the decision.",
 # telecom
 "tele2e": "Yes. The stream finds the fault, master entities turn cells into customers, care answers from the live state, and the same events feed the review.",
 "telfault": "The subscribers on the affected cells, found through master entities. Care agents answer from the live outage state, and a care lead approves the notice before it goes out.",
 "telsub": "Yes, once the matching engine links them. From then on care, marketing and reports count that customer once.",
 "telchurn": "The version in the inventory, with its fairness and drift results beside it. The offer report then shows whether its decisions paid off.",
 # airport
 "aire2e": "Yes. Each stand and gate change starts from live events and a governed procedure and passes the duty manager as a task. The review of the day reads the same tables.",
 "airdisrupt": "Flink names them as the delay builds. The approved changes then reach airlines and ground handlers as events they subscribe to.",
 "airflow": "The number the registered forecast gives planners the day before, adjusted on the day when live queues drift from it.",
 "airdocs": "Yes. Repository permissions apply to every agent request, superseded procedures leave the index, and guardrails check the answer.",
 # government
 "gove2e": "Yes. One master record, data read in place from the entity that holds it, and a published data product mean the next entity does not ask again.",
 "govshare": "Yes, once the record is matched and classified and the owner approves the request. The department then reads it without a copy and sees only the fields it has a basis for.",
 "govresident": "Because each service kept its own copy. Matching links the five into one record, every service reaches it through one door, and corrections leave a trail.",
 "govcase": "Yes, if it reads the file in place under the repository's permissions, uses a registered model inside the entity's boundary, and an officer reviews what it wrote.",
 # energy and utilities
 "ene2e": "Often, yes. The failure model ranks the work, and permits and crews follow through a workflow. The stream catches what still fails and reaches the right customers.",
 "enoutage": "The accounts linked to the affected meters. They get one restoration time, approved by the dispatcher and repeated by every channel.",
 "enasset": "The ones at the top of a ranking from a registered, monitored model. That ranking already drives the permits, the crew work lists and next year's plan.",
 "ensecure": "Run the pipelines inside the plant network, keep credentials in Vault, enforce the data rules at the source, and keep the evidence for audits.",
 # healthcare
 "hle2e": "Yes. The master patient entity gives one record, a registered in-country model drafts, and a clinician signs it off.",
 "hlmpi": "The master patient record says so when the match is certain. When it is not, health information staff decide, and each of those merges has a reviewer and a reason.",
 "hlresearch": "Yes. They work on a data product with direct identifiers masked for every subscriber, each patient counted once, and each study's access approved on record.",
 "hlassist": "The inventory names the model version and holds its evaluations, and the model ran inside the UAE. A clinician signed the summary before it entered the record.",
}
