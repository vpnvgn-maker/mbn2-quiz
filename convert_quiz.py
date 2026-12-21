import fitz  # PyMuPDF
import json
import re

PDF_PATH = "MDKKU-Quiz-Practice.pdf"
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
    if any(k in s for k in ["heme", "bilirubin", "jaundice", "porphyria", "porphyrin", "ala synthase", "fer
