"""
Cosmetic Ingredients & Dermatology Knowledge Base
Comprehensive scientific ingredient profiles, comedogenic ratings (0-5),
irritancy scores (0-5), skin type compatibility, and Roman Urdu descriptions.
"""

import re
from typing import Dict, List, Any, Optional

# Comprehensive Ingredient Database with INCI mappings, comedogenic ratings, irritancy, and functions
INGREDIENTS_DB: Dict[str, Dict[str, Any]] = {
    # --- ACTIVE EXFOLIANTS & ACNE FIGHTERS ---
    "salicylic acid": {
        "inci": "Salicylic Acid",
        "category": "BHA Exfoliant / Acne Fighter",
        "comedogenic_rating": 0,
        "irritancy_rating": 2,
        "safety_score": 1,  # 1 = safest, 5 = high risk
        "primary_benefits": "Deep pore cleansing, oil reduction, blackhead removal, anti-inflammatory",
        "best_for": ["oily", "acne_prone", "combination"],
        "avoid_for": ["severe_dryness", "compromised_barrier", "extreme_sensitivity"],
        "urdu_desc": "Yeh BHA pores ke andar ja kar tail (sebum) aur dead cells ko saaf karta hai. Pimples aur acne ke liye bohot mufeed hai.",
        "synergies": ["niacinamide", "hyaluronic acid", "zinc pca"],
        "conflicts": ["retinol", "glycolic acid", "ascorbic acid"]
    },
    "benzoyl peroxide": {
        "inci": "Benzoyl Peroxide",
        "category": "Anti-Bacterial / Acne Treatment",
        "comedogenic_rating": 0,
        "irritancy_rating": 3,
        "safety_score": 2,
        "primary_benefits": "Kills acne-causing P. acnes bacteria, dries active pustules",
        "best_for": ["acne_prone", "oily"],
        "avoid_for": ["dry", "sensitive", "compromised_barrier"],
        "urdu_desc": "Yeh pimples paida karne wale bacteria ko khatam karta hai. Lekin skin ko khushk (dry) kar sakta hai.",
        "synergies": ["hyaluronic acid", "ceramides"],
        "conflicts": ["retinoids", "vitamin c", "hydroquinone"]
    },
    "glycolic acid": {
        "inci": "Glycolic Acid",
        "category": "AHA Exfoliant",
        "comedogenic_rating": 0,
        "irritancy_rating": 2,
        "safety_score": 1,
        "primary_benefits": "Surface dead skin removal, brightening, anti-aging, texture smoothing",
        "best_for": ["normal", "dry", "hyperpigmented", "aging"],
        "avoid_for": ["severe_redness_rosacea", "compromised_barrier", "active_severe_acne"],
        "urdu_desc": "Chhoti molecular structure ki wajah se skin ki oopri dead layer utarta hai aur chamak lata hai.",
        "synergies": ["hyaluronic acid", "glycerin"],
        "conflicts": ["salicylic acid", "retinoids", "ascorbic acid"]
    },
    "lactic acid": {
        "inci": "Lactic Acid",
        "category": "Mild AHA / Humectant",
        "comedogenic_rating": 0,
        "irritancy_rating": 1,
        "safety_score": 1,
        "primary_benefits": "Gentle surface exfoliation, natural hydration, mild brightening",
        "best_for": ["dry", "sensitive", "normal", "hyperpigmented"],
        "avoid_for": ["compromised_barrier"],
        "urdu_desc": "Yeh aik narm AHA hai jo skin ko exfoliate karne ke sath sath nami (hydration) bhi bakhshta hai.",
        "synergies": ["hyaluronic acid", "ceramides", "niacinamide"],
        "conflicts": ["strong retinoids"]
    },
    "azelaic acid": {
        "inci": "Azelaic Acid",
        "category": "Anti-Redness / Anti-Bacterial",
        "comedogenic_rating": 0,
        "irritancy_rating": 1,
        "safety_score": 1,
        "primary_benefits": "Reduces rosacea redness, soothes inflammation, fades post-acne dark marks",
        "best_for": ["sensitive", "redness_prone", "acne_prone", "hyperpigmented"],
        "avoid_for": [],
        "urdu_desc": "Chehre ki surkhi (redness/rosacea) aur acne ke nishanat (PIE/PIH) ke liye gold-standard ingredient hai.",
        "synergies": ["niacinamide", "hyaluronic acid", "zinc"],
        "conflicts": []
    },

    # --- RETINOIDS & VITAMINS ---
    "retinol": {
        "inci": "Retinol",
        "category": "Vitamin A / Anti-Aging & Cell Turnover",
        "comedogenic_rating": 0,
        "irritancy_rating": 3,
        "safety_score": 2,
        "primary_benefits": "Boosts collagen, smooths wrinkles, prevents breakouts, speeds cell turnover",
        "best_for": ["aging", "acne_prone", "combination", "hyperpigmented"],
        "avoid_for": ["sensitive", "compromised_barrier", "pregnant_women", "severe_redness_rosacea"],
        "urdu_desc": "Skin cells ki renewal tez karta hai aur wrinkles kam karta hai. Shuru mein skin red aur dry ho sakti hai.",
        "synergies": ["ceramides", "hyaluronic acid", "peptides"],
        "conflicts": ["salicylic acid", "glycolic acid", "benzoyl peroxide", "ascorbic acid"]
    },
    "niacinamide": {
        "inci": "Niacinamide (Vitamin B3)",
        "category": "Multifunctional Vitamin / Barrier Repair",
        "comedogenic_rating": 0,
        "irritancy_rating": 0,
        "safety_score": 1,
        "primary_benefits": "Controls excess oil, minimizes enlarged pores, calms redness, repairs moisture barrier",
        "best_for": ["oily", "acne_prone", "sensitive", "combination", "redness_prone", "normal"],
        "avoid_for": [],
        "urdu_desc": "Har skin type ke liye behtareen hai! Oil control karta hai, barhe pores ko chhota karta hai aur surkhi kam karta hai.",
        "synergies": ["zinc pca", "hyaluronic acid", "salicylic acid", "ceramides"],
        "conflicts": []
    },
    "ascorbic acid": {
        "inci": "Ascorbic Acid (Pure Vitamin C)",
        "category": "Potent Antioxidant / Brightener",
        "comedogenic_rating": 0,
        "irritancy_rating": 2,
        "safety_score": 1,
        "primary_benefits": "Fights free radicals, brightens dull skin, boosts collagen, fades dark spots",
        "best_for": ["normal", "dry", "combination", "hyperpigmented"],
        "avoid_for": ["sensitive", "active_inflamed_acne", "severe_redness_rosacea"],
        "urdu_desc": "Strong antioxidant hai jo dhop ke asraat aur daag dhabbon ko khatam karta hai. Sensitive skin par jalan kar sakta hai.",
        "synergies": ["vitamin e", "ferulic acid", "sunscreen"],
        "conflicts": ["retinol", "benzoyl peroxide", "copper peptides"]
    },
    "sodium ascorbyl phosphate": {
        "inci": "Sodium Ascorbyl Phosphate",
        "category": "Gentle Vitamin C Derivative / Acne Friendly",
        "comedogenic_rating": 0,
        "irritancy_rating": 0,
        "safety_score": 1,
        "primary_benefits": "Gentle brightening, stable antioxidant, helps reduce mild acne lesions",
        "best_for": ["sensitive", "acne_prone", "normal"],
        "avoid_for": [],
        "urdu_desc": "Narm Vitamin C derivative jo acne-prone aur sensitive skin ke liye safe hai.",
        "synergies": ["niacinamide", "hyaluronic acid"],
        "conflicts": []
    },
    "tocopherol": {
        "inci": "Tocopherol (Vitamin E)",
        "category": "Antioxidant / Lipid Replenisher",
        "comedogenic_rating": 2,
        "irritancy_rating": 1,
        "safety_score": 1,
        "primary_benefits": "Moisture lock, skin barrier nourishment, UV damage repair",
        "best_for": ["dry", "normal", "aging"],
        "avoid_for": ["very_oily", "severe_congested_acne"],
        "urdu_desc": "Khushk skin ko ghiza deta hai aur moisture retain karta hai. Bohot oily skin par halka heavy ho sakta hai.",
        "synergies": ["ascorbic acid", "ferulic acid"],
        "conflicts": []
    },

    # --- HYDRATORS & HUMECTANTS ---
    "hyaluronic acid": {
        "inci": "Hyaluronic Acid / Sodium Hyaluronate",
        "category": "Deep Humectant",
        "comedogenic_rating": 0,
        "irritancy_rating": 0,
        "safety_score": 1,
        "primary_benefits": "Pulls 1000x its weight in water, plumps skin, non-comedogenic hydration",
        "best_for": ["dry", "dehydrated", "oily", "acne_prone", "sensitive", "normal"],
        "avoid_for": [],
        "urdu_desc": "Yeh hawa aur skin se paani jazb karke jild ko taaza aur plump banata hai. Pores bilkul band nahi karta.",
        "synergies": ["ceramides", "glycerin", "niacinamide", "squalane"],
        "conflicts": []
    },
    "sodium hyaluronate": {
        "inci": "Sodium Hyaluronate",
        "category": "Deep Humectant",
        "comedogenic_rating": 0,
        "irritancy_rating": 0,
        "safety_score": 1,
        "primary_benefits": "Smaller molecule hyaluronic acid that penetrates deeper epidermis",
        "best_for": ["dry", "dehydrated", "oily", "sensitive", "aging"],
        "avoid_for": [],
        "urdu_desc": "Hyaluronic acid ki choti form jo skin ke andar gehrai tak nami pohanchati hai.",
        "synergies": ["ceramides", "peptides"],
        "conflicts": []
    },
    "glycerin": {
        "inci": "Glycerin",
        "category": "Essential Humectant",
        "comedogenic_rating": 0,
        "irritancy_rating": 0,
        "safety_score": 1,
        "primary_benefits": "Restores barrier lipids, prevents moisture evaporation, softens rough skin",
        "best_for": ["dry", "sensitive", "compromised_barrier", "normal", "oily"],
        "avoid_for": [],
        "urdu_desc": "Skin ka qudrati moisture maintain karta hai aur rough khushk jild ko narm banata hai.",
        "synergies": ["ceramides", "fatty acids"],
        "conflicts": []
    },
    "panthenol": {
        "inci": "Panthenol (Pro-Vitamin B5)",
        "category": "Soothing Humectant / Wound Healing",
        "comedogenic_rating": 0,
        "irritancy_rating": 0,
        "safety_score": 1,
        "primary_benefits": "Rapidly heals irritated skin, reduces redness, seals in hydration",
        "best_for": ["sensitive", "redness_prone", "compromised_barrier", "dry"],
        "avoid_for": [],
        "urdu_desc": "Kharab ya chhile hue barrier ko theek karta hai aur jalan/surkhi ko foran thanda karta hai.",
        "synergies": ["centella asiatica", "ceramides", "allantoin"],
        "conflicts": []
    },

    # --- BARRIER RESTORATION & SOOTHING AGENTS ---
    "ceramides": {
        "inci": "Ceramide NP / AP / EOP",
        "category": "Lipid Barrier Builder",
        "comedogenic_rating": 0,
        "irritancy_rating": 0,
        "safety_score": 1,
        "primary_benefits": "Rebuilds depleted stratum corneum, locks in moisture, blocks environmental irritants",
        "best_for": ["dry", "sensitive", "compromised_barrier", "aging", "acne_prone"],
        "avoid_for": [],
        "urdu_desc": "Skin barrier ki bunyadi eent (brick) hain. Khushki, allergy aur pollution se skin ko mehfooz rakhte hain.",
        "synergies": ["cholesterol", "fatty acids", "hyaluronic acid"],
        "conflicts": []
    },
    "centella asiatica": {
        "inci": "Centella Asiatica Extract (Cica)",
        "category": "Anti-Inflammatory Botanical",
        "comedogenic_rating": 0,
        "irritancy_rating": 0,
        "safety_score": 1,
        "primary_benefits": "Soothes inflamed skin, repairs acne wounds, calms severe redness & rosacea",
        "best_for": ["sensitive", "redness_prone", "acne_prone", "compromised_barrier"],
        "avoid_for": [],
        "urdu_desc": "Cica aik mashhoor jari booti hai jo soozish, laali aur zakhm jaisi acne ko sukoon bakhshti hai.",
        "synergies": ["panthenol", "madecassoside", "niacinamide"],
        "conflicts": []
    },
    "allantoin": {
        "inci": "Allantoin",
        "category": "Skin Protectant / Anti-Irritant",
        "comedogenic_rating": 0,
        "irritancy_rating": 0,
        "safety_score": 1,
        "primary_benefits": "Soothes irritation, promotes tissue regeneration, smooths rough texture",
        "best_for": ["sensitive", "dry", "irritated", "normal"],
        "avoid_for": [],
        "urdu_desc": "Skin ko sukoon pohanchata hai aur jalan ya kharish ko dafa karta hai.",
        "synergies": ["panthenol", "ceramides"],
        "conflicts": []
    },
    "zinc pca": {
        "inci": "Zinc PCA",
        "category": "Sebum Regulator / Anti-Microbial",
        "comedogenic_rating": 0,
        "irritancy_rating": 0,
        "safety_score": 1,
        "primary_benefits": "Normalizes sebum secretion, limits bacterial proliferation, reduces shine",
        "best_for": ["oily", "acne_prone", "combination"],
        "avoid_for": ["extreme_dryness"],
        "urdu_desc": "Chehre ke zayed tail (sebum) ko control karta hai aur acne germs ko rokkta hai.",
        "synergies": ["niacinamide", "salicylic acid"],
        "conflicts": []
    },
    "caffeine": {
        "inci": "Caffeine",
        "category": "Vasoconstrictor / Under-Eye De-puffer",
        "comedogenic_rating": 0,
        "irritancy_rating": 1,
        "safety_score": 1,
        "primary_benefits": "Constricts dilated micro-vessels, drains under-eye fluid bags, brightens shadows",
        "best_for": ["eye_bags", "dark_circles", "puffiness"],
        "avoid_for": [],
        "urdu_desc": "Aankhon ke neeche soojan (puffiness) aur bags ko sukorta hai aur thakan ke asraat mitata hai.",
        "synergies": ["peptides", "hyaluronic acid", "epigallocatechin gallate"],
        "conflicts": []
    },
    "peptides": {
        "inci": "Matrixyl / Copper Peptides / Palmitoyl Tripeptide",
        "category": "Cell Signaling / Firming",
        "comedogenic_rating": 0,
        "irritancy_rating": 0,
        "safety_score": 1,
        "primary_benefits": "Signals skin to produce new collagen and elastin, improves firmness",
        "best_for": ["aging", "fine_lines", "under_eye_hollowness", "dry"],
        "avoid_for": [],
        "urdu_desc": "Skin ke khaliyan ko naya collagen banane ka paigham dete hain jis se skin tight rehti hai.",
        "synergies": ["hyaluronic acid", "ceramides"],
        "conflicts": ["strong direct acids", "pure vitamin c"]
    },

    # --- OILS & EMOLLIENTS (WITH COMEDOGENIC RATINGS) ---
    "squalane": {
        "inci": "Squalane",
        "category": "Lightweight Non-Comedogenic Emollient",
        "comedogenic_rating": 1,
        "irritancy_rating": 0,
        "safety_score": 1,
        "primary_benefits": "Mimics skin's natural sebum, weightless moisture lock, does not clog pores",
        "best_for": ["dry", "combination", "sensitive", "acne_prone", "normal"],
        "avoid_for": [],
        "urdu_desc": "Yeh bohot halka phulka oil hai jo pores ko bilkul jam nahi karta aur foran jazb hota hai.",
        "synergies": ["retinol", "hyaluronic acid"],
        "conflicts": []
    },
    "jojoba oil": {
        "inci": "Simmondsia Chinensis (Jojoba) Seed Oil",
        "category": "Wax Ester / Sebum Balancing",
        "comedogenic_rating": 2,
        "irritancy_rating": 0,
        "safety_score": 1,
        "primary_benefits": "Structurally identical to human sebum, dissolves congestion, balances oil",
        "best_for": ["dry", "combination", "normal"],
        "avoid_for": ["severe_cystic_acne"],
        "urdu_desc": "Insaan ke qudrati sebum jaisa hota hai, skin ko narm aur mutawazan rakhta hai.",
        "synergies": ["vitamin e"],
        "conflicts": []
    },
    "argan oil": {
        "inci": "Argania Spinosa Kernel Oil",
        "category": "Nourishing Plant Oil",
        "comedogenic_rating": 0,
        "irritancy_rating": 0,
        "safety_score": 1,
        "primary_benefits": "Rich in fatty acids and vitamin E, repairs barrier without clogging",
        "best_for": ["dry", "aging", "normal", "sensitive"],
        "avoid_for": ["very_oily"],
        "urdu_desc": "Fatty acids se bharpoor jo khushk aur be-ronaq jild ko chamak aur nami deta hai.",
        "synergies": ["ceramides"],
        "conflicts": []
    },
    "rosehip oil": {
        "inci": "Rosa Canina (Rosehip) Seed Oil",
        "category": "Regenerative Botanical Oil",
        "comedogenic_rating": 1,
        "irritancy_rating": 0,
        "safety_score": 1,
        "primary_benefits": "High in natural trans-retinoic acid, fades dark marks, improves texture",
        "best_for": ["hyperpigmented", "dry", "normal", "aging"],
        "avoid_for": ["active_pustular_acne"],
        "urdu_desc": "Qudrati Vitamin A aur C se bharpoor jo nishanaat aur daagh ko halka karta hai.",
        "synergies": ["vitamin e"],
        "conflicts": []
    },
    "shea butter": {
        "inci": "Butyrospermum Parkii (Shea) Butter",
        "category": "Heavy Occlusive Butter",
        "comedogenic_rating": 2,
        "irritancy_rating": 0,
        "safety_score": 1,
        "primary_benefits": "Intense barrier nourishment for extremely dry, cracked, compromised skin",
        "best_for": ["dry", "extremely_dry", "aging"],
        "avoid_for": ["oily", "acne_prone", "clogged_pores"],
        "urdu_desc": "Yeh gaadha butter khushk jild ke liye zabardast hai, lekin oily ya acne wali skin ke pores band kar sakta hai.",
        "synergies": ["ceramides", "glycerin"],
        "conflicts": []
    },
    "cocoa butter": {
        "inci": "Theobroma Cacao (Cocoa) Seed Butter",
        "category": "High-Comedogenic Occlusive Butter",
        "comedogenic_rating": 4,
        "irritancy_rating": 0,
        "safety_score": 1,
        "primary_benefits": "Heavy protective barrier against moisture loss",
        "best_for": ["very_dry_body_skin"],
        "avoid_for": ["oily", "acne_prone", "combination", "large_pores"],
        "urdu_desc": "Bohot heavy butter hai (Comedogenic 4/5). Acne aur pimples wale chehre par hargiz istemaal na karein!",
        "synergies": [],
        "conflicts": ["acne_prone"]
    },
    "coconut oil": {
        "inci": "Cocos Nucifera (Coconut) Oil",
        "category": "High-Comedogenic Plant Oil",
        "comedogenic_rating": 4,
        "irritancy_rating": 1,
        "safety_score": 1,
        "primary_benefits": "Antibacterial lauric acid, heavy occlusive layer",
        "best_for": ["dry_body_skin", "hair"],
        "avoid_for": ["oily", "acne_prone", "combination", "clogged_pores"],
        "urdu_desc": "⚠️ DANGER FOR ACNE: Coconut oil chehre ke pores ko buri tarah band (clog) kar ke blackheads aur pimples banata hai.",
        "synergies": [],
        "conflicts": ["acne_prone", "oily"]
    },
    "isopropyl myristate": {
        "inci": "Isopropyl Myristate",
        "category": "Synthetic Ester / Texture Enhancer",
        "comedogenic_rating": 5,
        "irritancy_rating": 3,
        "safety_score": 2,
        "primary_benefits": "Improves product absorption, gives silky feel",
        "best_for": ["dry_mature_skin"],
        "avoid_for": ["oily", "acne_prone", "sensitive"],
        "urdu_desc": "⚠️ EXTREME PORE-CLOGGER (Rating 5/5): Isopropyl Myristate acne aur keel mahason ki sab se barhi wajah banta hai.",
        "synergies": [],
        "conflicts": ["acne_prone", "oily"]
    },
    "isopropyl palmitate": {
        "inci": "Isopropyl Palmitate",
        "category": "Synthetic Ester / Emollient",
        "comedogenic_rating": 4,
        "irritancy_rating": 2,
        "safety_score": 2,
        "primary_benefits": "Thickener, smooth spreadability",
        "best_for": ["very_dry_skin"],
        "avoid_for": ["acne_prone", "oily", "combination"],
        "urdu_desc": "Yeh chemical pores ko block karta hai aur acne wale chehre ke liye shadeed nuqsan-deh hai.",
        "synergies": [],
        "conflicts": ["acne_prone"]
    },
    "ethylhexyl palmitate": {
        "inci": "Ethylhexyl Palmitate",
        "category": "Ester / Solvent",
        "comedogenic_rating": 4,
        "irritancy_rating": 1,
        "safety_score": 1,
        "primary_benefits": "Silky texture, silicone substitute",
        "best_for": ["dry_skin"],
        "avoid_for": ["acne_prone", "oily"],
        "urdu_desc": "Skin par soft lagta hai lekin pores ko band karne ki salahiyat bohot zyada rakhta hai.",
        "synergies": [],
        "conflicts": ["acne_prone"]
    },
    "dimethicone": {
        "inci": "Dimethicone",
        "category": "Silicone Protectant / Smoothing",
        "comedogenic_rating": 1,
        "irritancy_rating": 0,
        "safety_score": 1,
        "primary_benefits": "Creates breathable barrier, smooths texture, locks moisture, non-comedogenic",
        "best_for": ["all_skin_types", "dry", "normal", "combination"],
        "avoid_for": [],
        "urdu_desc": "Chehre par makhmali layer banata hai jo nami ko bahir nikalne se rokti hai. Pores ko jam nahi karta.",
        "synergies": ["hyaluronic acid", "glycerin"],
        "conflicts": []
    },
    "petrolatum": {
        "inci": "Petrolatum (Vaseline)",
        "category": "Heavy Occlusive",
        "comedogenic_rating": 0,
        "irritancy_rating": 0,
        "safety_score": 1,
        "primary_benefits": "The single most effective barrier sealant (reduces TEWL by 99%)",
        "best_for": ["severely_dry", "cracked_barrier", "wound_healing"],
        "avoid_for": ["active_pustular_acne", "very_oily"],
        "urdu_desc": "Moisture ko 99% tak lock karta hai. Zakhmi aur sookhi skin ke liye best hai lekin active pimples par trap bana sakta hai.",
        "synergies": ["ceramides"],
        "conflicts": []
    },

    # --- IRRITANTS, HARSH ALCOHOLS & ALLERGENS ---
    "alcohol denat": {
        "inci": "Alcohol Denat / SD Alcohol 40 / Denatured Alcohol",
        "category": "Volatile Drying Alcohol",
        "comedogenic_rating": 0,
        "irritancy_rating": 5,
        "safety_score": 4,
        "primary_benefits": "Quick-drying aesthetic, degreases skin temporarily, improves penetration",
        "best_for": [],
        "avoid_for": ["dry", "sensitive", "redness_prone", "compromised_barrier", "rosacea"],
        "urdu_desc": "⚠️ DRYING ALCOHOL: Yeh skin ka qudrati moisture aur barrier ura deta hai. Redness aur irritation ko shadeed barha deta hai.",
        "synergies": [],
        "conflicts": ["dry", "sensitive", "redness_prone"]
    },
    "isopropyl alcohol": {
        "inci": "Isopropyl Alcohol",
        "category": "Drying Alcohol",
        "comedogenic_rating": 0,
        "irritancy_rating": 5,
        "safety_score": 4,
        "primary_benefits": "Antiseptic, solvent",
        "best_for": [],
        "avoid_for": ["all_facial_skin", "dry", "sensitive"],
        "urdu_desc": "Chehre ki jild ke liye bohot sakht aur khushk karne wala alcohol hai.",
        "synergies": [],
        "conflicts": ["all_facial_skin"]
    },
    "fragrance": {
        "inci": "Fragrance / Parfum",
        "category": "Aromatic Allergen / Sensitizer",
        "comedogenic_rating": 0,
        "irritancy_rating": 4,
        "safety_score": 3,
        "primary_benefits": "Pleasant scent for product marketing",
        "best_for": [],
        "avoid_for": ["sensitive", "redness_prone", "rosacea", "compromised_barrier", "acne_prone"],
        "urdu_desc": "⚠️ KHUSHBOO (PARFUM): Chehre ki khushbu skin allergies, daaney aur surkhi (redness) ki No.1 wajah hoti hai.",
        "synergies": [],
        "conflicts": ["sensitive", "redness_prone"]
    },
    "parfum": {
        "inci": "Parfum",
        "category": "Aromatic Allergen / Sensitizer",
        "comedogenic_rating": 0,
        "irritancy_rating": 4,
        "safety_score": 3,
        "primary_benefits": "Pleasant scent",
        "best_for": [],
        "avoid_for": ["sensitive", "redness_prone"],
        "urdu_desc": "Fragrance ka doosra naam hai. Sensitive skin ke liye khatarnak ho sakta hai.",
        "synergies": [],
        "conflicts": ["sensitive"]
    },
    "essential oils": {
        "inci": "Limonene / Linalool / Citrus Oils / Lavender Oil",
        "category": "Volatile Plant Sensitizer",
        "comedogenic_rating": 1,
        "irritancy_rating": 4,
        "safety_score": 3,
        "primary_benefits": "Natural fragrance, botanical aroma",
        "best_for": [],
        "avoid_for": ["sensitive", "rosacea", "inflamed_skin"],
        "urdu_desc": "Qudrati hone ke bawajood sensitive skin aur laali (redness) par shadeed jalan aur contact dermatitis kar sakte hain.",
        "synergies": [],
        "conflicts": ["sensitive", "redness_prone"]
    },
    "sodium lauryl sulfate": {
        "inci": "Sodium Lauryl Sulfate (SLS)",
        "category": "Harsh Stripping Surfactant",
        "comedogenic_rating": 0,
        "irritancy_rating": 5,
        "safety_score": 3,
        "primary_benefits": "High foaming lather, heavy degreasing",
        "best_for": [],
        "avoid_for": ["dry", "sensitive", "acne_prone", "redness_prone"],
        "urdu_desc": "⚠️ SAKHT SABUN (SLS): Chehre se zaroori lipids cheen leta hai jis se skin khushk ho kar mazeed tail banane lagti hai.",
        "synergies": [],
        "conflicts": ["all_facial_skin"]
    },
    "witch hazel": {
        "inci": "Hamamelis Virginiana (Witch Hazel)",
        "category": "Astringent Tannin",
        "comedogenic_rating": 0,
        "irritancy_rating": 3,
        "safety_score": 2,
        "primary_benefits": "Tightens skin temporarily, decreases pore visibility",
        "best_for": ["oily"],
        "avoid_for": ["dry", "sensitive", "redness_prone"],
        "urdu_desc": "Chehra khenchta hai aur tail kam karta hai lekin sensitive skin ko laal aur khushk kar sakta hai.",
        "synergies": [],
        "conflicts": ["sensitive", "dry"]
    },
    "menthol": {
        "inci": "Menthol / Peppermint",
        "category": "Cooling Irritant",
        "comedogenic_rating": 0,
        "irritancy_rating": 4,
        "safety_score": 3,
        "primary_benefits": "Tingly cooling sensation",
        "best_for": [],
        "avoid_for": ["sensitive", "rosacea", "inflamed_skin"],
        "urdu_desc": "Thandak ka ehsas deta hai lekin skin ke andar soozish aur surkhi bharkata hai.",
        "synergies": [],
        "conflicts": ["sensitive", "redness_prone"]
    },

    # --- SUNSCREENS & SOOTHING MINERALS ---
    "zinc oxide": {
        "inci": "Zinc Oxide",
        "category": "Mineral UV Filter / Anti-Inflammatory",
        "comedogenic_rating": 1,
        "irritancy_rating": 0,
        "safety_score": 1,
        "primary_benefits": "Broad spectrum UVA/UVB physical shield, calms redness, soothes inflammation",
        "best_for": ["sensitive", "redness_prone", "acne_prone", "rosacea", "all"],
        "avoid_for": [],
        "urdu_desc": "Dhop se bachanay wala physical filter jo surkhi ko shant karta hai aur sab se mehfooz sunscreen hai.",
        "synergies": ["titanium dioxide", "niacinamide"],
        "conflicts": []
    },
    "titanium dioxide": {
        "inci": "Titanium Dioxide",
        "category": "Mineral UV Filter",
        "comedogenic_rating": 0,
        "irritancy_rating": 0,
        "safety_score": 1,
        "primary_benefits": "Non-chemical physical UV reflector",
        "best_for": ["sensitive", "all_skin_types"],
        "avoid_for": [],
        "urdu_desc": "Skin ko dhop ki kiranon se bachanay wala safe mineral filter.",
        "synergies": ["zinc oxide"],
        "conflicts": []
    }
}

