"""Dated and versioned claims the pages make, each with its source, the day it was checked and the day to check it again.

The full architecture prints the source beside each decision and dated tour step, and lists every fact in its
"Facts and sources" section. scripts/check_links.py reports the facts whose review day has passed, so the monthly
link check also says which claims to read again.

status: "ga" generally available, "preview", "doc" a statement in the vendor's documentation, "fact" a dated event.
since: the date the pages quote, exactly as they print it. review: defaults to 90 days after the check.
"""
import datetime

CHECK = "2026-12-07"
STATUS = {"ga": "Generally available", "preview": "Preview", "doc": "Vendor documentation", "fact": "Dated event"}


def _later(iso, days):
    return (datetime.date.fromisoformat(iso) + datetime.timedelta(days=days)).isoformat()


FACTS = {}


def F(key, claim, status, src, since=None, checked=CHECK, review=None, days=90, note=None):
    assert key not in FACTS and status in STATUS and src, key
    FACTS[key] = dict(claim=claim, status=status, src=src, since=since, checked=checked, review=review or _later(checked, days), note=note)


IBM = "https://www.ibm.com"
F("confluent", "IBM completed its acquisition of Confluent.", "fact", since="17 March 2026",
  src=[("IBM completes acquisition of Confluent, IBM Newsroom", "https://newsroom.ibm.com/2026-03-17-ibm-completes-acquisition-of-confluent,-making-real-time-data-the-engine-of-enterprise-ai-and-agents")])
F("tableflow", "Tableflow runs in Confluent Cloud only, and builds each table from the topic's schema in Schema Registry.", "doc",
  src=[("Tableflow in Confluent Cloud, Confluent documentation", "https://docs.confluent.io/cloud/current/topics/tableflow/overview.html")])
F("regions", "Confluent Cloud offers Tableflow and Flink on Azure UAE North, AWS Bahrain and Google Cloud Dammam, and neither on AWS UAE (me-central-1), which takes no new customers.", "doc", days=30,
  src=[("Confluent Cloud regions and availability, Confluent documentation", "https://docs.confluent.io/cloud/current/get-started/regions.html")])
F("rtce", "The Real-Time Context Engine is a fully managed Confluent Cloud service that serves current data from Kafka topics to agents over MCP.", "doc",
  src=[("Real-Time Context Engine in Confluent Intelligence, Confluent documentation", "https://docs.confluent.io/cloud/current/ai/confluent-intelligence/overview.html")])
F("datagate", "IBM Data Gate for Confluent is a Kafka Connect source connector for Confluent Platform. Version 1.1 does not support Confluent Cloud deployments.", "doc",
  src=[("IBM Data Gate for Confluent, IBM", IBM + "/products/data-gate-for-confluent"),
       ("Overview of Data Gate for Confluent 1.1, IBM Docs", IBM + "/docs/en/dg-for-confluent/1.1.0?topic=overview-data-gate-confluent")])
F("clink", "Cluster Linking mirrors topics from a Confluent Platform cluster to a Confluent Cloud cluster.", "doc",
  src=[("Cluster Linking for Confluent Platform, Confluent documentation", "https://docs.confluent.io/platform/current/multi-dc-deployments/cluster-linking/index.html")])
F("wxd_tableflow", "watsonx.data reads Tableflow tables in place with Spark and Presto: the software from version 2.3, and watsonx.data as a Service, which adds a built-in Confluent data source in 2.4.2.", "doc", since="September 2026",
  src=[("What's new for watsonx.data as a Service, IBM Docs", "https://dataplatform.cloud.ibm.com/docs/content/wsj/wx-data/whats_new-wdp.html?context=wxd&audience=wdp"),
       ("What's new in watsonx.data 2.3.x software, IBM Docs", IBM + "/docs/en/watsonxdata/standard/2.3.x?topic=overview-whats-new-in-watsonxdata")])
F("presto_conn", "The watsonx.data Presto connection is required for the integration with watsonx.data intelligence, so that masking and protection rules apply in watsonx.data.", "doc",
  src=[("IBM watsonx.data Presto connection, IBM Software Hub 5.4 Docs", IBM + "/docs/en/cloud-paks/cp-data/5.4.x?topic=connectors-watsonxdata-presto-connection")])
F("masking", "After source data in watsonx.data changes, masked assets can appear unmasked until the rules are reapplied.", "doc",
  src=[("Masking watsonx.data assets in watsonx.data intelligence, IBM Docs", IBM + "/docs/en/DSXDOC/wsj/governance/wkc-wxd-integration.html")])
F("openlineage", "watsonx.data integration and watsonx.data emit OpenLineage events at run time.", "doc", since="March 2026",
  src=[("OpenLineage producers in watsonx.data and watsonx.data integration, IBM", IBM + "/new/announcements/openlineage-for-a-unified-lineage-view-across-structured-and-unstructured-data-to-enable-explainable-ai")])
F("mdm_name", "IBM Match 360 became IBM Master Data Management with version 2.3.", "fact", since="February 2026",
  src=[("From Match 360 to IBM Master Data Management, IBM Community", "https://community.ibm.com/community/user/blogs/lin-alzein/2026/02/06/from-match-360-to-ibm-master-data-management")])
F("mdm_needs", "IBM lists watsonx.data intelligence as a required service for IBM Master Data Management: profiling, automapping, data quality workflows and governance do not work without it, and its other capabilities do.", "doc",
  src=[("Managing master data with IBM Master Data Management, IBM Docs", IBM + "/docs/en/DSXDOC/wsj/mdm/getting-started.html"),
       ("Troubleshooting IBM Master Data Management, IBM Docs", IBM + "/docs/en/DSXDOC/wsj/troubleshoot/troubleshoot-match360.html")])
