"""Country selection: which rules apply where, and what each says about keeping data in the country.

Every card links an official government or regulator source. A card's residency class is one of:
  "in"   the text requires data or systems to be kept in the country (for the organisations it covers)
  "cond" the text allows data to leave the country only under conditions or with approval
  ""     the text sets no location rule, or none could be confirmed from the official text
rs says what an "in" rule covers: "store" (where data is kept) or "proc" (where it is kept and processed).
"""

CHECKED = "2026-12-11"

# code, name in the selector, name in sentences
COUNTRIES = [
    ("global", "Global", ""),
    ("ae", "UAE", "the UAE"),
    ("sa", "Saudi Arabia", "Saudi Arabia"),
    ("qa", "Qatar", "Qatar"),
    ("tr", "Türkiye", "Türkiye"),
    ("kw", "Kuwait", "Kuwait"),
    ("jo", "Jordan", "Jordan"),
    ("om", "Oman", "Oman"),
]
NAME = {c: n for c, n, _ in COUNTRIES}
CODES = [c for c, _, _ in COUNTRIES if c != "global"]

# Residency class of the cards that already existed, by their key in regs.U.
EXIST = {
    "pdpl": dict(res="cond"),
    "cbout": dict(res="in", rs="store"),
    "health": dict(res="in", rs="proc"),
    "ecc": dict(res="in", rs="store"),
    "sama": dict(res="in", rs="store"),
}
# Text added to existing cards so the card itself says what the mark means.
EXTRA = {
    "pdpl": " Personal data may leave the UAE for countries with adequate protection, or under the law's conditions (Articles 22 and 23).",
    "ecc": " Entities that use cloud or hosting must keep their information hosted and stored inside the Kingdom (control 4-2-3-3).",
    "sama": " In principle only cloud services located in Saudi Arabia may be used; cloud services outside the Kingdom need SAMA's explicit approval (3.4.3).",
}

