"""Where each part can run: managed cloud, self-managed, or both. Facts checked against vendor pages on CHECKED."""
import json

from changes import human
from facts import CHECK

CHECKED = human(CHECK)  # the day the vendor facts were last read: set it in facts.py

S = {
    "wxd": ("IBM watsonx.data", "https://www.ibm.com/products/watsonx-data"),
    "wxd_new": ("What's new for watsonx.data as a Service, IBM Docs", "https://dataplatform.cloud.ibm.com/docs/content/wsj/wx-data/whats_new-wdp.html?context=wxd&audience=wdp"),
    "wxd_23": ("What's new in watsonx.data 2.3.x software, IBM Docs", "https://www.ibm.com/docs/en/watsonxdata/standard/2.3.x?topic=overview-whats-new-in-watsonxdata"),
    "fabric": ("Feature differences between Data Fabric deployments, IBM Docs", "https://www.ibm.com/docs/en/watsonx/wdi/saas?topic=experience-feature-differences-between-data-fabric-deployments"),
    "adi": ("Agentic Data Intelligence in self-managed environments, IBM", "https://www.ibm.com/new/announcements/agentic-data-intelligence-is-now-available-in-ibm-watsonx-data-intelligence-software"),
    "cp": ("Confluent Platform documentation", "https://docs.confluent.io/platform/current/overview.html"),
    "cf_ibm": ("IBM Confluent", "https://www.ibm.com/products/confluent"),
    "clink": ("Cluster Linking for Confluent Platform, Confluent documentation", "https://docs.confluent.io/platform/current/multi-dc-deployments/cluster-linking/index.html"),
    "tf": ("Tableflow in Confluent Cloud", "https://docs.confluent.io/cloud/current/topics/tableflow/overview.html"),
    "regions": ("Confluent Cloud regions and availability", "https://docs.confluent.io/cloud/current/get-started/regions.html"),
    "icesink": ("Apache Iceberg Sink Connector, Confluent Hub", "https://www.confluent.io/hub/iceberg/iceberg-kafka-connect"),
    "mds": ("watsonx.data 2.1: open catalog with the Iceberg REST Catalog API, IBM", "https://www.ibm.com/new/announcements/a-new-era-in-data-governance-and-dataops-with-ibm-watsonx-data-2-1"),
    "rtce": ("Real-Time Context Engine, Confluent", "https://www.confluent.io/product/real-time-context-engine/"),
    "dgc": ("IBM Data Gate for Confluent", "https://www.ibm.com/products/data-gate-for-confluent"),
    "dgc_doc": ("Overview of Data Gate for Confluent 1.1, IBM Docs", "https://www.ibm.com/docs/en/dg-for-confluent/1.1.0?topic=overview-data-gate-confluent"),
    "mdm": ("IBM Master Data Management", "https://www.ibm.com/products/match-360"),
    "gov": ("watsonx.governance model governance", "https://www.ibm.com/products/watsonx-governance/model-governance"),
    "orch": ("Feature parity for watsonx Orchestrate, IBM Docs", "https://www.ibm.com/docs/en/watsonx/watson-orchestrate/current?topic=orchestrate-feature-parity-between-deployments"),
    "orch2": ("How customers build practical agentic AI with watsonx Orchestrate, IBM", "https://www.ibm.com/new/announcements/how-customers-build-practical-agentic-ai-with-ibm-watsonx-orchestrate"),
    "orchcp": ("Introducing the agentic control plane, watsonx Orchestrate, IBM", "https://www.ibm.com/new/announcements/introducing-the-agentic-control-plane"),
    "orchcp_hub": ("Enabling the control plane agent, IBM Software Hub 5.4 Docs", "https://www.ibm.com/docs/en/software-hub/5.4.x?topic=setup-optional-enabling-control-plane-agent"),
    "osai": ("Red Hat OpenShift AI supported configurations", "https://access.redhat.com/articles/rhoai-supported-configs"),
    "bob": ("Run Bob on your own infrastructure, IBM Bob", "https://bob.ibm.com/blog/september-2026-release/"),
    "concert": ("What's new in IBM Concert, IBM Docs", "https://www.ibm.com/docs/en/concert/3.1.x?topic=notes-whats-new"),
    "concert_rn": ("IBM Concert 3.1 release notes, IBM Docs", "https://www.ibm.com/docs/en/concert/3.1.x?topic=release-notes"),
    "vault": ("Understand available Vault editions, HashiCorp", "https://developer.hashicorp.com/vault/tutorials/get-started/available-editions"),
    "hcpv": ("HCP Vault Dedicated tiers and features, HashiCorp", "https://developer.hashicorp.com/hcp/docs/vault/get-started/deployment-considerations/tiers-and-features"),
    "gdsc": ("Protect data anywhere with IBM Guardium Data Security Center, IBM", "https://mediacenter.ibm.com/media/Protect+data+anywhere+with+IBM+Guardium+Data+Security+Center/1_m03tzn9j/22693771"),
    "integ": ("IBM Integration", "https://www.ibm.com/products/webmethods-hybrid-integration"),
    "cortex": ("IBM Content Cortex", "https://www.ibm.com/products/content-cortex"),
    "cortex_saas": ("IBM Content Cortex SaaS, product lifecycle, IBM Support", "https://www.ibm.com/support/pages/node/7287508"),
}

