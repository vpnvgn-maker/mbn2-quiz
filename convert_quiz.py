import fitz
import json
import re

PDF_PATH = "MDKKU-Quiz-Practice.pdf"
OUTPUT_PATH = "mbn2_questions.json"

doc = fitz.open(PDF_PATH)
full_text = "\n".join(page.get_text("text") for page in doc)
full_text = full_text.replace("\r\n", "\n").replace("\r", "\n")
full_text = full_text.replace("\xa0", " ")

# Normalize Greek lookalike letters used in some options
full_text = re.sub(r"(?m)^(\s*)Α\.", r"\1A.", full_text)
full_text = re.sub(r"(?m)^(\s*)Β\.", r"\1B.", full_text)
full_text = re.sub(r"(?m)^(\s*)Ε\.", r"\1E.", full_text)

print("Pages:", len(doc))
print("Total chars:", len(full_text))

# Split questions vs answer key
split_m = re.search(r"Answer\s+Key\s*\(เฉลย\)", full_text)
if split_m:
    q_text = full_text[:split_m.start()]
    ans_text = full_text[split_m.end():]
else:
    q_text = full_text
    ans_text = ""

print("Question section chars:", len(q_text))
print("Answer section chars:", len(ans_text))

if "ส่วนที่ 2:" in ans_text:
    short_key = ans_text.split("ส่วนที่ 2:")[0]
    detail_sec = ans_text.split("ส่วนที่ 2:")[1]
else:
    short_key = ans_text
    detail_sec = ""

answer_map = {}
for m in re.finditer(r"(\d{1,3})\.\s*([A-E])\b", short_key):
    answer_map[int(m.group(1))] = m.group(2)

expl_map = {}
if detail_sec:
    detail_blocks = re.split(r"(?m)^\s*(?=\d{1,3}\.\s*คำตอบ:)", detail_sec)
    for block in detail_blocks:
        m = re.match(
            r"^\s*(\d{1,3})\.\s*คำตอบ:.*?(?:คำอธิบาย:\s*(.*))",
            block,
            re.S,
        )
        if m:
            txt = re.sub(r"\s+", " ", m.group(2)).strip()
            expl_map[int(m.group(1))] = txt

print("Answers found:", len(answer_map))
print("Explanations found:", len(expl_map))

RULES = [
    ("L1 Mitochondrial Functions", [
        "mitochondria", "cellular respiration", "oxphos",
        "complex i", "complex ii", "complex iii",
        "complex iv", "complex v", "ucp1",
        "brown adipose", "mitophagy", "pink1",
        "cytochrome c", "vdac", "ros", "superoxide",
    ]),
    ("L2 Pyruvate Oxidation & TCA cycle", [
        "tca", "citric acid", "krebs",
        "pyruvate dehydrogenase", "pdh", "anaplerosis",
        "acetyl-coa oxidation", "amphibolic",
    ]),
    ("L3-4 Glycolysis, Fructose & Galactose", [
        "glycolysis", "fructose", "galactose", "pfk",
        "warburg", "hexokinase", "glucokinase",
        "enolase", "naf", "rapoport", "aldolase",
        "g6pd", "pentose phosphate",
    ]),
    ("L5 Gluconeogenesis", [
        "gluconeogenesis", "pepck",
        "pyruvate carboxylase", "cori cycle",
        "glucose-6-phosphatase",
    ]),
    ("L6 Glycogen Metabolism", [
        "glycogen", "von gierke", "mcardle",
        "glycogenin", "phosphorylase", "debranching",
    ]),
    ("L7-8 Lipid Metabolism", [
        "lipid", "fatty acid", "beta-oxidation",
        "ketone", "ketogenesis", "carnitine",
        "lipolysis", "lipogenesis", "cholesterol",
        "statin", "hmg-coa", "arachidonic",
        "phospholipid", "eicosanoid", "refsum",
        "zellweger", "malonyl-coa", "acc",
    ]),
    ("L9 Lipoprotein Metabolism", [
        "lipoprotein", "hdl", "ldl", "vldl",
        "chylomicron", "apo", "lpl", "lcat",
        "pcsk9", "fibrate", "atherosclerosis",
        "foam cell",
    ]),
    ("L10-11 Amino Acid & Urea Cycle", [
        "amino acid", "urea cycle", "ammonia",
        "hyperammonemia", "pku", "phenylalanine",
        "alkaptonuria", "msud", "maple syrup",
        "homocystinuria", "albinism", "creatine",
        "transamination", "glutamine", "alanine",
        "nitric oxide", "serotonin", "melatonin",
        "dopamine", "bh4", "benzoate", "phenylbutyrate",
    ]),
    ("L12-13 Nucleotide Metabolism", [
        "nucleotide", "purine", "pyrimidine",
        "lesch-nyhan", "gout", "uric acid",
        "allopurinol", "orotic", "prpp",
        "xanthine oxidase", "methotrexate", "5-fu",
        "5-fluorouracil", "ribonucleotide reductase",
        "ada", "pnp", "hgprt",
    ]),
    ("L14 Energy Expenditure", [
        "energy expenditure", "bmr", "rmr", "ree",
        "tef", "thermic effect", "respiratory quotient",
        "respiratory exchange ratio", "rq", "rer",
        "calorimetry", "douglas bag", "thermogenesis",
        "du bois",
    ]),
    ("L15-16 Food and Nutrients", [
        "nutrition", "vitamin", "mineral", "folate",
        "folic", "thiamine", "niacin", "pellagra",
        "beriberi", "rickets", "scurvy", "cobalamin",
        "b12", "iron", "ferritin", "tibc", "zinc",
        "iodine", "amdr", "rda", "myplate",
        "food plate", "glycemic index", "omega-3",
        "trans fat", "fish oil", "fiber", "serving",
    ]),
    ("L17-18 Digestion, Absorption & Transport", [
        "digestion", "absorption", "secretin", "cck",
        "cholecystokinin", "gip", "gastrin", "motilin",
        "bile", "emulsification", "pancreatitis",
        "amylase", "lipase", "trypsin", "pepsin",
        "lactase", "celiac", "gluten", "ors", "sglt1",
        "orlistat", "omeprazole", "cholestyramine",
        "ezetimibe", "brush border", "steatorrhea",
        "peyer", "m cell", "ens", "ileum",
    ]),
    ("L19 Nutritional Assessment", [
        "nutritional assessment", "bmi",
        "waist circumference", "skinfold", "bia",
        "bioelectrical impedance", "mamc", "mac",
        "kwashiorkor", "marasmus", "prealbumin",
        "malnutrition", "flag sign", "flaky paint",
        "muscle mass", "lean body mass",
    ]),
    ("L20-21 Liver Function & Blood Chemistry", [
        "liver function", "alt", "ast", "alp", "ggt",
        "albumin", "prothrombin", "cirrhosis",
        "ascites", "stellate", "kupffer",
        "acetaminophen", "nac", "alcohol",
        "acetaldehyde", "cyp2e1", "ser",
        "detoxification",
    ]),
    ("L20-21 Heme & Bilirubin Metabolism", [
        "heme", "bilirubin", "jaundice", "porphyria",
        "porphyrin", "ala synthase", "ferrochelatase",
        "hemin", "hemoprotein", "myoglobin",
        "phototherapy", "bilirubinuria",
    ]),
    ("L22-23 Integration of Metabolism", [
        "integration", "starvation", "fasting",
        "fed state", "well-fed", "exercise",
        "marathon", "sprint", "phosphagen", "insulin",
        "glucagon", "cortisol", "epinephrine",
        "leptin", "adiponectin", "irisin", "glp-1",
        "metformin", "tzd", "diabetes", "dka",
        "cushing", "addison", "hyperthyroidism",
        "sepsis", "stress",
    ]),
]

