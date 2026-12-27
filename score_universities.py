"""Score and rank 25 private Indian universities for AI-enabled campus fit (public data only)."""

from __future__ import annotations

from pathlib import Path

import openpyxl
from openpyxl.styles import Font, PatternFill

OUT_DIR = Path("outputs")

# Public-data dataset of 25 prominent private / deemed Indian universities with Engineering & AI/CS programs.
# Features (100 pts max):
# 1. nirf_pts (0-20): Based on NIRF 2024 Engineering rank (Top 25 -> 20, 26-50 -> 16, 51-100 -> 12, 101-150 -> 8, Unranked/Overall only -> 5)
# 2. naac_pts (0-15): Based on NAAC accreditation (A++ -> 15, A+ -> 12, A -> 9, B+/New -> 6)
# 3. ai_program_pts (0-20): Publicly offered dedicated B.Tech/M.Tech AI, DS, ML specializations & AI research centers (0-20)
# 4. tech_scale_pts (0-15): Publicly reported engineering/CSE student intake & multi-campus tech scale (0-15)
# 5. industry_eco_pts (0-15): Publicly documented TBI/incubators, industry CoEs (NVIDIA/AWS/Microsoft/IBM), hackathons (0-15)
# 6. digital_autonomy_pts (0-15): Deemed/Private university curriculum autonomy, NEP-2020 flexibility & LMS/digital readiness (0-15)

