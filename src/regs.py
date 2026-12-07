"""Regulation cards sourced only from official government pages and policy documents."""

U = {
 "pdpl": "https://uaelegislation.gov.ae/en/legislations/1972",
 "ia": "https://csc.gov.ae/en/w/uae-information-assurance-standard",
 "ciip": "https://uaelegislation.gov.ae/en/policy/details/critical-information-infrastructure-protection-policy",
 "aida": "https://mediaoffice.ae/en/news/2026/june/14-06/mohammed-bin-rashid-approves-establishing-artificial-intelligence-and-data-authority",
 "cbai": "https://rulebook.centralbank.ae/en/rulebook/2-governance-and-accountability",
 "cbhuman": "https://rulebook.centralbank.ae/en/rulebook/7-human-oversight-and-consumer-protection",
 "cbsuspend": "https://rulebook.centralbank.ae/en/rulebook/design-1",
 "mms": "https://rulebook.centralbank.ae/en/rulebook/44-model-inventory-and-grouping",
 "aml": "https://rulebook.centralbank.ae/en/rulebook/federal-decree-law-no-10-2025-regarding-anti-money-laundering-and-combating-financing",
 "bo": "https://rulebook.centralbank.ae/en/rulebook/article-1-40",
 "cblaw": "https://rulebook.centralbank.ae/en/rulebook/federal-decree-law-no-6-2025-regarding-central-bank-regulation-financial-institutions-and",
 "cbout": "https://rulebook.centralbank.ae/en/rulebook/article-6-outsourcing-outside-uae",
 "sama": "https://rulebook.sama.gov.sa/en/cyber-security-framework-2",
 "tdracp": "https://tdra.gov.ae/-/media/About/regulations-and-ruling/EN/CONSUMER-PROTECTION-REGULATIONS-VERSION-20-ISSUED-2572023.ashx",
 "tdrareg": "https://tdra.gov.ae/en/tdra-initiatives/registration-for-mobile-consumers",
 "cst": "https://www.cst.gov.sa/en/regulations-and-licenses/regulations/Document-413",
 "gcaa": "https://www.gcaa.gov.ae/en/epublication/Pages/gcaa-cyber-security.aspx",
 "gcaacar": "https://www.gcaa.gov.ae/en/epublication/EPublications/Civil%20Aviation%20Regulations%20(CARs)/CAR%20VII%20-%20AVIATION%20SECURITY%20REGULATIONS/CAR%20Part%20VII-Ed4-Rev1-Oct22-F.pdf",
 "naic": "https://www.gcaa.gov.ae/en/Pages/focus.aspx",
 "dubailaw": "https://dlp.dubai.gov.ae/Legislation%20Reference/2015/Law%20No.%20(26)%20of%202015.html",
 "dubaires": "https://dlp.dubai.gov.ae/Legislation%20Reference/2017/Resolution%20No.%20(2)%20of%202017.html",
 "desc": "https://dlp.dubai.gov.ae/Legislation%20Reference/2024/Law%20No.%20%2815%29%20of%202024%20Concerning%20the%20Dubai%20Electronic%20Security%20Centre.html",
 "ecc": "https://cdn.nca.gov.sa/api/files/public/upload/86e09090-44e4-481f-bc28-355673607654_ECC--2024-EN.pdf",
 "doe": "https://doe.gov.ae/Legislation-and-Compliance/Laws-and-Regulations",
 "health": "https://elaws.moj.gov.ae/UAE-MOJ_LC-En/00_Health/UAE-LC-En_2019-02-06_00002_Kait.html?val=EL1",
 "healthret": "https://www.mohap.gov.ae/FlipBooks/PublicHealthPolicies/PHP-LAW-EN-77/files/basic-html/page7.html",
 "adhics": "https://www.doh.gov.ae/-/media/78A323607B4C4ACAA58D0C9ACCFB3D59.ashx",
 "dohai": "https://www.doh.gov.ae/-/media/B84FF5DD027846699C51F36C439A580F.ashx",
 "healthai": "https://mediaoffice.ae/en/news/2026/may/18-05/mohammed-bin-rashid-chairs-uae-cabinet-meeting",
}