U = {
 # Saudi Arabia
 "sa_pdpl": "https://sdaia.gov.sa/Documents/RegulationonPersonalDataEN.pdf",
 "sa_cscc": "https://cdn.nca.gov.sa/api/public/cms/files/f15af01c-dc59-4281-95e2-03a770655937_Critical-Systems-Cybersecurity-Controls.pdf",
 "sa_otcc": "https://nca.gov.sa/en/regulatory-documents/controls-list/otcc/",
 "sa_ccc": "https://nca.gov.sa/ccc-en.pdf",
 "sa_dga": "https://dga.gov.sa/en/regulatory-documents/Digital-government-policies",
 "sa_cstcloud": "https://www.cst.gov.sa/en/media-center/news/CITC-Launches-an-Updated-Version-of-the-Regulatory-Framework-for-Cloud-Computing",
 # Qatar
 "qa_pdppl": "https://ncsa.gov.qa/en/pages/personal-data-privacy-personal-data-privacy-protection-law",
 "qa_nia": "https://www.assurance.ncsa.gov.qa/sites/default/files/publications/policy/2023/NCSA_CSGA_%20National_Information_Assurance_Standard_En_V2.1_1.pdf",
 "qa_qcbcloud": "https://www.qcb.gov.qa/Documents/InformationSecurity/Cloud%20Computing%20Regulation.pdf",
 "qa_qcbdata": "https://www.qcb.gov.qa/Documents/InformationSecurity/Data%20Handling%20and%20Protection%20Regulation.pdf",
 "qa_qcbpsp": "https://www.qcb.gov.qa/Documents/InformationSecurity/Information%20and%20Cyber%20Security%20Regulation%20for%20PSPs.pdf",
 "qa_cra": "https://www.cra.gov.qa/en/Law-and-Regulations/Policies-and-Strategy/Cloud-Policy",
 "qa_csp": "https://qcert.ncsa.gov.qa/sites/default/files/public/documents/cs-csps_cloud_security_policy_eng_v1.3.pdf",
 "qa_adopt": "https://www.mcit.gov.qa/-/media/mcit/documents/guidelines/cloud-adoption-guidelines_en_final.pdf",
 # Türkiye
 "tr_kvkk": "https://www.kvkk.gov.tr/Icerik/2053/Yurtdisina-Aktarim",
 "tr_2019": "https://cbddo.gov.tr/en/presidential-circular-no-2019-12-on-information-security-measures",
 "tr_guide": "https://cdn.siberguvenlik.gov.tr/public/docs/bg_rehber.pdf",
 "tr_7545": "https://www.resmigazete.gov.tr/eskiler/2025/03/20250319-1.htm",
 "tr_bddk": "https://www.bddk.org.tr/Mevzuat/DokumanGetir/1063",
 "tr_tcmb": "https://mevzuat.gov.tr/anasayfa/MevzuatFihristDetayIframe?MevzuatTur=9&MevzuatNo=39081&MevzuatTertip=5",
 "tr_btk": "https://www.resmigazete.gov.tr/eskiler/2020/12/20201204-13.htm",
 "tr_epdk": "https://www.resmigazete.gov.tr/eskiler/2023/06/20230606-2.htm",
 "tr_health": "https://www.mevzuat.gov.tr/anasayfa/MevzuatFihristDetayIframe?MevzuatTur=7&MevzuatNo=32610&MevzuatTertip=5",
 # Kuwait
 "kw_dppr": "https://www.citra.gov.kw/sites/ar/Pages/DecisionsDetails.aspx?id=6",
 "kw_class": "https://www.citra.gov.kw/sites/en/LegalReferences/Data_Classification_Policy.pdf",
 "kw_gov": "https://e.gov.kw/sites/kgoenglish/Pages/ApplicationPages/Policies.aspx",
 "kw_cloudperm": "https://www.citra.gov.kw/sites/en/Pages/CategoriesParagraphs/AuthorizedCompaniesByCloudComputingServiceProviders.aspx",
 "kw_cbkcsf": "https://www.cbk.gov.kw/en/images/csf-feb-2020-1_v00_tcm10-148304.pdf",
 "kw_corf": "https://www.cbk.gov.kw/en/cbk-news/announcements-and-press-releases/press-releases/2025/12/202512031000-cbk-launches-the-cyber-operational-resilience-framework-for-local-banks-and",
 # Jordan
 "jo_pdpl": "https://www.modee.gov.jo/EBV4.0/Root_Storage/EN/1/PDP_Law_-_English_Version-_officail_translation.pdf",
 "jo_cyber": "https://ncsc.jo/ebv4.0/root_storage/ar/eb_list_page/cyber_security_law_no.16_of_2019_unofficial_translation.pdf",
 "jo_cicsc": "https://ncsc.jo/ebv4.0/root_storage/ar/eb_list_page/cicsc_controls_guidance-0.pdf",
 "jo_cbjcsf": "https://www.cbj.gov.jo/EBV4.0/Root_Storage/EN/CSF4JFSv1-0.pdf",
 "jo_cloud": "https://www.modee.gov.jo/ebv4.0/root_storage/en/eb_list_page/cloudpolicy-2020-english.pdf",
 "jo_class": "https://www.modee.gov.jo/EBV4.0/Root_Storage/EN/EB_List_Page/Data_management_and_classification_policy.pdf",
 # Oman
 "om_pdpl": "https://mtcit.gov.om/sectors/governance/personal",
 "om_cloudstd": "https://mtcit.gov.om/library-3/guidelines-documentation-7/standards-64/cloud-and-hosting-services-standard-263",
 "om_cloudfirst": "https://mtcit.gov.om/library-3/guidelines-documentation-7/circulars-66/cloud-computing-first-circular-1417",
 "om_cbo": "https://cbo.gov.om/fintechkipolicies",
 "om_tra113": "https://tra.gov.om/pdf/En1132009.pdf",
 "om_tracloud": "https://mtcit.gov.om/library-3/legislations-policies-8/policies-73/cloud-first-policy-1416",
}

ALL = ["cross", "banking", "telecom", "airport", "government", "energy", "health"]
EVERY = ["cross", "banking", "telecom", "airport", "energy", "health"]          # a general law, shown outside the government reading
CRIT = ["cross", "telecom", "airport", "government", "energy", "health"]       # public bodies and critical infrastructure

PRIV = ["di_dpr", "di_cat"]
SEC = ["b_vault", "b_guard", "b_sc", "in_remote"]
HOST = ["p_ocp", "p_wxd", "p_mdm"]
BANK = ["src_db", "p_wxd", "p_mdm", "p_ocp"]
CLASSIFY = ["di_cat", "di_dpr", "wx_zones"]
TEL = ["src_evt", "cf_kafka", "p_wxd"]
OT = ["src_evt", "in_remote", "b_guard"]


