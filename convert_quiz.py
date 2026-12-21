import fitz
import json
import re

PDF_PATH = "MDKKU-Quiz-Practice.pdf"
OUTPUT_PATH = "mbn2_questions.json"

doc = fitz.open(PDF_PATH)
full_text = "\n".join(page.get_text("text") for page in doc)

parts = full_text.split("Answer Key (เฉลย)")
q_text = parts[0]
ans_text = parts[1] if len(parts) > 1 else ""

if "ส่วนที่ 2:" in ans_text:
    short_key = ans_text.split("ส่วนที่ 2:")[0]
    detail_sec = ans_text.split("ส่วนที่ 2:")[1]
else:
    short_key = ans_text
    detail_sec = ""

answer_map = {
    int(m.group(1)): m.group(2)
    for m in re.finditer(r"(\d+)\.\s*([A-E])", short_key)
}

expl_map = {}
if detail_sec:
    blocks = re.split(r"\n(?=\d+\.\s*คำตอบ:)", detail_sec)
    for block in blocks:
        m = re.match(
            r"(\d+)\.\s*คำตอบ:.*?(?:คำอธิบาย:\s*(.*))",
            block,
            re.S,
        )
        if m:
            txt = re.sub(r"\s+", " ", m.group(2)).strip()
            expl_map[int(m.group(1))] = txt