def reg(sc, t, x, u, n):
    return dict(sc=sc, t=t, x=x, u=U[u], n=n)

SECURE = ["b_vault", "b_sc", "in_remote", "p_ocp"]
PDPL = reg("UAE", "Personal Data Protection Law (Federal Decree-Law No. 45 of 2021)",
           "Applies to processing the personal data of people who reside or have a place of business in the UAE, by controllers and processors in the country or abroad. "
           "It does not apply to government data, to government entities that process personal data, or to health and banking personal data covered by their own legislation.",
           "pdpl", ["di_dpr", "di_cat"])
# Readings where the law above does not apply get one line that says why, in place of the card.
_PDPL = "The federal Personal Data Protection Law (Federal Decree-Law No. 45 of 2021) does not apply to "
NOTES = {
 "banking": (_PDPL + "personal banking and credit data that has its own legislation.", U["pdpl"]),
 "government": (_PDPL + "government data, or to government entities that control or process personal data.", U["pdpl"]),
 "health": (_PDPL + "personal health data that has its own legislation.", U["pdpl"]),
}
CIIP = lambda extra: reg("UAE", "Critical Information Infrastructure Protection Policy (Cyber Security Council, September 2025)",
           "Mandatory for government and critical information infrastructure entities. " + extra, "ciip", SECURE)
IA = reg("UAE", "UAE Information Assurance Standard (Cyber Security Council)",
         "Security controls for government and non-government entities responsible for critical information systems. Some controls are always mandatory; others depend on the entity's risk assessment.",
         "ia", ["b_vault", "b_sc", "in_remote"])
AIDA = reg("UAE", "Artificial Intelligence and Data Authority (June 2026)",
           "Approved on 14 June 2026 as the single national body for data, AI and digital government, combining the AI Office, TDRA's Digital Government Sector and the UAE Data Office.",
           "aida", ["p_gov", "p_orch", "p_dint"])
ECC = reg("KSA", "NCA Essential Cybersecurity Controls (ECC-2:2024)",
          "Apply to Saudi government entities and their companies, and to private entities that own, operate or host critical national infrastructure.",
          "ecc", SECURE)

