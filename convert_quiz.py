!pip install -q pymupdf
from google.colab import files
import fitz, json, re

print("กดปุ่ม Choose Files ด้านล่างเพื่อเลือกไฟล์ MDKKU-Quiz-Practice.pdf")
uploaded = files.upload()
PDF_PATH = list(uploaded.keys())[0]
OUTPUT_PATH = "mbn2_questions.json"

doc = fitz.open(PDF_PATH)
full_text = "\n".join(page.get_text("text") for page in doc)

parts = full_text.split("Answer Key (เฉลย)")
q_text = parts[0]
ans_text = parts[1] if len(parts) > 1 else ""

short_key = ans_text.split("ส่วนที่ 2:")[0] if "ส่วนที่ 2:" in ans_text else ans_text
answer_map = {int(m.group(1)): m.group(2) for m in re.finditer(r'(\d+)\.\s*([A-E])', short_key)}

expl_map = {}
if "ส่วนที่ 2:" in ans_text:
    for block in re.split(r'\n(?=\d+\.\s*คำตอบ:)', ans_text.split("ส่วนที่ 2:")[1]):
        m = re.match(r'(\d+)\.\s*คำตอบ:.*?(?:คำอธิบาย:\s*(.*))', block, re.S)
        if m:
            expl_map[int(m.group(1))] = re.sub(r'\s+', ' ', m.group(2)).strip()

def guess_lecture(tag, text):
    s = (tag + " " + text).lower()
    if any(k in s for k in ["mitochondria", "cellular respiration", "oxphos", "complex i", "complex ii", "complex iii", "complex iv", "complex v", "ucp1", "brown adipose", "mitophagy", "pink1", "cytochrome c", "vdac", "ros", "superoxide"]):
        return "L1 Mitochondrial Functions"
    if any(k in s for k in ["tca", "citric acid", "krebs", "pyruvate dehydrogenase", "pdh", "anaplerosis", "acetyl-coa oxidation", "amphibolic"]):
        return "L2 Pyruvate Oxidation & TCA cycle"
    if any(k in s for k in ["glycolysis", "fructose", "galactose", "pfk", "warburg", "hexokinase", "glucokinase", "enolase", "naf", "rapoport", "aldolase", "g6pd", "pentose phosphate"]):
        return "L3-4 Glycolysis, Fructose & Galactose"
    if any(k in s for k in ["gluconeogenesis", "pepck", "pyruvate carboxylase", "cori cycle", "glucose-6-phosphatase"]):
        return "L5 Gluconeogenesis"
    if any(k in s for k in ["glycogen", "von gierke", "mcardle", "glycogenin", "phosphorylase", "debranching"]):
        return "L6 Glycogen Metabolism"
    if any(k in s for k in ["lipid", "fatty acid", "beta-oxidation", "ketone", "ketogenesis", "carnitine", "lipolysis", "lipogenesis", "cholesterol", "statin", "hmg-coa", "arachidonic", "phospholipid", "eicosanoid", "refsum", "zellweger", "malonyl-coa", "acc"]):
        return "L7-8 Lipid Metabolism"
    if any(k in s for k in ["lipoprotein", "hdl", "ldl", "vldl", "chylomicron", "apo", "lpl", "lcat", "pcsk9", "fibrate", "atherosclerosis", "foam cell"]):
        return "L9 Lipoprotein Metabolism"
    if any(k in s for k in ["amino acid", "urea cycle", "ammonia", "hyperammonemia", "pku", "phenylalanine", "alkaptonuria", "msud", "maple syrup", "homocystinuria", "albinism", "creatine", "transamination", "glutamine", "alanine", "nitric oxide", "serotonin", "melatonin", "dopamine", "bh4", "benzoate", "phenylbutyrate"]):
        return "L10-11 Amino Acid & Urea Cycle"
    if any(k in s for k in ["nucleotide", "purine", "pyrimidine", "lesch-nyhan", "gout", "uric acid", "allopurinol", "orotic", "prpp", "xanthine oxidase", "methotrexate", "5-fu", "5-fluorouracil", "ribonucleotide reductase", "ada", "pnp", "hgprt"]):
        return "L12-13 Nucleotide Metabolism"
    if any(k in s for k in ["energy expenditure", "bmr", "rmr", "ree", "tef", "thermic effect", "respiratory quotient", "respiratory exchange ratio", "rq", "rer", "calorimetry", "douglas bag", "thermogenesis", "du bois"]):
        return "L14 Energy Expenditure"
    if any(k in s for k in ["nutrition", "vitamin", "mineral", "folate", "folic", "thiamine", "niacin", "pellagra", "beriberi", "rickets", "scurvy", "cobalamin", "b12", "iron", "ferritin", "tibc", "zinc", "iodine", "amdr", "rda", "myplate", "food plate", "glycemic index", "omega-3", "trans fat", "fish oil", "fiber", "serving"]):
        return "L15-16 Food and Nutrients"
    if any(k in s for k in ["digestion", "absorption", "secretin", "cck", "cholecystokinin", "gip", "gastrin", "motilin", "bile", "emulsification", "pancreatitis", "amylase", "lipase", "trypsin", "pepsin", "lactase", "celiac", "gluten", "ors", "sglt1", "orlistat", "omeprazole", "cholestyramine", "ezetimibe", "brush border", "steatorrhea", "peyer", "m cell", "ens", "ileum"]):
        return "L17-18 Digestion, Absorption & Transport"
    if any(k in s for k in ["nutritional assessment", "bmi", "waist circumference", "skinfold", "bia", "bioelectrical impedance", "mamc", "mac", "kwashiorkor", "marasmus", "prealbumin", "malnutrition", "flag sign", "flaky paint", "muscle mass", "lean body mass"]):
        return "L19 Nutritional Assessment"
    if any(k in s for k in ["liver function", "alt", "ast", "alp", "ggt", "albumin", "prothrombin", "cirrhosis", "ascites", "stellate", "kupffer", "acetaminophen", "nac", "alcohol", "acetaldehyde", "cyp2e1", "ser", "detoxification"]):
        return "L20-21 Liver Function & Blood Chemistry"
    if any(k in s for k in ["heme", "bilirubin", "jaundice", "porphyria", "porphyrin", "ala synthase", "ferrochelatase", "hemin", "hemoprotein", "myoglobin", "phototherapy", "bilirubinuria"]):
        return "L20-21 Heme & Bilirubin Metabolism"
    if any(k in s for k in ["integration", "starvation", "fasting", "fed state", "well-fed", "exercise", "marathon", "sprint", "phosphagen", "insulin", "glucagon", "cortisol", "epinephrine", "leptin", "adiponectin", "irisin", "glp-1", "metformin", "tzd", "diabetes", "dka", "cushing", "addison", "hyperthyroidism", "sepsis", "stress"]):
        return "L22-23 Integration of Metabolism"
    return "Other / Unclassified"