def card(c, key, t, x, ind, n, res="", rs="store", sec=False):
    assert res in ("", "in", "cond") and rs in ("store", "proc"), key
    return dict(c=c, sc=NAME[c], t=t, x=x, u=U[key], n=n, res=res, rs=rs, sec=sec, ind=ind, key=key)


CARDS = [
 # ---------------------------------------------------------------- Saudi Arabia
 card("sa", "sa_pdpl", "Personal Data Protection Law and the Regulation on Personal Data Transfer outside the Kingdom (SDAIA)",
      "Covers any processing of personal data of people in the Kingdom, also by parties abroad. Transfer outside the Kingdom needs an adequate level of protection there, or safeguards such as standard contractual clauses or binding common rules, with a risk assessment.",
      ["cross", "banking", "telecom", "airport", "health"], PRIV, res="cond"),
 card("sa", "sa_cscc", "NCA Critical Systems Cybersecurity Controls (CSCC-1:2019)",
      "For organisations with critical systems. Those systems are hosted inside the organisation or with government or Saudi cloud providers that meet NCA's cloud controls, and remote access from outside the Kingdom is prohibited.",
      ["cross", "energy"], HOST, res="in", rs="proc"),
 card("sa", "sa_otcc", "NCA Operational Technology Cybersecurity Controls (OTCC-1:2022)",
      "Minimum cybersecurity requirements for industrial control systems, as an extension of the Essential Cybersecurity Controls, which apply first.",
      ["energy"], OT, sec=True),
 card("sa", "sa_ccc", "NCA Cloud Cybersecurity Controls (CCC)",
      "An extension of the Essential Cybersecurity Controls for cloud providers and for the government and critical-infrastructure tenants that use them. Tenants classify the data they store or process in cloud.",
      ["government", "telecom"], HOST),
 card("sa", "sa_dga", "Digital Government Policies (Digital Government Authority)",
      "Government entities adopt government cloud for their platforms, in line with the Cloud First Policy and the Cloud Computing Regulatory Framework, and follow the data classification rules for data-centre and cloud work.",
      ["government"], CLASSIFY, sec=True),
 card("sa", "sa_cstcloud", "CST Cloud Computing Regulatory Framework",
      "Sets how cloud providers register with the regulator, how data is classified and handled in cloud, and what providers and subscribers are each responsible for.",
      ["telecom"], HOST, sec=True),
 # ---------------------------------------------------------------- Qatar
 card("qa", "qa_pdppl", "Personal Data Privacy Protection Law (Law No. 13 of 2016), enforced by NCSA",
      "Does not tie personal data to Qatar: a controller may not restrict cross-border data flows unless the processing breaks the law or would seriously harm the person. NCSA guidance asks for a privacy impact assessment before a transfer outside Qatar.",
      EVERY, PRIV, res="cond"),
 card("qa", "qa_nia", "National Information Assurance Standard v2.1 (NCSA, May 2023)",
      "The national standard for an information security management system, and the basis of NCSA's certification. No rule on where data is kept was found in it.",
      CRIT, SEC),
 card("qa", "qa_qcbcloud", "QCB Cloud Computing Regulation",
      "For every entity the Qatar Central Bank regulates. Personal and financial information is processed within Qatar only (21.4), and each cloud arrangement needs the central bank's approval first (21.5).",
      ["banking"], BANK, res="in", rs="proc", sec=True),
 card("qa", "qa_qcbdata", "QCB Data Handling and Protection Regulation",
      "A financial institution's primary environment, where personal, sensitive personal and sensitive financial information is mainly stored and processed, resides within the State of Qatar (7.6).",
      ["banking"], BANK, res="in", rs="proc", sec=True),
 card("qa", "qa_qcbpsp", "QCB Information and Cyber Security Regulation for Payment Service Providers",
      "Payment service providers use only cloud providers with data centres in Qatar, and keep client and transaction data processed and stored locally (6.2, 6.3).",
      ["banking"], BANK, res="in", rs="proc", sec=True),
 card("qa", "qa_cra", "Cloud Policy Framework (Communications Regulatory Authority, June 2022)",
      "National cloud policy: cloud first, data classification, and a section on data localisation and the free flow of data. Government entities classify data under the National Information Assurance Policy.",
      ["telecom", "government"], CLASSIFY, sec=True),
 card("qa", "qa_csp", "Cloud Security Policy v1.3 (now published by NCSA)",
      "A state agency states in its cloud contract the countries where its data may be stored (19.2.3), and makes sure the provider's privacy policy follows Qatari law.",
      ["government"], HOST, res="cond", sec=True),
 card("qa", "qa_adopt", "Qatar's Cloud Adoption Guidelines (MCIT, June 2026)",
      "Guidance, with no new obligations. It restates the Cloud First Policy for government and the National Data Classification Policy, under which data is classified by sensitivity and handled with matching controls.",
      ["government"], CLASSIFY, sec=True),
 # ---------------------------------------------------------------- Türkiye
 card("tr", "tr_kvkk", "Personal Data Protection Law No. 6698 (KVKK), Article 9",
      "Since the 2024 amendment personal data goes abroad in stages: to a destination with an adequacy decision; otherwise with safeguards such as the Board's standard contract, notified to the Board, or binding corporate rules; otherwise only in occasional, listed cases.",
      EVERY, PRIV, res="cond"),
 card("tr", "tr_2019", "Presidential Circular 2019/12 on Information and Communication Security Measures",
      "For public institutions and critical-infrastructure operators. Critical data such as population, health and communication records and genetic and biometric data is stored in Türkiye. Public institutions' data stays out of cloud storage, except their own private systems or domestic providers they control.",
      CRIT, HOST, res="in"),
 card("tr", "tr_guide", "Information and Communication Security Guide",
      "The measures that public institutions and critical-infrastructure operators follow under Circular 2019/12. Prepared by the Digital Transformation Office and now published by the Cybersecurity Presidency.",
      ["government", "energy"], SEC),
 card("tr", "tr_7545", "Cybersecurity Law No. 7545 (March 2025)",
      "Makes the Cybersecurity Presidency the authority that protects critical infrastructure, sets standards, audits public bodies and critical infrastructure, and applies sanctions.",
      ["cross", "government"], SEC),
 card("tr", "tr_bddk", "BDDK Regulation on Information Systems and Electronic Banking Services of Banks, Article 25",
      "Banks keep their primary and secondary systems in Türkiye.",
      ["banking"], BANK, res="in", rs="proc", sec=True),
 card("tr", "tr_tcmb", "Central Bank communiqué on the information systems of payment and electronic money institutions, Article 21",
      "Payment and electronic money institutions keep their primary and secondary systems and their data backup centres in Türkiye.",
      ["banking"], BANK, res="in", rs="proc", sec=True),
 card("tr", "tr_btk", "BTK regulation on personal data and privacy in the electronic communications sector",
      "For electronic communications operators. As a rule traffic and location data is not taken abroad, on national security grounds; the Electronic Communications Law allows it only with the person's explicit consent.",
      ["telecom"], TEL, res="in", sec=True),
 card("tr", "tr_epdk", "EPDK Regulation on the Cybersecurity Competency Model in the Energy Sector (June 2023)",
      "For energy companies the regulator names as critical infrastructure. It covers the security of their industrial control systems and takes the Information and Communication Security Guide as the reference for information systems.",
      ["energy"], OT, sec=True),
 card("tr", "tr_health", "Regulation on Personal Health Data (Ministry of Health)",
      "Rules for processing personal health data in the ministry's processes and by health providers, under the Personal Data Protection Law. Where health records are kept is set by Circular 2019/12.",
      ["health"], PRIV, sec=True),
 # ---------------------------------------------------------------- Kuwait
 card("kw", "kw_dppr", "Data Privacy Protection Regulation (CITRA Decision No. 26 of 2024)",
      "Kuwait's privacy rule is a regulation of the telecom and IT regulator, not a separate law. The 2024 text replaced Decision No. 42 of 2021 and is published in Arabic; read it for the conditions on keeping or sending personal data outside Kuwait.",
      EVERY, PRIV),
 card("kw", "kw_class", "Data Classification Policy v2.3 (CITRA)",
      "For the public and private sectors. Data is classified into at least four tiers, and tiers three and four are encrypted when sent between sites. The policy text itself sets no storage location for any tier.",
      ["cross", "government", "telecom"], CLASSIFY),
 card("kw", "kw_gov", "Cloud First Policy (CITRA)",
      "Government entities give priority to cloud when they build new information and communication technology services.",
      ["government"], HOST, sec=True),
 card("kw", "kw_cloudperm", "CITRA permission for cloud computing service providers",
      "A cloud provider needs the regulator's licence or permission to serve Kuwait. CITRA publishes the providers that hold one and the services each permission covers.",
      ["telecom", "government"], HOST, sec=True),
 card("kw", "kw_cbkcsf", "CBK Cybersecurity Framework for the Kuwaiti Banking Sector (February 2020)",
      "For the entities the Central Bank of Kuwait regulates. They set cloud security measures and apply the same controls on premises and in cloud. No rule on where data is kept was found in it.",
      ["banking"], BANK, sec=True),
 card("kw", "kw_corf", "CBK Cyber and Operational Resilience Framework (December 2025)",
      "For all local banks and financial institutions. One of its domains covers the risks of using cloud services. Its location requirements could not be confirmed from the published text.",
      ["banking"], BANK, sec=True),
 # ---------------------------------------------------------------- Jordan
 card("jo", "jo_pdpl", "Personal Data Protection Law No. 24 of 2023",
      "In force since 17 March 2024. Personal data may be sent or stored outside Jordan only where the recipient protects it at least as well as this law does, apart from listed exceptions (Articles 14 and 15).",
      EVERY, PRIV, res="cond"),
 card("jo", "jo_cyber", "Cyber Security Law No. 16 of 2019 and the National Cyber Security Framework",
      "Ministries and official, private and civil institutions follow the policies, standards and controls the National Cyber Security Center issues for their sector. No rule on where data is kept was found in the law.",
      CRIT, SEC),
 card("jo", "jo_cicsc", "Critical Infrastructure Cyber Security Controls (NCSC, December 2024)",
      "Controls for every operator of critical infrastructure in Jordan, public or private, based on NIST SP 800-53 and aligned with the national framework.",
      ["energy", "airport", "telecom"], OT, sec=True),
 card("jo", "jo_cbjcsf", "CBJ Cybersecurity Framework for the Jordan Financial Sector",
      "The inventory records the hosting site and location of every asset, on premises and in cloud. Classified data moves to cloud storage only when the business owner and the accountable cybersecurity manager explicitly authorise it.",
      ["banking"], BANK, res="cond", sec=True),
 card("jo", "jo_cloud", "Cloud (Platforms and Services) Policy 2020",
      "For government entities. Data at the secret level is kept and processed only in secure government data centres inside the Kingdom; data at lower levels may use other cloud services.",
      ["government"], HOST, res="in", rs="proc", sec=True),
 card("jo", "jo_class", "Government Data Classification and Management Policy",
      "All data the government owns or holds is classified as public, confidential and shared, sensitive or secret, which decides how it is stored and shared.",
      ["government"], CLASSIFY, sec=True),
 # ---------------------------------------------------------------- Oman
 card("om", "om_pdpl", "Personal Data Protection Law (Royal Decree 6/2022) and its Executive Regulation (Decision 34/2024)",
      "For every entity that processes personal data. A controller may transfer personal data outside Oman under the regulation's controls, after assessing the level of protection in the receiving country.",
      EVERY, PRIV, res="cond"),
 card("om", "om_cloudstd", "Cloud and Hosting Services Standard (MTCIT)",
      "For cloud providers that serve government agencies. Government data is hosted and processed only within Oman's borders, backups included, and the government keeps ownership of it.",
      ["government"], HOST, res="in", rs="proc", sec=True),
 card("om", "om_cloudfirst", "Cloud Computing First Policy (Circular 10/2026)",
      "Government entities choose cloud first for digital systems, classify data before they store or process it in cloud, and contract only with providers that hold the approved certifications.",
      ["government"], CLASSIFY, sec=True),
 card("om", "om_tracloud", "TRA authorisation of cloud computing service providers",
      "The Telecommunications Regulatory Authority now regulates cloud hosting. Government entities contract only with cloud providers that hold a valid TRA authorisation.",
      ["cross", "telecom"], HOST),
 card("om", "om_tra113", "TRA Resolution 113/2009 on the confidentiality and privacy of beneficiary data",
      "Telecom licensees protect the confidentiality and privacy of their customers' data, and tell them why data is collected and how it is processed or kept.",
      ["telecom"], TEL, sec=True),
 card("om", "om_cbo", "CBO rules for cloud services (BM 1185) and Cyber Security and Resilience Framework (BM 1194)",
      "The central bank's rules for licensed institutions that use cloud services, and its cybersecurity framework. Their location requirements could not be confirmed from the published list.",
      ["banking"], BANK, sec=True),
]