REGS = {
 "cross": [PDPL, IA, CIIP("Its examples of critical services include energy supply, telecommunications, financial systems, drinking water and government services."), AIDA],
 "banking": [
  reg("UAE", "CBUAE guidance note on responsible AI and ML (11 February 2026)", "Board and senior management are accountable for AI outcomes, AI governance should follow the Model Management Standards, and the AI inventory should record at least each model's name, purpose and risk rating.", "cbai", ["p_gov", "gv_inv", "gv_eval", "gv_risk"]),
  reg("UAE", "CBUAE guidance note, human oversight", "AI should operate under meaningful human oversight for decisions with significant consumer impact, for example human-in-the-loop, where a person approves or rejects the AI's recommendation.", "cbhuman", ["or_guard", "or_cp", "pe_biz"]),
  reg("UAE", "Guidelines for financial institutions adopting enabling technologies (CBUAE Rulebook)", "Institutions should be able to promptly suspend material AI applications, for example after a security breach or a model malfunction.", "cbsuspend", ["or_cp", "gv_risk", "m_osai"]),
  reg("UAE", "CBUAE Model Management Standards", "Banks must keep an inventory of all models used in production, covering internal models and models provided by third parties.", "mms", ["gv_inv", "gv_eval", "m_osai", "m_3p"]),
  reg("UAE", "Federal Decree-Law No. 10 of 2025 on AML/CFT", "In force since 14 October 2025, covering money laundering, terrorist financing and proliferation financing.", "aml", ["p_mdm", "mdm_match", "src_crm"]),
  reg("UAE", "Cabinet Resolution No. 134 of 2025 (AML executive regulations)", "Defines the beneficial owner as the natural person with ultimate effective control, directly or through a chain of ownership or control.", "bo", ["mdm_match", "mdm_ent"]),
  reg("UAE", "Federal Decree-Law No. 6 of 2025 on the Central Bank", "In force since 16 September 2025. The basis for CBUAE regulation of licensed financial institutions.", "cblaw", ["di_dpr", "p_wxd"]),
  reg("UAE", "CBUAE Outsourcing Regulation for Banks, Article 6 (Circular 14/2021)", "Banks must keep the master system of record, which includes all confidential data, maintained and stored in the UAE; branches of foreign banks may instead keep a copy there, updated at least daily, with Central Bank approval. Sharing customers' confidential data outside the UAE needs Central Bank approval and the customer's prior written consent.", "cbout", ["p_ocp", "p_wxd", "wx_obj", "in_remote", "m_3p"]),
  reg("KSA", "SAMA Cyber Security Framework", "Financial institutions regulated by the Saudi Central Bank must adopt the framework.", "sama", ["b_vault", "b_sc", "di_dpr"]),
 ],
 "telecom": [
  reg("UAE", "TDRA Consumer Protection Regulations v2.0 (25 July 2023)", "Define subscriber information to include call records, message records and service usage details, and give its privacy a dedicated article.", "tdracp", ["di_dpr", "p_mdm", "mdm_ent", "wx_presto"]),
  reg("UAE", "TDRA Mobile Subscriber Registration Requirements", "Licensed providers must register subscriber data accurately with documentation such as the Emirates ID.", "tdrareg", ["src_crm", "mdm_match", "mdm_ent"]),
  CIIP("Its examples of critical services include telecommunications."),
  PDPL,
  reg("KSA", "CST Cybersecurity Regulatory Framework for ICT service providers", "Sets cybersecurity requirements and controls for service providers in Saudi Arabia's ICT sector.", "cst", ["b_vault", "b_sc"]),
 ],
 "airport": [
  reg("UAE", "GCAA National Civil Aviation Cybersecurity Guidelines", "The GCAA's guidance for managing cyber risk in civil aviation, aligned with the UAE Civil Aviation Cybersecurity Policy.", "gcaa", ["b_vault", "b_sc", "p_ocp"]),
  reg("UAE", "GCAA CAR Part VII, Aviation Security Regulations, 4.9", "Airport operators must identify their critical ICT systems and data used for civil aviation and apply risk-based protective measures.", "gcaacar", ["p_wxd", "p_int", "p_cf", "b_vault"]),
  reg("UAE", "National Advance Information Center (NAIC)", "Carriers must register with the NAIC and submit passenger, crew and cargo data under Federal Decree-Law No. 1 of 2013; no landing permit is issued without a NAIC certificate. Keep that flow separate from operational analytics.", "naic", ["src_crm", "di_dpr"]),
  PDPL,
 ],
 "government": [
  reg("Dubai", "Law No. 26 of 2015 regulating Dubai data", "Classifies Dubai data as open data or shared data and governs how data providers disseminate and exchange it.", "dubailaw", ["di_dph", "wx_gold", "di_cat"]),
  reg("Dubai", "Resolution No. 2 of 2017 (Dubai data policies)", "A government entity must classify the Dubai data it holds, produces or controls as open data or shared data.", "dubaires", ["di_cat", "di_dq", "di_dph"]),
  reg("Dubai", "Law No. 15 of 2024 concerning the Dubai Electronic Security Centre", "Dubai government entities, and private entities the Centre classifies as critical, must comply with its electronic security regulations, standards and rules. The Centre develops the Information Security Regulation and oversees compliance with it.", "desc", ["b_vault", "b_sc", "b_guard", "p_ocp"]),
  AIDA,
  CIIP("Its examples of critical services include government services."),
  ECC,
 ],
 "energy": [
  CIIP("Its examples of critical services include energy supply and drinking water."),
  IA,
  PDPL,
  reg("Abu Dhabi", "Department of Energy", "Established by Law No. 11 of 2018 to regulate Abu Dhabi's energy sector, which the law defines to include water and wastewater.", "doe", ["p_ocp", "in_remote"]),
  ECC,
 ],
 "health": [
  reg("UAE", "Federal Law No. 2 of 2019 on ICT in health fields", "Health data for services provided in the UAE may not be stored, processed, generated or transferred outside the country, except in cases set by a decision of the health authority.", "health", ["p_ocp", "p_wxd", "wx_obj", "m_3p"]),
  reg("UAE", "Federal Law No. 2 of 2019, retention of health records", "Health information must be kept for at least 25 years from the last health procedure provided to the person.", "healthret", ["p_cc", "wx_gold"]),
  reg("Abu Dhabi", "ADHICS v2 (Department of Health, effective August 2024)", "Applies to any entity in Abu Dhabi that generates, accesses, stores, uses, processes or transmits health information.", "adhics", ["b_vault", "b_sc", "di_dpr"]),
  reg("Abu Dhabi", "DoH Responsible AI Standard (October 2025)", "Sets minimum requirements for operationalizing responsible AI across Abu Dhabi's healthcare ecosystem.", "dohai", ["p_gov", "gv_inv", "gv_eval", "gv_guard"]),
  reg("UAE", "Federal law on AI in health (drafting approved May 2026)", "The UAE Cabinet approved drafting a federal law to regulate smart health applications and the use of AI in the health sector.", "healthai", ["p_gov", "m_osai", "m_3p"]),
 ],
}

