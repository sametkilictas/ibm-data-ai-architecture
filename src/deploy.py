"""Where each part can run: managed cloud, self-managed, or both. Facts checked against vendor pages on CHECKED."""
import json

CHECKED = "1 December 2026"

S = {
    "wxd": ("IBM watsonx.data", "https://www.ibm.com/products/watsonx-data"),
    "fabric": ("Feature differences between Data Fabric deployments, IBM Docs", "https://www.ibm.com/docs/en/watsonx/wdi/saas?topic=experience-feature-differences-between-data-fabric-deployments"),
    "adi": ("Agentic Data Intelligence in self-managed environments, IBM", "https://www.ibm.com/new/announcements/agentic-data-intelligence-is-now-available-in-ibm-watsonx-data-intelligence-software"),
    "cp": ("Confluent Platform documentation", "https://docs.confluent.io/platform/current/overview.html"),
    "tf": ("Tableflow in Confluent Cloud", "https://docs.confluent.io/cloud/current/topics/tableflow/overview.html"),
    "regions": ("Confluent Cloud regions and availability", "https://docs.confluent.io/cloud/current/get-started/regions.html"),
    "icesink": ("Apache Iceberg Sink Connector, Confluent Hub", "https://www.confluent.io/hub/iceberg/iceberg-kafka-connect"),
    "mds": ("watsonx.data 2.1: open catalog with the Iceberg REST Catalog API, IBM", "https://www.ibm.com/new/announcements/a-new-era-in-data-governance-and-dataops-with-ibm-watsonx-data-2-1"),
    "rtce": ("Real-Time Context Engine, Confluent", "https://www.confluent.io/product/real-time-context-engine/"),
    "mdm": ("IBM Master Data Management", "https://www.ibm.com/products/match-360"),
    "gov": ("watsonx.governance model governance", "https://www.ibm.com/products/watsonx-governance/model-governance"),
    "orch": ("Feature parity for watsonx Orchestrate, IBM Docs", "https://www.ibm.com/docs/en/watsonx/watson-orchestrate/current?topic=orchestrate-feature-parity-between-deployments"),
    "orch2": ("How customers build practical agentic AI with watsonx Orchestrate, IBM", "https://www.ibm.com/new/announcements/how-customers-build-practical-agentic-ai-with-ibm-watsonx-orchestrate"),
    "osai": ("Red Hat OpenShift AI supported configurations", "https://access.redhat.com/articles/rhoai-supported-configs"),
    "bob": ("Run Bob on your own infrastructure, IBM Bob", "https://bob.ibm.com/blog/september-2026-release/"),
    "concert": ("What's new in IBM Concert, IBM Docs", "https://www.ibm.com/docs/en/concert/3.0.x?topic=notes-whats-new"),
    "vault": ("Understand available Vault editions, HashiCorp", "https://developer.hashicorp.com/vault/tutorials/get-started/available-editions"),
    "hcpv": ("HCP Vault Dedicated tiers and features, HashiCorp", "https://developer.hashicorp.com/hcp/docs/vault/get-started/deployment-considerations/tiers-and-features"),
    "gdsc": ("Protect data anywhere with IBM Guardium Data Security Center, IBM", "https://mediacenter.ibm.com/media/Protect+data+anywhere+with+IBM+Guardium+Data+Security+Center/1_m03tzn9j/22693771"),
    "integ": ("IBM Integration", "https://www.ibm.com/products/webmethods-hybrid-integration"),
    "cortex": ("IBM Content Cortex", "https://www.ibm.com/products/content-cortex"),
}