# Aliases and common search variations
ALIASES_MAP: Dict[str, str] = {
    "bha": "salicylic acid",
    "beta hydroxy acid": "salicylic acid",
    "aha": "glycolic acid",
    "alpha hydroxy acid": "glycolic acid",
    "vit b3": "niacinamide",
    "vitamin b3": "niacinamide",
    "nicotinamide": "niacinamide",
    "vit c": "ascorbic acid",
    "vitamin c": "ascorbic acid",
    "l-ascorbic acid": "ascorbic acid",
    "vit e": "tocopherol",
    "vitamin e": "tocopherol",
    "hyaluronate": "hyaluronic acid",
    "ha": "hyaluronic acid",
    "pro-vitamin b5": "panthenol",
    "provitamin b5": "panthenol",
    "b5": "panthenol",
    "cica": "centella asiatica",
    "madecassoside": "centella asiatica",
    "asiaticoside": "centella asiatica",
    "sls": "sodium lauryl sulfate",
    "alcohol": "alcohol denat",
    "denatured alcohol": "alcohol denat",
    "ethanol": "alcohol denat",
    "rubbing alcohol": "isopropyl alcohol",
    "perfume": "fragrance",
    "parfum": "fragrance",
    "fragrance/parfum": "fragrance",
    "petroleum jelly": "petrolatum",
    "vaseline": "petrolatum",
    "shea": "shea butter",
    "cocoa": "cocoa butter",
    "coconut": "coconut oil",
    "virgin coconut oil": "coconut oil",
    "ceramide 1": "ceramides",
    "ceramide 3": "ceramides",
    "ceramide 6-ii": "ceramides",
    "ceramide np": "ceramides",
    "matrixyl": "peptides",
    "copper peptide": "peptides",
    "palmitoyl pentapeptide": "peptides",
    "zinc": "zinc pca",
    "zinc gluconate": "zinc pca",
}