# Tour and role lines that cite regulations, rewritten to match the official sources above
TEXT_FIX = [
 ("The matching engine resolves spelling variants and duplicate IDs into one entity, and stewards review uncertain pairs. The 2025 AML law's beneficial-owner rules need entities that link people to the firms they control.",
  "The matching engine resolves spelling variants and duplicate IDs into one entity, and stewards review uncertain pairs. The 2025 AML executive regulations trace beneficial owners through chains of ownership or control, so entities must link people to the firms they control."),
 ("Content guardrails block non-compliant wording, a credit officer signs off, and the bank can suspend the model quickly if it misbehaves.",
  "Content guardrails block non-compliant wording, a credit officer approves or rejects the recommendation, and the bank can promptly suspend the model if it malfunctions, as CBUAE guidance expects."),
 ("TDRA's Consumer Protection Regulations require reasonable measures to protect subscriber information. Data protection rules mask identifiers outside care and fraud teams.",
  "TDRA's Consumer Protection Regulations count call records and usage details as subscriber information with its own privacy article. Data protection rules mask identifiers outside care and fraud teams."),
 ("Government entities typically require sensitive data to stay in the UAE. Running the stack self-managed on OpenShift, with connections using Vault secrets, keeps it there.",
  "Running the stack self-managed on OpenShift in the entity's own environment, with connections using Vault secrets, keeps case data inside the entity's boundary."),
 ("It calls a model served on OpenShift AI inside the UAE. Sending health data to a model hosted abroad needs an approved exception under Federal Law No. 2 of 2019.",
  "It calls a model served on OpenShift AI inside the UAE. Under Federal Law No. 2 of 2019, health data can leave the country only in cases set by a decision of the health authority."),
 ("A model hosted outside the UAE cannot receive health data unless the transfer has been approved under Federal Law No. 2 of 2019.",
  "A model hosted outside the UAE can receive health data only in cases set by a decision of the health authority under Federal Law No. 2 of 2019."),
 ("Holds the model inventory, purpose and risk rating that CBUAE's 2026 AI guidance expects.",
  "Holds the AI inventory with each model's name, purpose and risk rating, which CBUAE's 2026 guidance note asks for."),
 ("The model sits in the watsonx.governance inventory with evaluations in its factsheet, which gives the hospital evidence to show against the DoH standard.",
  "The model sits in the watsonx.governance inventory with evaluations in its factsheet, which gives the hospital evidence to show against the DoH Responsible AI Standard."),
 ("Case files and archives live in IBM Content Cortex under retention and access rules.",
  "Case files and archives live in IBM Content Cortex under retention and access rules."),
 ("Contracts live in IBM Content Cortex, generally available since 26 June 2026, under its records, retention and access rules.",
  "Contracts live in IBM Content Cortex, generally available since 26 June 2026, under its records, retention and access rules."),
]

TEXT_FIX.append(("Keep it in the country", "Keep it inside the boundary"))
TEXT_FIX = [(a, b) for a, b in TEXT_FIX if a != b]
