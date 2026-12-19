#!/usr/bin/env python3
"""
Generate Tekron product engineering/CAD + NDA workflow artifacts.

- Stdlib only.
- No fabricated signatures, CAD completion claims, company names, or emails.
- Exits 0 on errors (safe for scheduled automation).
"""
from __future__ import annotations

import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_PRODUCTS = ["AethEx", "ThermoGlide", "RoofBot", "SmartDump", "BioCradle"]

# Per-product engineering context (capabilities, target type, search categories).
# This is planning metadata only; no vendors/contacts are fabricated.
PRODUCT_PROFILES = {
    "AethEx": {
        "summary": "Advanced protective life-support concept; concept-to-CAD/prototyping only.",
        "capabilities": [
            "Medical/life-support device systems engineering",
            "Human factors and safety engineering",
            "Sealed systems / materials compatibility review",
            "Rapid prototyping and design-for-manufacture (DFM)",
            "Regulatory pathway awareness (e.g., FDA/ISO 13485 context) — verification required",
        ],
        "target_company_type": "Medical device engineering + certified prototyping/manufacturing firm",
        "search_queries": [
            "medical device product development firm ISO 13485 concept to prototype",
            "life support equipment engineering contractor NDA capable",
            "certified medical prototype manufacturer design for manufacturing",
        ],
        "required_credentials": [
            "ISO 13485 or relevant medical QMS (verify certificate)",
            "Demonstrated medical/life-support device experience (verified references)",
            "Authorized signatory for NDA/MSA (verify identity/authority)",
            "Insurance and compliance documentation (verify)",
            "Willingness to sign mutual NDA before confidential disclosure",
        ],
    },
    "ThermoGlide": {
        "summary": "Thermal/mobility robotics concept; requires qualified engineering review.",
        "capabilities": [
            "Robotics/mechatronics design (actuation, sensing, controls)",
            "Thermal management and materials engineering",
            "Embedded systems and power electronics",
            "Safety analysis and fail-safe design",
            "Prototype fabrication and test planning",
        ],
        "target_company_type": "Robotics/mechatronics engineering + prototype manufacturer",
        "search_queries": [
            "robotics mechatronics product development firm prototype NDA",
            "thermal management robotics engineering contractor",
            "mobile robot prototype manufacturer design for assembly",
        ],
        "required_credentials": [
            "Relevant robotics/mechatronics portfolio (verified)",
            "Safety engineering capability (documented process)",
            "Authorized signatory for NDA/MSA (verify identity/authority)",
            "Prototype shop or qualified manufacturing partners (verify)",
            "Willingness to sign mutual NDA before confidential disclosure",
        ],
    },
    "RoofBot": {
        "summary": "Roofing robotics concept; requires safety-critical engineering review.",
        "capabilities": [
            "Construction/outdoor robotics mechanical design",
            "Fall-protection/safety-critical systems engineering",
            "Ruggedized electronics and environmental sealing",
            "Autonomy/navigation or assisted-control design",
            "Field-test and prototype build capability",
        ],
        "target_company_type": "Robotics/construction equipment engineering firm",
        "search_queries": [
            "construction robotics engineering firm prototype NDA",
            "outdoor rugged robot product development contractor",
            "roofing automation robotics design for manufacture",
        ],
        "required_credentials": [
            "Safety-critical/field robotics experience (verified references)",
            "Mechanical + controls engineering in-house (verify)",
            "Authorized signatory for NDA/MSA (verify identity/authority)",
            "Product liability/insurance documentation (verify)",
            "Willingness to sign mutual NDA before confidential disclosure",
        ],
    },
    "SmartDump": {
        "summary": "Smart waste-handling concept; requires mechanical/electrical engineering.",
        "capabilities": [
            "Industrial/mechanical product design",
            "Sensors, actuators, and embedded controls",
            "Power systems and charging/safety design",
            "Design for durability, serviceability, and manufacture",
            "Prototype build and functional testing",
        ],
        "target_company_type": "Industrial automation/product engineering firm",
        "search_queries": [
            "smart waste handling product engineering firm prototype NDA",
            "industrial automation mechanical electrical design contractor",
            "IoT enabled equipment prototype manufacturer DFM",
        ],
        "required_credentials": [
            "Industrial product engineering portfolio (verified)",
            "Electrical/mechanical prototyping capability (verify)",
            "Authorized signatory for NDA/MSA (verify identity/authority)",
            "Quality/manufacturing process documentation (verify)",
            "Willingness to sign mutual NDA before confidential disclosure",
        ],
    },
    "BioCradle": {
        "summary": "Bio/health support concept; requires regulated-product engineering review.",
        "capabilities": [
            "Biomedical/health-device product engineering",
            "Biocompatible materials and cleanability considerations",
            "Human factors and risk management (ISO 14971 context) — verification required",
            "Electromechanical prototyping and verification testing",
            "Regulatory/manufacturing readiness planning (verify applicable regime)",
        ],
        "target_company_type": "Biomedical device engineering + compliant manufacturer",
        "search_queries": [
            "biomedical device product development firm ISO 13485 prototype",
            "health device engineering contractor NDA regulated product",
            "biocompatible device prototype manufacturer design controls",
        ],
        "required_credentials": [
            "Biomedical device experience with verifiable references",
            "ISO 13485 / design-controls familiarity (verify evidence)",
            "Authorized signatory for NDA/MSA (verify identity/authority)",
            "Regulatory/quality documentation capability (verify)",
            "Willingness to sign mutual NDA before confidential disclosure",
        ],
    },
}

