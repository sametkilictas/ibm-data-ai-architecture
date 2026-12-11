"""Whiteboard board: the full architecture's containers and routes, with OpenShift AI and an OpenShift infrastructure layer added."""
import copy, sys, pathlib
_here = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_here.parent))
import model as A

W, H = 1370, 1510
DY = 70
N = copy.deepcopy(A.NODES)
for k, n in N.items():
    if n["y"] >= 1050: n["y"] += DY
# consumers: split the business row and add partners and automated actions
N["p_people"]["h"] = 240
N["pe_biz"].update(w=177, t="Apps, business users", s="APIs, portals, agent chat")
N["pe_share"] = dict(x=1127, y=942, w=177, h=50, t="Partners, regulators", s="agreed data feeds", k="g", p="p_people", c=False)
N["pe_act"] = dict(x=938, y=1004, w=177, h=50, t="Automated actions", s="alerts, blocks, reroutes", k="g", p="p_people", c=False)
N["pe_int"].update(x=1127, y=1004, w=177, h=50)
# sources
N["src_crm"].update(t="Business apps", s="CRM, ERP, SaaS")
N["src_legacy"] = dict(x=20, y=446, w=170, h=52, t="Existing platforms", s="warehouses, data lakes", k="src", p=None, c=False)
# Optional parts: in the designer's catalogue only. No whiteboard step draws them and the full architecture does not show them.
OPTIONAL = ["p_ba", "ba_wf", "ba_dec"]
N["p_ba"] = dict(x=1420, y=930, w=260, h=112, t="Business automation", s="Optional: workflows and decisions", k="data", p=None, c=True)
N["ba_wf"] = dict(x=1432, y=980, w=112, h=50, t="Workflow", s="human tasks", k="g", p="p_ba", c=False)
N["ba_dec"] = dict(x=1556, y=980, w=112, h=50, t="Decisions", s="business rules", k="g", p="p_ba", c=False)
N["src_partner"] = dict(x=20, y=642, w=170, h=52, t="Partner, open data", s="files, APIs", k="src", p=None, c=False)
# lakehouse engines

N["wx_ext"]["s"] = "query in place, zero copy"
N["wx_presto"]["s"] = "SQL, federation"
# models: OpenShift AI as its own container
for k in ("p_models", "m_osai", "m_3p"): N.pop(k)
N["p_models"] = dict(x=20, y=1120, w=640, h=190, t="Models", s="Registered and evaluated before agents use them", k="g", p=None, c=True)
N["p_osai"] = dict(x=32, y=1172, w=470, h=126, t="Red Hat OpenShift AI", s="your own model platform", k="ai", p="p_models", c=True)
N["ai_reg"] = dict(x=44, y=1228, w=146, h=58, t="Catalog, registry", s="models, versions", k="g", p="p_osai", c=False)
N["ai_serve"] = dict(x=200, y=1228, w=146, h=58, t="Model serving", s="vLLM on GPU nodes", k="m", p="p_osai", c=False)
N["ai_wb"] = dict(x=356, y=1228, w=134, h=58, t="Workbenches", s="train, tune, pipelines", k="g", p="p_osai", c=False)
N["m_3p"] = dict(x=514, y=1172, w=134, h=126, t="Third-party", s="models on AWS,\nAzure, open weights", k="g", p="p_models", c=False)
# build and secure
N["p_build"].update(x=684, y=1120, w=632, h=190)
N["b_bob"].update(x=696, y=1168, w=196, h=56)
N["b_sc"].update(x=904, y=1168, w=196, h=56)
N["b_vault"].update(x=1112, y=1168, w=192, h=56)
N["b_guard"].update(x=696, y=1236, w=608, h=56, t="IBM Guardium Data Security Center", s="data and AI security posture, detection and response")
# infrastructure slab replaces the strip
N.pop("p_ocp")
SLAB = dict(y0=1350, y1=1450, y2=1492, x0=20, x1=1316, skew=40)
CUBES = [("inf_hub", "IBM Software Hub", "installs, upgrades services"), ("inf_ocp", "Red Hat OpenShift", "containers, operators"),
         ("inf_cpu", "Compute nodes", "pipelines, engines, apps"), ("inf_gpu", "GPU nodes", "NVIDIA, AMD, Intel Gaudi"),
         ("inf_sto", "Storage", "Fusion, Storage Ceph"), ("inf_net", "Network, identity", "egress rules, sign-on")]