# Popular real-world product presets for fast 1-click testing
PRODUCT_PRESETS: Dict[str, Dict[str, Any]] = {
    "CeraVe Foaming Facial Cleanser": {
        "brand": "CeraVe",
        "category": "Facial Cleanser",
        "description": "Daily cleanser for normal to oily skin with ceramides, niacinamide & hyaluronic acid.",
        "ingredients": [
            "Water", "Cocamidopropyl Hydroxysultaine", "Glycerin", "Sodium Lauroyl Sarcosinate",
            "Niacinamide", "Ceramides", "Hyaluronic Acid", "Sodium Hyaluronate",
            "Cholesterol", "Phytosphingosine", "Citric Acid"
        ]
    },
    "The Ordinary Niacinamide 10% + Zinc 1%": {
        "brand": "The Ordinary",
        "category": "Treatment Serum",
        "description": "High-strength vitamin and mineral blemish formula for oil control and texture.",
        "ingredients": [
            "Aqua", "Niacinamide", "Zinc PCA", "Dimethyl Isosorbide",
            "Tamarindus Indica Seed Gum", "Phenoxyethanol", "Chlorphenesin"
        ]
    },
    "Paula's Choice 2% BHA Liquid Exfoliant": {
        "brand": "Paula's Choice",
        "category": "Chemical Exfoliant",
        "description": "Cult-favorite Salicylic Acid fluid that unclogs pores and smooths wrinkles.",
        "ingredients": [
            "Water", "Methylpropanediol", "Butylene Glycol", "Salicylic Acid",
            "Polysorbate 20", "Camellia Oleifera (Green Tea) Leaf Extract", "Sodium Hydroxide"
        ]
    },
    "Neutrogena Hydro Boost Water Gel": {
        "brand": "Neutrogena",
        "category": "Lightweight Moisturizer",
        "description": "Oil-free water gel with hyaluronic acid and dimethicone for instant hydration.",
        "ingredients": [
            "Water", "Dimethicone", "Glycerin", "Dimethicone/Vinyl Dimethicone Crosspolymer",
            "Phenoxyethanol", "Sodium Hyaluronate", "Polyacrylamide", "C13-14 Isoparaffin"
        ]
    },
    "Heavy Pore-Clogging Coconut & Shea Night Butter": {
        "brand": "Generic Rich Formula",
        "category": "Ultra-Heavy Night Balm",
        "description": "Thick rich butter containing high-comedogenic oils (High risk for Acne & Oily skin).",
        "ingredients": [
            "Water", "Coconut Oil", "Cocoa Butter", "Isopropyl Myristate",
            "Shea Butter", "Ethylhexyl Palmitate", "Fragrance", "Mineral Oil"
        ]
    },
    "Harsh Alcohol & Fragrance Astringent Toner": {
        "brand": "Classic Vintage Astringent",
        "category": "Drying Toner",
        "description": "High alcohol and fragrance content (Harmful for Sensitive, Redness, & Dry skin).",
        "ingredients": [
            "Water", "Alcohol Denat", "Witch Hazel", "Menthol",
            "Fragrance", "Sodium Lauryl Sulfate", "Blue 1", "Camphor"
        ]
    },
    "The Ordinary Caffeine Solution 5% + EGCG": {
        "brand": "The Ordinary",
        "category": "Eye Contour Serum",
        "description": "Targeted solution to reduce look of eye puffiness, dark circles, and under-eye bags.",
        "ingredients": [
            "Aqua", "Caffeine", "Maltodextrin", "Glycerin", "Hyaluronic Acid",
            "Epigallocatechin Gallatyl Glucoside", "Phenoxyethanol"
        ]
    },
    "La Roche-Posay Anthelios Mineral SPF 50": {
        "brand": "La Roche-Posay",
        "category": "Physical Mineral Sunscreen",
        "description": "Broad-spectrum 100% mineral sunscreen with Zinc Oxide and Titanium Dioxide for sensitive skin.",
        "ingredients": [
            "Water", "Zinc Oxide", "Titanium Dioxide", "Dimethicone",
            "Glycerin", "Silica", "Tocopherol", "Caprylyl Glycol"
        ]
    }
}