questions = []
q_text = re.sub(r'MDKKUQUIZ.*?\n', '', q_text)
for block in re.split(r'\n(?=\d{1,3}\.\s+)', "\n" + q_text):
    m_num = re.match(r'^(\d{1,3})\.\s+(.*)', block, re.S)
    if not m_num:
        continue
    q_num = int(m_num.group(1))
    if not (1 <= q_num <= 756):
        continue
    body = m_num.group(2).strip()
    tag_match = re.search(r'\[([^\]]+)\]', body)
    tag = tag_match.group(1).strip() if tag_match else ""
    body_no_tag = re.sub(r'\[[^\]]+\]', '', body).strip()

    is_ai = any(x in tag for x in ["by AI", "by Al", "AI_", "Al_"])
    source = "ai" if is_ai else "real"
    year = "AI Generated" if is_ai else ("MBN 49" if "49" in tag else "MBN 50" if "50" in tag else "MBN 51" if "51" in tag else "MBN2 52FMT" if "52" in tag else "Other")

    opt_split = re.split(r'\n(?=[A-E]\.\s*)', body_no_tag)
    stem = re.sub(r'\s+', ' ', re.sub(r'^\d+\.\s*', '', opt_split[0])).strip()
    options = [re.sub(r'^[A-E]\.\s*', '', re.sub(r'\s+', ' ', opt).strip()) for opt in opt_split[1:] if opt.strip()]

    ans_letter = answer_map.get(q_num, "")
    ans_index = ord(ans_letter) - ord('A') if ans_letter in "ABCDE" else -1
    if len(options) >= 2:
        questions.append({
            "id": q_num, "question": stem, "options": options[:5],
            "answer": ans_index, "answerLetter": ans_letter,
            "explanation": expl_map.get(q_num, ""), "tag": tag,
            "source": source, "year": year, "lecture": guess_lecture(tag, stem)
        })

with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
    json.dump(questions, f, ensure_ascii=False, indent=2)

print(f"แปลงเสร็จแล้วทั้งหมด {len(questions)} ข้อ! กำลังดาวน์โหลดไฟล์...")
files.download(OUTPUT_PATH)