# runs: "both" or "cloud". alt: what replaces a cloud-only part when the stack is self-managed.
P = {
    "wxd": dict(runs="both", text="As a Service, or as software you run on premises or in your own cloud account.", src=["wxd"]),
    "wdi": dict(runs="both", text="As a Service on IBM Cloud and AWS, or as software on IBM Software Hub.", src=["fabric"]),
    "wdi_mcp": dict(runs="both", text="A managed MCP server comes with the SaaS edition. With the software, Agentic Data Intelligence runs self-managed.", src=["adi"]),
    "wxi": dict(runs="both", text="As a Service on IBM Cloud and AWS, or as software on IBM Software Hub.", src=["fabric"]),
    "cf": dict(runs="both", text="Fully managed in Confluent Cloud, or self-managed with Confluent Platform, including Flink.", src=["cp"]),
    "tf": dict(runs="cloud", name="Tableflow", text="Confluent Cloud only: not available for Confluent Platform. It is also not offered in every region; the AWS UAE region (me-central-1) is one without it.",
               src=["tf", "regions"],
               alt=dict(t="Iceberg sink", s="Kafka Connect", name="the Apache Iceberg Sink Connector", title="Apache Iceberg Sink Connector",
                        edges={"e_cf3": dict(title="Topics to the Iceberg sink connector", text="Kafka Connect reads each topic and hands its records to the Apache Iceberg Sink Connector, running on your own Connect workers."),
                               "e_tf_ext": dict(title="The connector writes Iceberg tables into watsonx.data", label="writes Iceberg",
                                                text="The connector writes data files and commits them to tables registered in watsonx.data's Iceberg REST catalog. The data now lives in watsonx.data storage: a copy, where Tableflow's tables are read in place.")},
                        text="Self-managed route: the Apache Iceberg Sink Connector on Kafka Connect writes topics into Iceberg tables in watsonx.data, through its Iceberg REST catalog. You then own the schema evolution, type mapping, CDC handling and table maintenance that Tableflow automates.",
                        src=["icesink", "mds"])),
    "rtce": dict(runs="cloud", name="Real-Time Context Engine", text="Fully managed in Confluent Cloud only, in selected regions.", src=["rtce", "regions"],
                 alt=dict(t="Self-built live state", s="Flink into OpenSearch, Cassandra", name="Flink keeping live state in OpenSearch or Cassandra", title="Self-built live state",
                          edges={"e_flink_rtce": dict(title="Flink keeps live state in a serving engine", text="Flink jobs on Confluent Platform update the current state in OpenSearch or Cassandra in watsonx.data as each event arrives."),
                                 "e_rtce_orch": dict(title="Live state to agents through MCP tools", text="Agents in watsonx Orchestrate read the current state through MCP tools that you expose over the serving engine.")},
                          text="Self-managed design option, not a product: Flink on Confluent Platform keeps current state in a serving engine such as OpenSearch or Cassandra in watsonx.data, and agents reach it through MCP tools in watsonx Orchestrate. It is more to build and run.",
                          src=["cp", "wxd"])),
    "mdm": dict(runs="both", text="SaaS, on premises or hybrid.", src=["mdm"]),
    "gov": dict(runs="both", text="As a Service, or on premises as software.", src=["gov"]),
    "orch": dict(runs="both", text="SaaS on IBM Cloud, AWS and AWS GovCloud, or on premises through IBM Software Hub, with feature parity for almost all features.", src=["orch2", "orch"]),
    "osai": dict(runs="both", text="Self-managed on any supported OpenShift, on premises or in the cloud, or as a Red Hat-managed cloud service.", src=["osai"]),
    "bob": dict(runs="both", text="SaaS, or self-hosted on Red Hat OpenShift since 24 September 2026, including air-gapped environments. Self-hosted deployment is sales-led.", src=["bob"]),
    "sc": dict(runs="both", text="Part of IBM Concert, which supports self-hosted and managed SaaS deployments from version 3.0.1.1.", src=["concert"]),
    "vault": dict(runs="both", text="Vault Enterprise self-managed, or HCP Vault Dedicated, run by HashiCorp on AWS or Azure.", src=["vault", "hcpv"]),
    "guard": dict(runs="both", text="SaaS or client-managed.", src=["gdsc"]),
    "int": dict(runs="both", text="IBM-managed SaaS, or self-managed software on containers and virtual machines.", src=["integ"]),
    "cortex": dict(runs="both", text="Full capability on premises, in private cloud or in public cloud.", src=["cortex"]),
}