def guess_lecture(tag, text):
    s = (tag + " " + text).lower()
    for lec, keys in RULES:
        if any(k in s for k in keys):
            return lec
    return "Other / Unclassified"

# Remove header line
q_text = re.sub(r"MDKKUQUIZ.*?\n", "", q_text)

# Split cleanly on lines starting with question number (1. to 756.)
pattern = re.compile(r"(?m)^\s*(?=\d{1,3}\.\s)")
blocks = pattern.split(q_text)
print("Raw blocks:", len(blocks))

questions = []
seen = set()

for block in blocks:
    m_num = re.match(r"^\s*(\d{1,3})\.\s+(.*)", block, re.S)
    if not m_num:
        continue
    q_num = int(m_num.group(1))
    if not (1 <= q_num <= 756) or q_num in seen:
        continue

    body = m_num.group(2).strip()
    # Must contain option markers A. and B. to be a real question block
    if not re.search(r"(?m)^\s*A\.", body) and "A. " not in body:
        continue

    tag_match = re.search(r"\[([^\]]+)\]", body)
    tag = re.sub(r"\s+", " ", tag_match.group(1)).strip() if tag_match else ""
    body_no_tag = re.sub(r"\[[^\]]*\]", "", body).strip()

    is_ai = any(x in tag for x in ["by AI", "by Al", "AI_", "Al_"])
    source = "ai" if is_ai else "real"
    if is_ai:
        year = "AI Generated"
    elif "49" in tag:
        year = "MBN 49"
    elif "50" in tag:
        year = "MBN 50"
    elif "51" in tag:
        year = "MBN 51"
    elif "52" in tag:
        year = "MBN2 52FMT"
    else:
        year = "Other"

    # Split options A. through E.
    opt_parts = re.split(r"(?m)^\s*(?=[A-E]\.\s*)", body_no_tag)
    if len(opt_parts) < 3:
        opt_parts = re.split(r"(?=\b[A-E]\.\s)", body_no_tag)

    stem = re.sub(r"\s+", " ", opt_parts[0]).strip()
    options = []
    for opt in opt_parts[1:]:
        oc = re.sub(r"\s+", " ", opt).strip()
        oc = re.sub(r"^[A-E]\.\s*", "", oc)
        if oc:
            options.append(oc)

    if len(options) >= 2:
        ans_letter = answer_map.get(q_num, "")
        ans_index = ord(ans_letter) - ord("A") if ans_letter in "ABCDE" else -1
        questions.append({
            "id": q_num,
            "question": stem,
            "options": options[:5],
            "answer": ans_index,
            "answerLetter": ans_letter,
            "explanation": expl_map.get(q_num, ""),
            "tag": tag,
            "source": source,
            "year": year,
            "lecture": guess_lecture(tag, stem),
        })
        seen.add(q_num)

questions.sort(key=lambda x: x["id"])

with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
    json.dump(questions, f, ensure_ascii=False, indent=2)

print(f"Done! Converted {len(questions)} questions -> {OUTPUT_PATH}")
if len(questions) == 0:
    print("DEBUG first 500 chars of q_text:")
    print(repr(q_text[:500]))