RULES = [
    (
        "L1 Mitochondrial Functions",
        [
            "mitochondria", "cellular respiration", "oxphos",
            "complex i", "complex ii", "complex iii",
            "complex iv", "complex v", "ucp1",
            "brown adipose", "mitophagy", "pink1",
            "cytochrome c", "vdac", "ros", "superoxide",
        ],
    ),
    (
        "L2 Pyruvate Oxidation & TCA cycle",
        [
            "tca", "citric acid", "krebs",
            "pyruvate dehydrogenase", "pdh", "anaplerosis",
            "acetyl-coa oxidation", "amphibolic",
        ],
    ),
    (
        "L3-4 Glycolysis, Fructose & Galactose",
        [
            "glycolysis", "fructose", "galactose", "pfk",
            "warburg", "hexokinase", "glucokinase",
            "enolase", "naf", "rapoport", "aldolase",
            "g6pd", "pentose phosphate",
        ],
    ),
    (
        "L5 Gluconeogenesis",
        [
            "gluconeogenesis", "pepck",
            "pyruvate carboxylase", "cori cycle",
            "glucose-6-phosphatase",
        ],
    ),
    (
        "L6 Glycogen Metabolism",
        [
            "glycogen", "von gierke", "mcardle",
            "glycogenin", "phosphorylase", "debranching",
        ],
    ),
    (
        "L7-8 Lipid Metabolism",
        [
            "lipid", "fatty acid", "beta-oxidation",
            "ketone", "ketogenesis", "carnitine",
            "lipolysis", "lipogenesis", "cholesterol",
            "statin", "hmg-coa", "arachidonic",
            "phospholipid", "eicosanoid", "refsum",
            "zellweger", "malonyl-coa", "acc",
        ],
    ),
    (
        "L9 Lipoprotein Metabolism",
        [
            "lipoprotein", "hdl", "ldl", "vldl",
            "chylomicron", "apo", "lpl", "lcat",
            "pcsk9", "fibrate", "atherosclerosis",
            "foam cell",
        ],
    ),
    (
        "L10-11 Amino Acid & Urea Cycle",
        [
            "amino acid", "urea cycle", "ammonia",
            "hyperammonemia", "pku", "phenylalanine",
            "alkaptonuria", "msud", "maple syrup",
            "homocystinuria", "albinism", "creatine",
            "transamination", "glutamine", "alanine",
            "nitric oxide", "serotonin", "melatonin",
            "dopamine", "bh4", "benzoate", "phenylbutyrate",
        ],
    ),
    (
        "L12-13 Nucleotide Metabolism",
        [
            "nucleotide", "purine", "pyrimidine",
            "lesch-nyhan", "gout", "uric acid",
            "allopurinol", "orotic", "prpp",
            "xanthine oxidase", "methotrexate", "5-fu",
            "5-fluorouracil", "ribonucleotide reductase",
            "ada", "pnp", "hgprt",
        ],
    ),
    (
        "L14 Energy Expenditure",
        [
            "energy expenditure", "bmr", "rmr", "ree",
            "tef", "thermic effect", "respiratory quotient",
            "respiratory exchange ratio", "rq", "rer",
            "calorimetry", "douglas bag", "thermogenesis",
            "du bois",
        ],
    ),
    (
        "L15-16 Food and Nutrients",
        [
            "nutrition", "vitamin", "mineral", "folate",
            "folic", "thiamine", "niacin", "pellagra",
            "beriberi", "rickets", "scurvy", "cobalamin",
            "b12", "iron", "ferritin", "tibc", "zinc",
            "iodine", "amdr", "rda", "myplate",
            "food plate", "glycemic index", "omega-3",
            "trans fat", "fish oil", "fiber", "serving",
        ],
    ),
    (
        "L17-18 Digestion, Absorption & Transport",
        [
            "digestion", "absorption", "secretin", "cck",
            "cholecystokinin", "gip", "gastrin", "motilin",
            "bile", "emulsification", "pancreatitis",
            "amylase", "lipase", "trypsin", "pepsin",
            "lactase", "celiac", "gluten", "ors", "sglt1",
            "orlistat", "omeprazole", "cholestyramine",
            "ezetimibe", "brush border", "steatorrhea",
            "peyer", "m cell", "ens", "ileum",
        ],
    ),
    (
        "L19 Nutritional Assessment",
        [
            "nutritional assessment", "bmi",
            "waist circumference", "skinfold", "bia",
            "bioelectrical impedance", "mamc", "mac",
            "kwashiorkor", "marasmus", "prealbumin",
            "malnutrition", "flag sign", "flaky paint",
            "muscle mass", "lean body mass",
        ],
    ),
    (
        "L20-21 Liver Function & Blood Chemistry",
        [
            "liver function", "alt", "ast", "alp", "ggt",
            "albumin", "prothrombin", "cirrhosis",
            "ascites", "stellate", "kupffer",
            "acetaminophen", "nac", "alcohol",
            "acetaldehyde", "cyp2e1", "ser",
            "detoxification",
        ],
    ),
    (
        "L20-21 Heme & Bilirubin Metabolism",
        [
            "heme", "bilirubin", "jaundice", "porphyria",
            "porphyrin", "ala synthase", "ferrochelatase",
            "hemin", "hemoprotein", "myoglobin",
            "phototherapy", "bilirubinuria",
        ],
    ),
    (
        "L22-23 Integration of Metabolism",
        [
            "integration", "starvation", "fasting",
            "fed state", "well-fed", "exercise",
            "marathon", "sprint", "phosphagen", "insulin",
            "glucagon", "cortisol", "epinephrine",
            "leptin", "adiponectin", "irisin", "glp-1",
            "metformin", "tzd", "diabetes", "dka",
            "cushing", "addison", "hyperthyroidism",
            "sepsis", "stress",
        ],
    ),
]

def guess_lecture(tag, text):
    s = (tag + " " + text).lower()
    for lec, keys in RULES:
        if any(k in s for k in keys):
            return lec
    return "Other / Unclassified"

questions = []
q_text = re.sub(r"MDKKUQUIZ.*?\n", "", q_text)
for block in re.split(r"\n(?=\d{1,3}\.\s+)", "\n" + q_text):
    m_num = re.match(r"^(\d{1,3})\.\s+(.*)", block, re.S)
    if not m_num:
        continue
    q_num = int(m_num.group(1))
    if not (1 <= q_num <= 756):
        continue
    body = m_num.group(2).strip()
    tag_match = re.search(r"\[([^\]]+)\]", body)
    tag = tag_match.group(1).strip() if tag_match else ""
    body_no_tag = re.sub(r"\[[^\]]+\]", "", body).strip()

    is_ai = any(x in tag for x in ["by AI", "by Al", "AI_", "Al_"])
    source = "ai" if is_ai else "real"
with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
    json.dump(questions, f, ensure_ascii=False, indent=2)

print(f"Done! Converted {len(questions)} questions -> {OUTPUT_PATH}")