NODE = {}
for k in ["p_dint", "di_cat", "di_dq", "di_lin", "di_dpr", "di_dph"]: NODE[k] = "wdi"
NODE["di_mcp"] = "wdi_mcp"
for k in ["p_int", "in_rep", "in_batch", "in_stream", "in_udi", "in_obs", "in_remote"]: NODE[k] = "wxi"
for k in ["p_cf", "cf_conn", "cf_kafka", "cf_flink", "cf_sr"]: NODE[k] = "cf"
NODE["cf_tf"] = "tf"; NODE["cf_rtce"] = "rtce"
for k in ["p_mdm", "mdm_match", "mdm_ent"]: NODE[k] = "mdm"
for k in ["p_wxd", "wx_ice", "wx_milvus", "wx_obj", "wx_ext", "wx_presto", "wx_spark", "wx_db2", "wx_os", "wx_meta", "wx_zones", "wx_gold"]: NODE[k] = "wxd"
for k in ["p_gov", "gv_inv", "gv_eval", "gv_guard", "gv_risk"]: NODE[k] = "gov"
for k in ["p_orch", "or_agents", "or_cp", "or_mcp", "or_guard"]: NODE[k] = "orch"
for k in ["m_osai", "p_osai", "ai_reg", "ai_serve", "ai_wb"]: NODE[k] = "osai"
NODE.update(b_bob="bob", b_sc="sc", b_vault="vault", b_guard="guard", pe_int="int", p_cc="cortex")


def payload():
    src = {k: [v[0], v[1]] for k, v in S.items()}
    return {"checked": CHECKED, "src": src, "p": P, "node": NODE, "step": STEP}


def payload_js():
    return json.dumps(payload(), ensure_ascii=False).replace("</", "<\\/")

# Deployment notes for the whiteboard's decision guides: step id -> (text, source keys)
STEP = {
    "back-2": ("Seconds-fresh data comes from Kafka and Flink, managed in Confluent Cloud or self-managed with Confluent Platform. The Real-Time Context Engine that serves live state to agents is Confluent Cloud only; self-managed, Flink can keep that state in OpenSearch or Cassandra in watsonx.data.", ["cp", "rtce", "wxd"]),
    "back-3": ("Agents reach data through MCP. The SaaS editions of watsonx.data and watsonx.data intelligence include managed MCP servers; with the software editions, you run the servers in your own environment.", ["adi"]),
    "back-4": ("Query in place works both ways. watsonx.data as a Service reads Confluent Tableflow and IBM Netezza Nexus tables as external platforms, Spark reads Databricks Unity Catalog tables, and other engines read watsonx.data tables through its Iceberg REST catalog. The Tableflow and Netezza Nexus integrations are documented for the SaaS edition.", ["mds"]),
    "back-5": ("watsonx.data runs OpenSearch for search and retrieval and Apache Cassandra for operational applications, next to Presto, Spark and Milvus.", ["wxd"]),
    "back-7": ("Tableflow is Confluent Cloud only and is not offered in every region; the AWS UAE region (me-central-1) is one without it. Self-managed, the Apache Iceberg Sink Connector on Kafka Connect writes topics into watsonx.data through its Iceberg REST catalog, and you take on schema evolution, CDC handling and table maintenance.", ["tf", "regions", "icesink", "mds"]),
    "trust-2": ("HashiCorp Vault runs self-managed as Vault Enterprise, or as HCP Vault Dedicated on AWS or Azure. IBM Guardium Data Security Center runs as SaaS or client-managed.", ["vault", "hcpv", "gdsc"]),
    "trust-4": ("IBM Bob runs as SaaS or self-hosted on Red Hat OpenShift, including air-gapped environments. IBM Concert, which includes Secure Coder, supports self-hosted and SaaS deployments.", ["bob", "concert"]),
    "trust-5": ("The watsonx services on this board run as SaaS or as software on IBM Software Hub. On premises, IBM Fusion HCI with IBM Storage Ceph provides object storage, and IBM Sovereign Core adds a customer-operated control plane with continuous compliance evidence.", ["fabric", "orch", "sov"]),
}
S["sov"] = ("IBM Sovereign Core", "https://www.ibm.com/products/sovereign-core")