F("cortex", "IBM Content Cortex is generally available.", "ga", since="26 June 2026",
  src=[("GA of IBM Content Cortex 26.0.0, IBM Community", "https://community.ibm.com/community/user/blogs/marel-osterwald/2026/06/26/ga-of-ibm-content-cortex-2600")])
F("cortex_saas", "IBM Content Cortex SaaS is generally available.", "ga", since="15 September 2026",
  src=[("IBM Content Cortex SaaS, product lifecycle, IBM Support", IBM + "/support/pages/node/7287508")])
F("cortex_ai", "Content Cortex extends retention, deletion and permissions to the AI-derived data it manages, and ships MCP servers.", "doc",
  src=[("IBM Content Cortex, IBM", IBM + "/products/content-cortex")])
F("external_models", "External models enter the watsonx.governance inventory through the API or the Python client.", "doc",
  src=[("Governing external models, watsonx.governance, IBM Docs", IBM + "/docs/en/DSXDOC/wsj/analyze-data/xgov-external-models.html")])
F("gov_orch", "IBM previewed an integration that links watsonx Orchestrate agent activity to risks and controls in watsonx.governance.", "preview", since="Think 2026",
  src=[("From AI governance to AI assurance at Think 2026, IBM", IBM + "/think/insights/ai-governance-to-assurance-what-we-shared-think-2026")])
F("control_plane", "The agentic control plane in watsonx Orchestrate runs on IBM Cloud and AWS, and on premises with IBM Software Hub 5.4.", "doc", since="June 2026",
  src=[("Introducing the agentic control plane, watsonx Orchestrate, IBM", IBM + "/new/announcements/introducing-the-agentic-control-plane"),
       ("Enabling the control plane agent, IBM Software Hub 5.4 Docs", IBM + "/docs/en/software-hub/5.4.x?topic=setup-optional-enabling-control-plane-agent")])
F("bob", "IBM Bob is generally available.", "ga", since="28 April 2026",
  src=[("Introducing IBM Bob, IBM Newsroom", "https://newsroom.ibm.com/2026-04-28-introducing-ibm-bob-ai-development-partner-that-takes-enterprises-from-ai-assisted-coding-to-production-ready-software")])
F("bob_modes", "Bob 2 has Agent, Plan and Ask modes.", "ga", since="June 2026",
  src=[("Bob V2 release announcement, IBM Bob", "https://bob.ibm.com/blog/bob-v2-release-announcement")])
F("bob_self", "IBM Bob can be self-hosted on Red Hat OpenShift, including air-gapped environments.", "ga", since="24 September 2026",
  src=[("Run Bob on your own infrastructure, IBM Bob", "https://bob.ibm.com/blog/september-2026-release/")])
F("bob_lineage", "IBM demonstrates Bob querying lineage in watsonx.data intelligence for impact analysis.", "doc",
  src=[("watsonx.data intelligence demo library, IBM", IBM + "/products/watsonx-data-intelligence/demo-library")])
F("secure_coder", "IBM Concert Secure Coder ships in IBM Concert. IBM's release notes list it from version 3.0.0, and its IDE extension for Visual Studio Code, Cursor and IBM Bob from version 3.0.1.1.", "ga",
  note="IBM announced it as a public preview in May 2026.",
  src=[("IBM Concert 3.1 release notes, IBM Docs", IBM + "/docs/en/concert/3.1.x?topic=release-notes"),
       ("What's new in IBM Concert, IBM Docs", IBM + "/docs/en/concert/3.1.x?topic=notes-whats-new"),
       ("Announcing IBM Concert Secure Coder, IBM", IBM + "/new/announcements/announcing-ibm-concert-secure-coder-bringing-security-to-the-moment-code-is-written")])
F("vault", "IBM Software Hub reads connection credentials from HashiCorp Vault as an external vault, and an administrator can require secrets for connections.", "doc",
  src=[("Managing secrets and vaults, IBM Software Hub 5.4 Docs", IBM + "/docs/SSNFH6_5.4.x/hub/admin/vaults.html")])
F("survey", "A survey cited in IBM's watsonx.data integration solution brief found that 87% of organizations use three or more data integration tools.", "doc",
  src=[("watsonx.data integration solution brief, IBM", IBM + "/downloads/documents/sa-ar/1379d32d17daea05")])


# The product each claim is about. The facts page groups and filters by it.
PRODUCT = {
    "IBM Confluent": ["confluent", "tableflow", "regions", "rtce", "datagate", "clink"],
    "watsonx.data": ["wxd_tableflow", "presto_conn"],
    "watsonx.data integration": ["openlineage", "survey"],
    "watsonx.data intelligence": ["masking"],
    "IBM Master Data Management": ["mdm_name", "mdm_needs"],
    "IBM Content Cortex": ["cortex", "cortex_saas", "cortex_ai"],
    "watsonx.governance": ["external_models", "gov_orch"],
    "watsonx Orchestrate": ["control_plane"],
    "IBM Bob": ["bob", "bob_modes", "bob_self", "bob_lineage"],
    "IBM Concert": ["secure_coder"],
    "HashiCorp Vault": ["vault"],
}
for _p, _keys in PRODUCT.items():
    for _k in _keys:
        assert "product" not in FACTS[_k], _k
        FACTS[_k]["product"] = _p
assert all("product" in f for f in FACTS.values()), [k for k, f in FACTS.items() if "product" not in f]


def links(keys):
    """(title, url) pairs for these facts, without repeats."""
    out = []
    for k in keys:
        for s in FACTS[k]["src"]:
            if s not in out:
                out.append(s)
    return out


def due(today=None):
    """Facts whose review day has passed: [(key, fact)]."""
    today = today or datetime.date.today().isoformat()
    return [(k, f) for k, f in FACTS.items() if f["review"] < today]