# Existing Saudi cards that also belong in other readings once Saudi Arabia can be selected on its own.
ALSO = {"ecc": ["cross", "airport", "health", "telecom"]}

# Parts that hold regulated data at rest, and parts that process it in flight. Residency marks sit on these.
STORE = ["src_db", "src_z", "src_crm", "p_cc", "p_cf", "p_mdm", "p_wxd", "p_dw"]
PROC = ["p_int", "p_orch", "p_models", "p_bi", "p_dv", "p_ba"]

# What the selected country is called where the user's own list used an older name.
NAMES_NOTE = {
    "ae": "The standard NESA issued is published today by the Cyber Security Council as the UAE Information Assurance Standard.",
    "tr": "The Digital Transformation Office's security guide is now published by the Cybersecurity Presidency, set up under Law No. 7545.",
    "kw": "Kuwait's privacy rule is a CITRA regulation, not a separate law.",
}


def for_industry(ind):
    return [dict((k, v) for k, v in c.items() if k not in ("ind", "key")) for c in CARDS if ind in c["ind"]]


def payload(nodes):
    """Data for the page script: countries, role of each part, and the parent of each child part."""
    store = [k for k in STORE if k in nodes]
    proc = [k for k in PROC if k in nodes]
    par = {k: v.get("p") for k, v in nodes.items() if v.get("p") in store + proc}
    return dict(list=[[c, n, s] for c, n, s in COUNTRIES], store=store, proc=proc, par=par, note=NAMES_NOTE, checked=CHECKED)