UNIVERSITIES = [
    {
        "name": "Vellore Institute of Technology (VIT)",
        "city_state": "Vellore, Tamil Nadu",
        "nirf_2024_eng": "11",
        "naac": "A++",
        "nirf_pts": 20,
        "naac_pts": 15,
        "ai_program_pts": 20,
        "tech_scale_pts": 15,
        "industry_eco_pts": 14,
        "digital_autonomy_pts": 14,
        "public_notes": "NIRF #11 Engg; NAAC A++; dedicated B.Tech CSE (AI & ML, Data Science); massive tech intake across Vellore/Chennai/AP/Bhopal; VIT-TBI & FFCS digital curriculum.",
    },
    {
        "name": "SRM Institute of Science and Technology (SRMIST)",
        "city_state": "Chennai, Tamil Nadu",
        "nirf_2024_eng": "13",
        "naac": "A++",
        "nirf_pts": 20,
        "naac_pts": 15,
        "ai_program_pts": 19,
        "tech_scale_pts": 15,
        "industry_eco_pts": 14,
        "digital_autonomy_pts": 13,
        "public_notes": "NIRF #13 Engg; NAAC A++; School of Computing with dedicated AI, Data Science & Big Data programs; large student base; active startup & industry labs.",
    },
    {
        "name": "BITS Pilani",
        "city_state": "Pilani, Rajasthan",
        "nirf_2024_eng": "20",
        "naac": "A",
        "nirf_pts": 20,
        "naac_pts": 9,
        "ai_program_pts": 18,
        "tech_scale_pts": 12,
        "industry_eco_pts": 15,
        "digital_autonomy_pts": 15,
        "public_notes": "NIRF #20 Engg; Institute of Eminence (IoE); APPCAIR (AI Research Centre); elite coding/startup culture (PIEDS); high autonomy for AI-native pedagogy.",
    },
    {
        "name": "Amrita Vishwa Vidyapeetham",
        "city_state": "Coimbatore, Tamil Nadu",
        "nirf_2024_eng": "23",
        "naac": "A++",
        "nirf_pts": 20,
        "naac_pts": 15,
        "ai_program_pts": 18,
        "tech_scale_pts": 13,
        "industry_eco_pts": 14,
        "digital_autonomy_pts": 13,
        "public_notes": "NIRF #23 Engg; NAAC A++; dedicated School of AI & B.Tech AI/DS; Amrita TBI; strong research & multi-campus digital LMS.",
    },
    {
        "name": "Manipal Academy of Higher Education (MAHE / MIT)",
        "city_state": "Manipal, Karnataka",
        "nirf_2024_eng": "50 (Overall #4 Univ)",
        "naac": "A++",
        "nirf_pts": 16,
        "naac_pts": 15,
        "ai_program_pts": 18,
        "tech_scale_pts": 13,
        "industry_eco_pts": 14,
        "digital_autonomy_pts": 14,
        "public_notes": "NIRF #50 Engg (#4 University); NAAC A++; dedicated Dept of Data Science & Computer Applications, B.Tech AI & ML; MUTBI incubator.",
    },
    {
        "name": "Thapar Institute of Engineering and Technology",
        "city_state": "Patiala, Punjab",
        "nirf_2024_eng": "29",
        "naac": "A+",
        "nirf_pts": 16,
        "naac_pts": 12,
        "ai_program_pts": 17,
        "tech_scale_pts": 12,
        "industry_eco_pts": 13,
        "digital_autonomy_pts": 13,
        "public_notes": "NIRF #29 Engg; NAAC A+; B.E. AI & ML / Robotics; NVIDIA & industry partnerships; Science & Tech Entrepreneurs Park (STEP).",
    },
    {
        "name": "Chandigarh University",
        "city_state": "Mohali, Punjab",
        "nirf_2024_eng": "32",
        "naac": "A+",
        "nirf_pts": 16,
        "naac_pts": 12,
        "ai_program_pts": 17,
        "tech_scale_pts": 14,
        "industry_eco_pts": 13,
        "digital_autonomy_pts": 12,
        "public_notes": "NIRF #32 Engg; NAAC A+; IBM/Microsoft-aligned AI & Data Science specializations; large CSE intake; strong hackathon & patent volume.",
    },
    {
        "name": "KIIT (Kalinga Institute of Industrial Technology)",
        "city_state": "Bhubaneswar, Odisha",
        "nirf_2024_eng": "37",
        "naac": "A++",
        "nirf_pts": 16,
        "naac_pts": 15,
        "ai_program_pts": 16,
        "tech_scale_pts": 14,
        "industry_eco_pts": 13,
        "digital_autonomy_pts": 12,
        "public_notes": "NIRF #37 Engg; NAAC A++; Institute of Eminence tag; School of Computer Engineering with AI/ML tracks; KIIT-TBI.",
    },
    {
        "name": "Amity University",
        "city_state": "Noida, Uttar Pradesh",
        "nirf_2024_eng": "30",
        "naac": "A+",
        "nirf_pts": 16,
        "naac_pts": 12,
        "ai_program_pts": 16,
        "tech_scale_pts": 14,
        "industry_eco_pts": 12,
        "digital_autonomy_pts": 12,
        "public_notes": "NIRF #30 Engg; NAAC A+; B.Tech AI & Data Science; large multi-campus network; Amity Innovation Incubator.",
    },
    {
        "name": "Siksha 'O' Anusandhan (SOA)",
        "city_state": "Bhubaneswar, Odisha",
        "nirf_2024_eng": "26",
        "naac": "A++",
        "nirf_pts": 16,
        "naac_pts": 15,
        "ai_program_pts": 15,
        "tech_scale_pts": 13,
        "industry_eco_pts": 11,
        "digital_autonomy_pts": 12,
        "public_notes": "NIRF #26 Engg; NAAC A++; ITER engineering wing with CSE/AI & DS programs; strong regional tech intake.",
    },
    {
        "name": "SASTRA Deemed University",
        "city_state": "Thanjavur, Tamil Nadu",
        "nirf_2024_eng": "38",
        "naac": "A++",
        "nirf_pts": 16,
        "naac_pts": 15,
        "ai_program_pts": 15,
        "tech_scale_pts": 12,
        "industry_eco_pts": 12,
        "digital_autonomy_pts": 12,
        "public_notes": "NIRF #38 Engg; NAAC A++; B.Tech AI & Data Science; strong coding placement record and FIRST-TBI incubator.",
    },
    {
        "name": "Lovely Professional University (LPU)",
        "city_state": "Phagwara, Punjab",
        "nirf_2024_eng": "50",
        "naac": "A++",
        "nirf_pts": 16,
        "naac_pts": 15,
        "ai_program_pts": 16,
        "tech_scale_pts": 15,
        "industry_eco_pts": 12,
        "digital_autonomy_pts": 12,
        "public_notes": "NIRF #50 Engg; NAAC A++; massive residential tech campus; B.Tech CSE (AI & ML, Data Science) with industry tie-ups.",
    },
    {
        "name": "KL University (KLEF)",
        "city_state": "Vaddeswaram, Andhra Pradesh",
        "nirf_2024_eng": "35",
        "naac": "A++",
        "nirf_pts": 16,
        "naac_pts": 15,
        "ai_program_pts": 16,
        "tech_scale_pts": 13,
        "industry_eco_pts": 11,
        "digital_autonomy_pts": 11,
        "public_notes": "NIRF #35 Engg; NAAC A++; B.Tech AI & DS; dedicated coding & skilling ecosystem.",
    },
    {
        "name": "Kalasalingam Academy of Research and Education",
        "city_state": "Krishnankoil, Tamil Nadu",
        "nirf_2024_eng": "36",
        "naac": "A++",
        "nirf_pts": 16,
        "naac_pts": 15,
        "ai_program_pts": 15,
        "tech_scale_pts": 11,
        "industry_eco_pts": 11,
        "digital_autonomy_pts": 11,
        "public_notes": "NIRF #36 Engg; NAAC A++; B.Tech AI & ML / Data Science; strong research output in NIRF.",
    },
    {
        "name": "UPES (University of Petroleum and Energy Studies)",
        "city_state": "Dehradun, Uttarakhand",
        "nirf_2024_eng": "42",
        "naac": "A",
        "nirf_pts": 16,
        "naac_pts": 9,
        "ai_program_pts": 16,
        "tech_scale_pts": 12,
        "industry_eco_pts": 12,
        "digital_autonomy_pts": 13,
        "public_notes": "NIRF #42 Engg; School of Computer Science with AI & ML, Cloud & Data Science; Runway incubator.",
    },
    {
        "name": "Graphic Era (Deemed to be University)",
        "city_state": "Dehradun, Uttarakhand",
        "nirf_2024_eng": "52",
        "naac": "A+",
        "nirf_pts": 12,
        "naac_pts": 12,
        "ai_program_pts": 15,
        "tech_scale_pts": 12,
        "industry_eco_pts": 11,
        "digital_autonomy_pts": 12,
        "public_notes": "NIRF #52 Engg; NAAC A+; B.Tech CSE (AI & DS); strong regional placement focus in North India.",
    },
    {
        "name": "Saveetha Institute of Medical and Technical Sciences",
        "city_state": "Chennai, Tamil Nadu",
        "nirf_2024_eng": "53",
        "naac": "A++",
        "nirf_pts": 12,
        "naac_pts": 15,
        "ai_program_pts": 14,
        "tech_scale_pts": 11,
        "industry_eco_pts": 11,
        "digital_autonomy_pts": 11,
        "public_notes": "NIRF #53 Engg; NAAC A++; B.Tech AI & Data Science; high publication volume.",
    },
    {
        "name": "Sathyabama Institute of Science and Technology",
        "city_state": "Chennai, Tamil Nadu",
        "nirf_2024_eng": "66",
        "naac": "A++",
        "nirf_pts": 12,
        "naac_pts": 15,
        "ai_program_pts": 14,
        "tech_scale_pts": 12,
        "industry_eco_pts": 11,
        "digital_autonomy_pts": 11,
        "public_notes": "NIRF #66 Engg; NAAC A++; B.E. CSE (AI & ML, Data Science); Sathyabama TBI.",
    },
    {
        "name": "Chitkara University",
        "city_state": "Rajpura, Punjab",
        "nirf_2024_eng": "94",
        "naac": "A+",
        "nirf_pts": 12,
        "naac_pts": 12,
        "ai_program_pts": 15,
        "tech_scale_pts": 12,
        "industry_eco_pts": 12,
        "digital_autonomy_pts": 12,
        "public_notes": "NIRF #94 Engg; NAAC A+; B.E. AI & ML; active Chitkara Innovation Incubator (CURIN) & industry-integrated coding tracks.",
    },
    {
        "name": "Shiv Nadar University (Institution of Eminence)",
        "city_state": "Greater Noida, Uttar Pradesh",
        "nirf_2024_eng": "61 (Overall)",
        "naac": "A",
        "nirf_pts": 12,
        "naac_pts": 9,
        "ai_program_pts": 16,
        "tech_scale_pts": 9,
        "industry_eco_pts": 13,
        "digital_autonomy_pts": 14,
        "public_notes": "NIRF #61 Overall; IoE status; strong research-led CSE & Data Science; Atal Incubation Centre (AIC-SNU).",
    },
    {
        "name": "PES University",
        "city_state": "Bengaluru, Karnataka",
        "nirf_2024_eng": "101-150 Band",
        "naac": "A",
        "nirf_pts": 8,
        "naac_pts": 9,
        "ai_program_pts": 17,
        "tech_scale_pts": 13,
        "industry_eco_pts": 14,
        "digital_autonomy_pts": 13,
        "public_notes": "NIRF 101-150 Engg; Bengaluru tech-hub advantage; dedicated B.Tech AI & ML; Centre for Data Science & Applied ML; strong startup/placement ecosystem.",
    },
    {
        "name": "Symbiosis International (SIT Pune)",
        "city_state": "Pune, Maharashtra",
        "nirf_2024_eng": "31 (Overall Univ)",
        "naac": "A++",
        "nirf_pts": 12,
        "naac_pts": 15,
        "ai_program_pts": 15,
        "tech_scale_pts": 10,
        "industry_eco_pts": 12,
        "digital_autonomy_pts": 13,
        "public_notes": "NAAC A++; Symbiosis Centre for Applied AI (SCAAI); B.Tech AI & ML; strong Pune IT industry linkages.",
    },
    {
        "name": "NMIMS (Mukesh Patel School of Tech Management & Engg)",
        "city_state": "Mumbai, Maharashtra",
        "nirf_2024_eng": "101-150 Band",
        "naac": "A+",
        "nirf_pts": 8,
        "naac_pts": 12,
        "ai_program_pts": 15,
        "tech_scale_pts": 11,
        "industry_eco_pts": 12,
        "digital_autonomy_pts": 13,
        "public_notes": "NAAC A+; B.Tech Data Science & AI; Mumbai enterprise proximity; AIC-NMIMS incubation.",
    },
    {
        "name": "Bennett University (Times Group)",
        "city_state": "Greater Noida, Uttar Pradesh",
        "nirf_2024_eng": "Unranked",
        "naac": "A+",
        "nirf_pts": 5,
        "naac_pts": 12,
        "ai_program_pts": 16,
        "tech_scale_pts": 11,
        "industry_eco_pts": 13,
        "digital_autonomy_pts": 13,
        "public_notes": "NAAC A+; NVIDIA DGX SuperPOD AI lab & LeadingIndia.ai initiative; B.Tech CSE (AI, Data Science); Bennett Hatchery.",
    },
    {
        "name": "BML Munjal University",
        "city_state": "Gurugram, Haryana",
        "nirf_2024_eng": "Unranked",
        "naac": "A",
        "nirf_pts": 5,
        "naac_pts": 9,
        "ai_program_pts": 14,
        "tech_scale_pts": 9,
        "industry_eco_pts": 12,
        "digital_autonomy_pts": 13,
        "public_notes": "Hero Group backed; School of Engineering & Tech with AI/DS tracks; Propel incubator; strong experiential/industry-led curriculum.",
    },
]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    scored = []
    for u in UNIVERSITIES:
        total = (
            u["nirf_pts"]
            + u["naac_pts"]
            + u["ai_program_pts"]
            + u["tech_scale_pts"]
            + u["industry_eco_pts"]
            + u["digital_autonomy_pts"]
        )
        scored.append({**u, "total_score": total})

    scored.sort(key=lambda x: (-x["total_score"], -x["nirf_pts"], x["name"]))
    for idx, row in enumerate(scored, start=1):
        row["rank"] = idx

    # Write Excel
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "University_AI_Campus_Ranking"

    headers = [
        "Rank",
        "University",
        "City / State",
        "NIRF 2024 Engg",
        "NAAC",
        "NIRF Score (20)",
        "NAAC Score (15)",
        "AI/DS Depth (20)",
        "Tech Scale (15)",
        "Industry/TBI (15)",
        "Autonomy/Digital (15)",
        "Total Score (100)",
        "Public Evidence Summary",
    ]
    ws.append(headers)
    header_fill = PatternFill("solid", fgColor="1F4E78")
    header_font = Font(color="FFFFFF", bold=True)
    for c in range(1, len(headers) + 1):
        cell = ws.cell(1, c)
        cell.fill = header_fill
        cell.font = header_font

    for r in scored:
        ws.append(
            [
                r["rank"],
                r["name"],
                r["city_state"],
                r["nirf_2024_eng"],
                r["naac"],
                r["nirf_pts"],
                r["naac_pts"],
                r["ai_program_pts"],
                r["tech_scale_pts"],
                r["industry_eco_pts"],
                r["digital_autonomy_pts"],
                r["total_score"],
                r["public_notes"],
            ]
        )

    # Feature Rubric Sheet
    ws2 = wb.create_sheet("Scoring_Rubric")
    ws2.append(["Feature", "Max Points", "Public Data Basis", "Why It Matters for an AI-Enabled Campus (Coding Pro)"])
    for c in range(1, 5):
        cell = ws2.cell(1, c)
        cell.fill = header_fill
        cell.font = header_font
    rubric = [
        ("NIRF 2024 Standing", 20, "MoE NIRF 2024 Engineering/Overall rank", "Signals academic rigor, faculty quality, and institutional credibility."),
        ("NAAC Accreditation", 15, "Public NAAC grade (A++=15, A+=12, A=9)", "Indicates governance maturity and quality-assurance readiness."),
        ("AI / DS Program Depth", 20, "Official B.Tech/M.Tech AI, ML, DS curricula & AI centers", "Universities already teaching AI/DS adopt AI coding & campus copilots fastest."),
        ("Tech Student Scale", 15, "Estimated engineering/CSE intake & multi-campus footprint", "Larger tech cohorts maximize per-seat ROI for Coding Pro."),
        ("Industry & Innovation Ecosystem", 15, "TBIs, NVIDIA/AWS/IBM CoEs, hackathons", "Active industry/startup ecosystems value hands-on AI tooling."),
        ("Digital & Curriculum Autonomy", 15, "Deemed/Private autonomy, NEP-2020 flexibility, LMS adoption", "Private/deemed universities can approve & deploy campus-wide AI platforms in weeks."),
    ]
    for row in rubric:
        ws2.append(list(row))

    xlsx_path = OUT_DIR / "university_scoring.xlsx"
    wb.save(xlsx_path)

    # Print Top 10
    print("=== TOP 10 PRIVATE INDIAN UNIVERSITIES FOR AI-ENABLED CAMPUS ===")
    for r in scored[:10]:
        print(f"#{r['rank']:2d} | {r['total_score']:3d}/100 | {r['name']} ({r['city_state']})")
    print(f"\nSaved to {xlsx_path}")


if __name__ == "__main__":
    main()