for i, (k, t, s) in enumerate(CUBES):
    cx = 128 + 216 * i
    N[k] = dict(x=cx - 100, y=1356, w=200, h=94, t=t, s=s, k="cube", p="p_infra", c=False, cx=cx)
N["p_infra"] = dict(x=20, y=1350, w=1336, h=142, t="Red Hat OpenShift infrastructure", s="", k="slab", p=None, c=True)
SLAB_NOTE = "The same stack runs on premises, on IBM Cloud, AWS or Azure, or disconnected with a mirror registry. IBM Sovereign Core adds a customer-operated control plane for sovereign environments."

CYL = {"wx_ice", "wx_obj", "wx_milvus", "cf_kafka", "mdm_ent", "wx_zones", "wx_gold"}

E = {}
for k, e in A.EDGES.items():
    E[k] = dict(pts=[list(p) for p in e["pts"]], ends=e["ends"], title=e["title"])
E["e_models_gov"]["pts"] = [[110, 1120], [110, 1002]]
E["e_models_gov"]["ends"] = ["p_models", "ai_reg", "m_3p", "gv_inv", "gv_eval"]
E["e_models_orch"]["pts"] = [[470, 1120], [470, 1002]]
E["e_models_orch"]["ends"] = ["p_models", "ai_serve", "m_3p", "or_agents"]
E["e_wxd_people"]["ends"] = ["wx_presto", "wx_spark", "wx_milvus", "wx_os", "pe_bi", "pe_ds", "pe_biz"]
E["e_legacy_ext"] = dict(pts=[[190, 472], [232, 472], [232, 452], [872, 452], [872, 556], [926, 556]], ends=["src_legacy", "wx_ext"], title="Existing platforms queried in place")
E["e_share"] = dict(pts=[[1340, 170], [1340, 967], [1304, 967]], ends=["di_dph", "pe_share"], title="Data products delivered to partners and regulators")
E["e_zones"] = dict(pts=[[1116, 690], [1116, 726]], ends=["wx_zones", "wx_gold"], title="Refined tables become curated tables")
FK = dict(e_db_rep="m", e_cc_udi="h", e_evt_conn="s", e_z_dg="m", e_crm_mdm="m", e_cf1="s", e_cf2="s", e_cf3="s", e_flink_rtce="s",
          e_int_ice="h", e_int_milvus="h", e_tf_ext="z", e_mdm_gold="m", e_read="v", e_read1="v", e_read2="v", e_read3="v",
          e_int_lin="meta", e_wxd_lin="meta", e_rules="pol", e_dph="meta", e_dmcp_orch="meta", e_rtce_orch="meta", e_mdm_orch="v",
          e_wxd_people="v", e_orch_wxd="v", e_orch_people="v", e_gov_orch="meta", e_cc_orch="meta", e_models_gov="meta",
          e_models_orch="v", e_legacy_ext="f", e_share="v", e_zones="h",
          e_int_dw="m", e_dw_wxd="z", e_dint_dw="meta", e_rules_dv="pol", e_dv_wxd="f", e_dv_dw="f", e_dv_people="v", e_dw_bi="v", e_wxd_bi="v", e_bi_people="v")
for k in E: E[k]["k"] = FK[k]
FRESH = {"pe_bi": "h", "pe_ds": "h", "pe_share": "h", "or_agents": "m", "pe_biz": "s", "pe_act": "s"}