def all_cards():
    """Every card, old and new, each with the country it belongs to, its readings and its residency class."""
    import regs
    inv = {v: k for k, v in regs.U.items()}
    out, seen = [], {}
    for ind, cards in regs.REGS.items():
        for r in cards:
            key = (r["u"], r["t"], r["x"])
            if key in seen:
                seen[key]["ind"].append(ind)
                continue
            k = inv[r["u"]]
            c = dict(r, c="sa" if r["sc"] == "KSA" else "ae", res="", rs="store", sec=True, ind=[ind], key=k)
            c.update(EXIST.get(k, {}))
            c["x"] = r["x"] + EXTRA.get(k, "")
            seen[key] = c
            out.append(c)
    for c in out:
        for extra in ALSO.get(c["key"], []):
            if extra not in c["ind"]:
                c["ind"].append(extra)
        c["sec"] = "cross" not in c["ind"]
    return out + [dict(c, ind=list(c["ind"])) for c in CARDS]


def by_industry(ind):
    return [c for c in all_cards() if ind in c["ind"]]


def check(nodes):
    cards = all_cards()
    for c in cards:
        assert c["c"] in CODES, c["t"]
        assert c["u"].startswith("https://"), c["t"]
        assert official(c["u"]), ("not an official source", c["t"], c["u"])
        for n in c["n"]:
            assert n in nodes, (c["t"], n)
        for i in c["ind"]:
            assert i in ALL, (c["t"], i)
        assert len(c["x"].split()) <= 80, (c["t"], len(c["x"].split()))
    for code in CODES:
        mine = [c for c in cards if c["c"] == code]
        for i in ALL:
            assert any(i in c["ind"] for c in mine), f"{code} has no card for the {i} reading"
    return cards


# A card may only link a government or regulator site.
OFFICIAL = ("gov.ae", "centralbank.ae", "mediaoffice.ae", "gov.sa", "gov.qa", "gov.tr", "bddk.org.tr", "gov.kw", "gov.jo", "ncsc.jo", "gov.om")


def official(url):
    host = url.split("/")[2].lower()
    return any(host == h or host.endswith("." + h) for h in OFFICIAL)