def normalize_ingredient_name(raw_name: str) -> str:
    """Cleans and standardizes raw ingredient names."""
    name = raw_name.lower().strip()
    # Strip leading/trailing punctuation, numbering, and bullet points
    name = re.sub(r"^[\d\.\-\*\•\s]+", "", name)
    name = re.sub(r"[\.\:\;\*\)]+$", "", name)
    name = re.sub(r"\(.*?\)", "", name).strip()
    name = re.sub(r"\s+", " ", name)
    return name


def match_ingredient_to_db(ingredient_query: str) -> Optional[str]:
    """Finds matching key in INGREDIENTS_DB via exact, alias, or substring matching."""
    norm = normalize_ingredient_name(ingredient_query)
    if not norm:
        return None

    # 1. Exact match in DB
    if norm in INGREDIENTS_DB:
        return norm

    # 2. Match in Aliases
    if norm in ALIASES_MAP:
        return ALIASES_MAP[norm]

    # 3. Substring check against DB keys
    for key in INGREDIENTS_DB:
        if key in norm or norm in key:
            # Avoid matching too short strings
            if len(key) >= 4 and len(norm) >= 4:
                return key

    # 4. Check against aliases substring
    for alias, canon in ALIASES_MAP.items():
        if alias in norm:
            if len(alias) >= 3:
                return canon

    return None