# Where Confluent Cloud offers Tableflow and Flink near the UAE and Saudi Arabia, read from Confluent's region list on CHECKED.
REGIONS = (f"On {CHECKED}, Confluent's region list showed Tableflow and Flink on Azure UAE North, AWS Bahrain (me-south-1) and Google Cloud Dammam (me-central2), "
           "and neither on AWS UAE (me-central-1), where Confluent Cloud also takes no new customers.")

# runs: "both", "cloud" (a managed service only) or "self" (software you run, not offered as a service).
# lead: replaces the standard first line of the details. ed: features differ between the SaaS and software editions.
# alt: what replaces a cloud-only part when the stack is self-managed. An alt edge can carry its own points and ends.
P = {
    "wxd": dict(runs="both", text="As a Service, or as software you run on premises or in your own cloud account.", src=["wxd"]),
    "wxd_ext": dict(runs="both", ed=True, text="Zero-copy access to Confluent Tableflow tables with Spark and Presto is documented for the software from version 2.3 and for watsonx.data as a Service. "
                    "The built-in Confluent data source (2.4.2) and the IBM Netezza Nexus integration (2.4.3) are documented for watsonx.data as a Service.", src=["wxd_23", "wxd_new"]),
    "wdi": dict(runs="both", text="As a Service on IBM Cloud and AWS, or as software on IBM Software Hub.", src=["fabric"]),
    "wdi_mcp": dict(runs="both", ed=True, text="A managed MCP server comes with the SaaS edition. With the software, Agentic Data Intelligence runs self-managed.", src=["adi"]),
    "wxi": dict(runs="both", text="As a Service on IBM Cloud and AWS, or as software on IBM Software Hub.", src=["fabric"]),
    "cf": dict(runs="both", text="Fully managed in Confluent Cloud, or self-managed with Confluent Platform, including Flink.", src=["cp"]),
    "cf_all": dict(runs="both", ed=True, text="Fully managed in Confluent Cloud, or on premises with Confluent Platform, including Flink. Not every component runs on premises: "
                   "Tableflow and the Real-Time Context Engine are Confluent Cloud only, and each has a self-managed route here. For private environments IBM also lists Confluent Private Cloud and WarpStream.",
                   src=["cp", "cf_ibm", "tf", "rtce"]),
    "dg": dict(runs="self", lead="Self-managed, with Confluent Platform.",
               text="A Kafka Connect source connector for Confluent Platform. IBM's documentation for version 1.1 says Confluent Cloud deployments are not currently supported. "
                    "To use its topics with a Confluent Cloud service such as Tableflow, mirror them to a cloud cluster with Cluster Linking.", src=["dgc", "dgc_doc", "clink"]),
    "tf": dict(runs="cloud", name="Tableflow", text="Confluent Cloud only: not available for Confluent Platform. It is also not offered in every region. " + REGIONS,
               src=["tf", "regions"],
               alt=dict(t="Iceberg sink", s="Kafka Connect", name="the Apache Iceberg Sink Connector", title="Apache Iceberg Sink Connector",
                        edges={"e_cf3": dict(title="Topics to the Iceberg sink connector", text="Kafka Connect reads each topic and hands its records to the Apache Iceberg Sink Connector, running on your own Connect workers."),
                               "e_tf_ext": dict(title="The connector writes Iceberg tables into watsonx.data", label="writes Iceberg",
                                                pts=[[794, 540], [906, 540], [906, 362], [926, 362]], ends=["cf_tf", "wx_ice"],
                                                text="The connector writes data files and commits them to Iceberg tables registered in watsonx.data's Iceberg REST catalog. The data now lives in watsonx.data storage: a copy that you maintain, where Tableflow's tables are read in place.")},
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
    "orch_cp": dict(runs="both", text="On IBM Cloud and AWS since June 2026, and on premises with IBM Software Hub 5.4.", src=["orchcp", "orchcp_hub"]),
    "osai": dict(runs="both", text="Self-managed on any supported OpenShift, on premises or in the cloud, or as a Red Hat-managed cloud service.", src=["osai"]),
    "bob": dict(runs="both", text="SaaS, or self-hosted on Red Hat OpenShift since 24 September 2026, including air-gapped environments. Self-hosted deployment is sales-led.", src=["bob"]),
    "sc": dict(runs="both", text="Part of IBM Concert, which supports self-hosted and managed SaaS deployments from version 3.0.1.1.", src=["concert_rn", "concert"]),
    "vault": dict(runs="both", text="Vault Enterprise self-managed, or HCP Vault Dedicated, run by HashiCorp on AWS or Azure.", src=["vault", "hcpv"]),
    "guard": dict(runs="both", text="SaaS or client-managed.", src=["gdsc"]),
    "int": dict(runs="both", text="IBM-managed SaaS, or self-managed software on containers and virtual machines.", src=["integ"]),
    "cortex": dict(runs="both", text="IBM Content Cortex SaaS has been generally available since 15 September 2026. The software offers full capability on premises, in private cloud or in public cloud.", src=["cortex_saas", "cortex"]),
}

# Data warehouses, and reporting and planning.
S.update({
    "dv_doc": ("Data Virtualization, IBM Docs", "https://www.ibm.com/docs/en/ws-and-kc?topic=rules-authorization-model-views"),
    "dv_saas": ("What's new, Cloud Pak for Data as a Service, IBM Docs", "https://dataplatform.cloud.ibm.com/docs/content/wsj/getting-started/whats-new.html?context=cpdaas&audience=wdp"),
    "dv_hub": ("Data Virtualization on IBM Software Hub, IBM Docs", "https://www.ibm.com/docs/en/software-hub/5.4.x?topic=services-data-virtualization"),
    "ba_doc": ("Cloud Pak for Business Automation on Red Hat OpenShift, IBM Docs", "https://www.ibm.com/docs/en/cloud-paks/cp-biz-automation/25.0.1?topic=started-getting-red-hat-openshift"),
    "db2wh": ("IBM Db2 Warehouse", "https://www.ibm.com/products/db2-warehouse"),
    "nz": ("IBM Netezza", "https://www.ibm.com/products/netezza"),
    "cog": ("IBM Cognos Analytics", "https://www.ibm.com/products/cognos-analytics"),
    "pa": ("IBM Planning Analytics", "https://www.ibm.com/products/planning-analytics"),
    "pa_local": ("Planning Analytics Local, IBM Docs", "https://www.ibm.com/docs/en/planning-analytics/2.1.0?topic=offerings-planning-analytics-local"),
    "pa_hub": ("Installing Planning Analytics on IBM Software Hub, IBM Docs", "https://www.ibm.com/docs/en/software-hub/5.1.x?topic=pa-installing"),
})
P.update({
    "dv": dict(runs="self", text="Runs on premises through IBM Software Hub and Cloud Pak for Data. In June 2026 IBM announced that the service on Cloud Pak for Data as a Service would be removed in October 2026.", src=["dv_hub", "dv_doc", "dv_saas"]),
    "ba": dict(runs="self", text="Software on Red Hat OpenShift, on premises or on the OpenShift services of IBM Cloud, AWS and Azure.", src=["ba_doc"]),
    "db2wh": dict(runs="both", text="As a service on AWS, or as software you run yourself.", src=["db2wh"]),
    "nz": dict(runs="both", text="An on-premises appliance, SaaS on AWS or Microsoft Azure, or in your own cloud account.", src=["nz"]),
    "dw_all": dict(runs="both", text="Both warehouses come as a service and in a form you run yourself.", src=["db2wh", "nz"]),
    "cog": dict(runs="both", text="IBM-hosted cloud, managed SaaS on AWS, containers on Kubernetes, or software on premises.", src=["cog"]),
    "pa": dict(runs="both", text="SaaS through the AWS and Azure marketplaces, Planning Analytics Local on Windows or Linux, or on IBM Software Hub.", src=["pa", "pa_local", "pa_hub"]),
    "bi_all": dict(runs="both", text="Both products come as a service and as software you run yourself.", src=["cog", "pa"]),
})
NODE = {}
for _k, _v in dict(p_ba="ba", ba_wf="ba", ba_dec="ba", p_dv="dv", dv_virt="dv", dv_push="dv", p_dw="dw_all", dw_db2="db2wh", dw_nz="nz", p_bi="bi_all", bi_cog="cog", bi_pa="pa").items(): NODE[_k] = _v
for k in ["p_dint", "di_cat", "di_dq", "di_lin", "di_dpr", "di_dph"]: NODE[k] = "wdi"
NODE["di_mcp"] = "wdi_mcp"
for k in ["p_int", "in_rep", "in_batch", "in_stream", "in_udi", "in_obs", "in_remote"]: NODE[k] = "wxi"
for k in ["cf_conn", "cf_kafka", "cf_flink", "cf_sr"]: NODE[k] = "cf"
NODE["p_cf"] = "cf_all"
NODE["cf_tf"] = "tf"; NODE["cf_rtce"] = "rtce"; NODE["cf_dg"] = "dg"
for k in ["p_mdm", "mdm_match", "mdm_ent"]: NODE[k] = "mdm"
for k in ["p_wxd", "wx_ice", "wx_milvus", "wx_obj", "wx_presto", "wx_spark", "wx_db2", "wx_os", "wx_meta", "wx_zones", "wx_gold"]: NODE[k] = "wxd"
NODE["wx_ext"] = "wxd_ext"
for k in ["p_gov", "gv_inv", "gv_eval", "gv_guard", "gv_risk"]: NODE[k] = "gov"
for k in ["p_orch", "or_agents", "or_mcp", "or_guard"]: NODE[k] = "orch"
NODE["or_cp"] = "orch_cp"
for k in ["m_osai", "p_osai", "ai_reg", "ai_serve", "ai_wb"]: NODE[k] = "osai"
NODE.update(b_bob="bob", b_sc="sc", b_vault="vault", b_guard="guard", pe_int="int", p_cc="cortex")
for _k, _p in P.items():
    assert _p["runs"] in ("both", "cloud", "self"), _k
    for _s in _p["src"] + (_p["alt"]["src"] if _p.get("alt") else []): assert _s in S, (_k, _s)
for _k, _v in NODE.items(): assert _v in P, (_k, _v)


def payload():
    src = {k: [v[0], v[1]] for k, v in S.items()}
    return {"checked": CHECKED, "src": src, "p": P, "node": NODE, "step": STEP}


def payload_js():
    return json.dumps(payload(), ensure_ascii=False).replace("</", "<\\/")

# Deployment notes for the whiteboard's decision guides: step id -> (text, source keys)
STEP = {
    "back-2": ("Seconds-fresh data comes from Kafka and Flink, managed in Confluent Cloud or self-managed with Confluent Platform. The Real-Time Context Engine that serves live state to agents is Confluent Cloud only; self-managed, Flink can keep that state in OpenSearch or Cassandra in watsonx.data.", ["cp", "rtce", "wxd"]),
    "back-3": ("Agents reach data through MCP. The SaaS editions of watsonx.data and watsonx.data intelligence include managed MCP servers; with the software editions, you run the servers in your own environment.", ["adi"]),
    "back-4": ("Query in place works both ways. watsonx.data reads Confluent Tableflow tables in place with Spark and Presto, in the software from version 2.3 and as a Service. The built-in Confluent data source (2.4.2) and the IBM Netezza Nexus integration (2.4.3) are documented for watsonx.data as a Service. Other engines read watsonx.data tables through its Iceberg REST catalog.", ["wxd_23", "wxd_new", "mds"]),
    "back-5": ("watsonx.data runs OpenSearch for search and retrieval and Apache Cassandra for operational applications, next to Presto, Spark and Milvus.", ["wxd"]),
    "back-7": ("Tableflow is Confluent Cloud only and is not offered in every region. " + REGIONS + " Self-managed, the Apache Iceberg Sink Connector on Kafka Connect writes topics into watsonx.data through its Iceberg REST catalog, and you take on schema evolution, CDC handling and table maintenance. IBM Data Gate for Confluent publishes to Confluent Platform; Cluster Linking mirrors its topics to Confluent Cloud where a cloud service needs them.", ["tf", "regions", "icesink", "mds", "dgc_doc", "clink"]),
    "trust-2": ("HashiCorp Vault runs self-managed as Vault Enterprise, or as HCP Vault Dedicated on AWS or Azure. IBM Guardium Data Security Center runs as SaaS or client-managed.", ["vault", "hcpv", "gdsc"]),
    "trust-3": ("The agentic control plane in watsonx Orchestrate runs on IBM Cloud and AWS, and on premises with IBM Software Hub 5.4.", ["orchcp", "orchcp_hub"]),
    "trust-4": ("IBM Bob runs as SaaS or self-hosted on Red Hat OpenShift, including air-gapped environments. IBM Concert, which includes Secure Coder, supports self-hosted and SaaS deployments.", ["bob", "concert"]),
    "trust-5": ("The watsonx services on this board run as SaaS or as software on IBM Software Hub. On premises, IBM Fusion HCI with IBM Storage Ceph provides object storage, and IBM Sovereign Core adds a customer-operated control plane with continuous compliance evidence.", ["fabric", "orch", "sov"]),
}
S["sov"] = ("IBM Sovereign Core", "https://www.ibm.com/products/sovereign-core")
for _k, _v in STEP.items():
    for _s in _v[1]: assert _s in S, (_k, _s)