NDA_SEQUENCE = [
    "Non-confidential inquiry (no proprietary specs, no enabling CAD, no trade secrets)",
    "Mutual NDA drafted/reviewed; signed by AUTHORIZED SIGNATORY only (human-verified)",
    "Verify signer identity/authority and countersigned NDA on file before any disclosure",
    "Release confidential package only after verified NDA (watermarked, need-to-know)",
    "Feasibility + prototype quote (scope, cost, schedule, assumptions, risks)",
    "Written engineering/manufacturing agreement (SOW, IP assignment, confidentiality, acceptance)",
]

IP_RULES = [
    "No proprietary CAD, dimensions, tolerances, or enabling details are shared before a verified signed NDA.",
    "No AI system may sign, forge, imitate, or imply a human signature or legal approval.",
    "All signatures must be by an authorized human signatory; authority must be verified before reliance.",
    "Share only minimum necessary confidential information; mark materials CONFIDENTIAL and log disclosures.",
    "Require written IP assignment/work-for-hire terms before paid development; no implied licenses.",
    "Do not claim patent filing, prototype completion, certification, or manufacturing readiness without verified records.",
    "All vendor capabilities/credentials must be independently verified; no fabricated vendors or contacts.",
]


def repo_root() -> Path:
    # scripts/tekron_engineering.py -> repo root
    return Path(__file__).resolve().parents[1]