def parse_ingredients_from_text(text: str) -> List[str]:
    """
    Parses ingredients list from raw OCR string or user paste.
    Splits by commas, semicolons, bullets, and newlines.
    """
    if not text:
        return []

    # Check if there is an "Ingredients:" prefix and strip preamble
    match = re.search(r"(?:ingredients|composition|contains|formula)\s*[:\-]\s*(.*)", text, re.IGNORECASE | re.DOTALL)
    if match:
        text = match.group(1)

    # Split by standard delimiters
    raw_tokens = re.split(r"[,;\n\•\*\|\/]+", text)
    cleaned_list = []
    seen = set()

    for tok in raw_tokens:
        tok_clean = tok.strip()
        # Filter out numbers, percentages alone, very short strings
        if len(tok_clean) < 2 or re.match(r"^[\d\.\%\s]+$", tok_clean):
            continue
        norm_key = tok_clean.lower()
        if norm_key not in seen:
            seen.add(norm_key)
            cleaned_list.append(tok_clean)

    return cleaned_list


def analyze_cosmetic_formula(raw_ingredients: List[str]) -> Dict[str, Any]:
    """
    Comprehensive chemical and dermatological evaluation of a cosmetic product formula.
    Returns comedogenic risk, irritant score, identified actives, warnings, and suitability profile.
    """
    matched_ingredients = []
    unknown_ingredients = []

    comedogenic_scores = []
    comedogenic_flags = []
    irritant_flags = []
    drying_alcohol_detected = False
    fragrance_detected = False
    sulfates_detected = False
    actives_detected = []
    soothing_detected = []

    for raw_item in raw_ingredients:
        matched_key = match_ingredient_to_db(raw_item)
        if matched_key:
            data = INGREDIENTS_DB[matched_key]
            entry = {
                "raw_name": raw_item,
                "db_key": matched_key,
                "inci": data["inci"],
                "category": data["category"],
                "comedogenic_rating": data["comedogenic_rating"],
                "irritancy_rating": data["irritancy_rating"],
                "safety_score": data["safety_score"],
                "benefits": data["primary_benefits"],
                "urdu_desc": data["urdu_desc"],
                "best_for": data["best_for"],
                "avoid_for": data["avoid_for"]
            }
            matched_ingredients.append(entry)
            comedogenic_scores.append(data["comedogenic_rating"])

            # Check pore-clogging potential
            if data["comedogenic_rating"] >= 3:
                comedogenic_flags.append({
                    "name": data["inci"],
                    "rating": data["comedogenic_rating"],
                    "risk": "High Pore-Clogging (Severe Acne Trigger)" if data["comedogenic_rating"] >= 4 else "Moderate Pore-Clogging"
                })

            # Check irritants
            if data["irritancy_rating"] >= 3:
                irritant_flags.append({
                    "name": data["inci"],
                    "rating": data["irritancy_rating"],
                    "category": data["category"]
                })

            # Flag specific critical irritants
            if "alcohol" in matched_key:
                drying_alcohol_detected = True
            if matched_key in ["fragrance", "parfum", "essential oils"]:
                fragrance_detected = True
            if "sulfate" in matched_key:
                sulfates_detected = True

            # Track beneficial actives
            if any(term in data["category"].lower() for term in ["exfoliant", "vitamin", "retinoid", "antioxidant", "anti-bacterial", "firming"]):
                actives_detected.append(data["inci"])
            if any(term in data["category"].lower() for term in ["soothing", "barrier", "humectant", "anti-redness"]):
                soothing_detected.append(data["inci"])

        else:
            unknown_ingredients.append(raw_item)

    # Compute aggregate indices
    max_comedogenic = max(comedogenic_scores) if comedogenic_scores else 0
    avg_comedogenic = (sum(comedogenic_scores) / len(comedogenic_scores)) if comedogenic_scores else 0
    overall_safety_score = 100 - (len(comedogenic_flags) * 15 + len(irritant_flags) * 20 + (15 if fragrance_detected else 0))
    overall_safety_score = max(10, min(100, overall_safety_score))

    # Determine Product Classification
    if drying_alcohol_detected and max_comedogenic <= 1:
        product_vibe = "Drying / Astringent Formula"
    elif max_comedogenic >= 4:
        product_vibe = "Heavy Occlusive / High Comedogenic Formula"
    elif len(soothing_detected) >= 2 and max_comedogenic <= 1 and not irritant_flags:
        product_vibe = "Gentle Barrier-Repair / Hydrating Formula"
    elif len(actives_detected) >= 1 and max_comedogenic <= 2:
        product_vibe = "Targeted Active Treatment Formula"
    else:
        product_vibe = "Balanced Standard Cosmetic Formula"

    return {
        "total_ingredients_scanned": len(raw_ingredients),
        "matched_count": len(matched_ingredients),
        "unknown_count": len(unknown_ingredients),
        "product_vibe": product_vibe,
        "max_comedogenic_rating": max_comedogenic,
        "average_comedogenic_rating": round(avg_comedogenic, 2),
        "overall_safety_score": overall_safety_score,
        "has_high_comedogenic": max_comedogenic >= 3,
        "comedogenic_flags": comedogenic_flags,
        "irritant_flags": irritant_flags,
        "drying_alcohol_detected": drying_alcohol_detected,
        "fragrance_detected": fragrance_detected,
        "sulfates_detected": sulfates_detected,
        "actives_detected": list(set(actives_detected)),
        "soothing_detected": list(set(soothing_detected)),
        "matched_details": matched_ingredients,
        "raw_unknown": unknown_ingredients
    }