def load_products(root: Path) -> list[dict]:
    csv_path = root / "deal-desk" / "products" / "tekron_products.csv"
    products: list[dict] = []
    if csv_path.exists():
        with csv_path.open(newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                name = (row.get("product") or "").strip()
                if not name:
                    continue
                profile = PRODUCT_PROFILES.get(name, {})
                products.append(
                    {
                        "name": name,
                        "stage": (row.get("stage") or "concept_requires_engineering").strip(),
                        "summary": (row.get("summary") or profile.get("summary") or "Concept-stage; engineering required.").strip(),
                        "nda_required": (row.get("nda_required") or "yes").strip(),
                        "owner_approval_required": (row.get("owner_approval_required") or "yes").strip(),
                        "next_action": (row.get("next_action") or NDA_SEQUENCE[0]).strip(),
                        "target_company_type": (row.get("target_company_type") or profile.get("target_company_type") or "Qualified engineering firm (verify)").strip(),
                    }
                )
    if not products:
        for name in DEFAULT_PRODUCTS:
            profile = PRODUCT_PROFILES.get(name, {})
            products.append(
                {
                    "name": name,
                    "stage": "concept_requires_engineering",
                    "summary": profile.get("summary", "Concept-stage; engineering required."),
                    "nda_required": "yes",
                    "owner_approval_required": "yes",
                    "next_action": NDA_SEQUENCE[0],
                    "target_company_type": profile.get("target_company_type", "Qualified engineering firm (verify)"),
                }
            )
    # de-dupe while preserving order
    seen = set()
    uniq = []
    for p in products:
        if p["name"] in seen:
            continue
        seen.add(p["name"])
        uniq.append(p)
    return uniq


def write_engineering_packets(root: Path, products: list[dict], generated_at: str) -> Path:
    out = root / "deal-desk" / "products" / "engineering-packets.md"
    lines: list[str] = []
    lines.append("# Tekron Engineering Packets (Concept Stage)")
    lines.append("")
    lines.append(f"Generated: {generated_at} (UTC)")
    lines.append("")
    lines.append("> STATUS: CONCEPT STAGE. No production CAD, prototype, certification, quote acceptance, or signed NDA is claimed complete by this document.")
    lines.append("> All disclosures require an authorized human signatory and verified countersigned NDA. NO AI may sign or forge signatures.")
    lines.append("")
    lines.append("## Global IP Protection Rules (apply to every product)")
    for rule in IP_RULES:
        lines.append(f"- {rule}")
    lines.append("")
    lines.append("## Required Sequence (must follow in order)")
    for i, step in enumerate(NDA_SEQUENCE, 1):
        lines.append(f"{i}. {step}")
    lines.append("")

    for p in products:
        name = p["name"]
        profile = PRODUCT_PROFILES.get(name, {})
        caps = profile.get("capabilities", [
            "Qualified product engineering (discipline matched to concept)",
            "DFM and prototyping planning",
            "Safety/risk review appropriate to domain (verify)",
        ])
        lines.append(f"## {name}")
        lines.append("")
        lines.append(f"- **Status:** {p['stage']} (concept only; no verified production CAD/signed NDA on file)")
        lines.append(f"- **Summary:** {p['summary']}")
        lines.append(f"- **Target company type:** {p['target_company_type']}")
        lines.append(f"- **NDA required before confidential disclosure:** {p['nda_required']}")
        lines.append(f"- **Owner/authorized signatory approval required:** {p['owner_approval_required']}")
        lines.append(f"- **Next action (non-confidential):** {p['next_action']}")
        lines.append("")
        lines.append("### Required engineering capabilities")
        for c in caps:
            lines.append(f"- {c}")
        lines.append("")
        lines.append("### Disclosure & engagement controls")
        lines.append("- Share only non-confidential problem statement until NDA is verified and countersigned.")
        lines.append("- Confidential package (if any) released only after signer authority is verified; log what was shared.")
        lines.append("- Request feasibility + prototype quote only under NDA; require written agreement before work starts.")
        lines.append("- No binding commitment, pricing acceptance, or signature by AI/automation.")
        lines.append("")

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def write_manufacturer_targets(root: Path, products: list[dict], generated_at: str) -> Path:
    out = root / "deal-desk" / "products" / "manufacturer-targets.json"
    data = {
        "generated_at_utc": generated_at,
        "status": "concept_stage",
        "notice": "Planning artifact only. No company names, contacts, emails, or claims of engagement are included. All vendors/credentials must be independently verified. No AI may sign NDAs or make binding commitments.",
        "global_rules": IP_RULES,
        "required_sequence": NDA_SEQUENCE,
        "products": [],
    }
    for p in products:
        name = p["name"]
        profile = PRODUCT_PROFILES.get(name, {})
        data["products"].append(
            {
                "product": name,
                "stage": p["stage"],
                "target_company_type": p["target_company_type"],
                "search_categories": [
                    "engineering_design_firm",
                    "prototype_shop",
                    "design_for_manufacture_dfm",
                    "contract_manufacturer_candidate",
                ],
                "search_queries": profile.get("search_queries", [f"{name} product engineering prototype firm NDA"]),
                "required_credentials": profile.get("required_credentials", [
                    "Relevant domain experience (verified)",
                    "Authorized signatory for NDA/MSA (verify identity/authority)",
                    "Quality/insurance documentation (verify)",
                    "Willingness to sign mutual NDA before confidential disclosure",
                ]),
                "outreach_policy": {
                    "non_confidential_first": True,
                    "nda_required_before_confidential": True,
                    "authorized_signatory_verification_required": True,
                    "no_ai_signature_or_binding_commitment": True,
                },
            }
        )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return out


def write_cad_checklist(root: Path, products: list[dict], generated_at: str) -> Path:
    out = root / "deal-desk" / "products" / "cad-deliverables-checklist.md"
    lines: list[str] = []
    lines.append("# Tekron CAD / Engineering Deliverables Checklist")
    lines.append("")
    lines.append(f"Generated: {generated_at} (UTC)")
    lines.append("")
    lines.append("> Use this checklist when requesting work from a qualified, NDA-verified engineering partner.")
    lines.append("> Do NOT mark items complete until verified files/artifacts are received and reviewed by an authorized human.")
    lines.append("> No AI may sign NDAs, approve deliverables as accepted, or make binding commitments.")
    lines.append("")
    lines.append("## Required deliverables (request per product/engagement)")
    deliverables = [
        "Native CAD source files (format agreed in writing; includes full feature history where applicable)",
        "Neutral CAD exchange files (STEP and/or IGES) for interoperability",
        "2D drawings with dimensions, tolerances, GD&T (where appropriate), and revision control",
        "Bill of Materials (BOM) with part numbers, materials, finishes, and sourcing notes",
        "DFM/DFA report (manufacturability/assembly risks, cost drivers, recommended changes)",
        "Tolerance stack-up analysis for critical fits/functions",
        "Materials list/specs with rationale and compliance/safety considerations (verify claims)",
        "Risk/safety review (hazards, mitigations, test/verification recommendations)",
        "Prototype plan and itemized quote (scope, lead time, cost, assumptions, exclusions)",
        "IP assignment / work-for-hire / confidentiality terms in written agreement (authorized signatory required)",
    ]
    for d in deliverables:
        lines.append(f"- [ ] {d}")
    lines.append("")
    lines.append("## Acceptance / verification gates (human-verified)")
    gates = [
        "Mutual NDA signed by authorized signatories and verified on file",
        "Signer identity/authority verified before confidential release",
        "Deliverables received, versioned, and stored securely",
        "Engineering review completed by qualified human reviewer/owner",
        "Written agreement executed before production/manufacturing commitment",
    ]
    for g in gates:
        lines.append(f"- [ ] {g}")
    lines.append("")
    lines.append("## Per-product scope note (concept stage)")
    for p in products:
        lines.append(f"- **{p['name']}**: {p['summary']} (request deliverables appropriate to domain; verify regulatory/safety requirements)")
    lines.append("")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def write_research_report(root: Path, products: list[dict], generated_at: str) -> Path:
    out = root / "deal-desk" / "products" / "research-report.md"
    lines: list[str] = []
    lines.append("# Tekron Engineering Research & Status Report")
    lines.append("")
    lines.append(f"Generated: {generated_at} (UTC)")
    lines.append("")
    lines.append("## Clear status (truthful / no fabrication)")
    lines.append("")
    lines.append("- **No production CAD is claimed complete.** No native CAD/STEP/drawings are marked final or verified by this automation.")
    lines.append("- **No signed NDA is claimed complete.** No signature, countersignature, or signer authority is claimed verified by this automation.")
    lines.append("- **No prototype, certification, or manufacturing readiness is claimed.**")
    lines.append("- **No vendors, contacts, emails, quotes, or deals are fabricated.**")
    lines.append("- **Any binding commitment requires an authorized human signatory and verified written agreement. AI must not sign.**")
    lines.append("")
    lines.append("## What this automation produced")
    lines.append("- Per-product engineering packets (capabilities, target company type, IP rules, NDA-first sequence)")
    lines.append("- Manufacturer/engineering target search categories and required credentials (no named vendors)")
    lines.append("- CAD/engineering deliverables checklist for NDA-verified engagements")
    lines.append("")
    lines.append("## Products (concept stage)")
    for p in products:
        lines.append(f"- **{p['name']}** — {p['stage']}. {p['summary']}")
    lines.append("")
    lines.append("## Next verified human actions")
    lines.append("1. Select candidate firms using the target categories/queries; verify credentials independently.")
    lines.append("2. Send non-confidential inquiry only (no enabling details).")
    lines.append("3. Have mutual NDA reviewed and signed by an authorized human signatory; verify authority and countersignature.")
    lines.append("4. Only after verified NDA: release confidential package and request feasibility + prototype quote.")
    lines.append("5. Execute written agreement (IP assignment, SOW, confidentiality) before any paid work or production commitment.")
    lines.append("")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def main() -> int:
    try:
        root = repo_root()
        generated_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
        products = load_products(root)

        out_dir = root / "deal-desk" / "products"
        out_dir.mkdir(parents=True, exist_ok=True)

        packets = write_engineering_packets(root, products, generated_at)
        targets = write_manufacturer_targets(root, products, generated_at)
        checklist = write_cad_checklist(root, products, generated_at)
        report = write_research_report(root, products, generated_at)

        # Minimal stdout for logs (no sensitive data)
        print("tekron_engineering: ok")
        print(f" products: {len(products)}")
        for p in [packets, targets, checklist, report]:
            print(f" wrote: {p.relative_to(root).as_posix()}")
        return 0
    except Exception as e:
        # Safe failure: do not crash workflow; emit minimal error.
        try:
            sys.stderr.write(f"tekron_engineering: error: {e}\n")
        except Exception:
            pass
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
