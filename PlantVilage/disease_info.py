"""
Plant Disease Knowledge Base
Detailed symptoms, causes, prevention, and treatment recommendations
for crops and diseases in the PlantVillage dataset.
"""

DISEASE_DATA = {
    # Bell Pepper
    "Bell Pepper with Bacterial Spot": {
        "crop": "Bell Pepper (Capsicum annuum)",
        "status": "Diseased",
        "severity": "High",
        "pathogen": "Xanthomonas campestris pv. vesicatoria (Bacterium)",
        "symptoms": [
            "Small, yellow-green spots on leaves that turn brown or water-soaked with dark borders.",
            "Leaves turn chlorotic (yellow) and drop prematurely, leading to sunscald on fruits.",
            "Rough, raised brown warts or scabs on pepper fruits."
        ],
        "causes": [
            "Warm, humid, and rainy weather (temperatures 24°C - 30°C).",
            "Water splashing from overhead irrigation or rain.",
            "Infected seeds or crop debris from previous seasons."
        ],
        "organic_prevention": [
            "Use certified disease-free seeds and resistant pepper varieties.",
            "Practice at least a 2-year crop rotation with non-solanaceous crops.",
            "Water at the base of the plant using drip irrigation; avoid wetting foliage.",
            "Apply copper-based organic sprays or Bacillus subtilis early in the season."
        ],
        "chemical_treatment": [
            "Copper hydroxide or copper oxychloride combined with Mancozeb spray.",
            "Streptomycin sulfate or oxytetracycline sprays where legally permitted.",
            "Spray at 7-10 day intervals during wet periods."
        ]
    },
    "Healthy Bell Pepper Plant": {
        "crop": "Bell Pepper (Capsicum annuum)",
        "status": "Healthy",
        "severity": "None",
        "pathogen": "None (Plant is healthy)",
        "symptoms": [
            "Vibrant green leaves with uniform coloration.",
            "Sturdy stems, no lesions, necrosis, or defoliation.",
            "Healthy flowering and normal fruit set."
        ],
        "causes": ["Optimal soil nutrients, balanced watering, and good sunlight."],
        "organic_prevention": [
            "Continue regular watering schedule (keep soil moist but well-drained).",
            "Apply balanced organic compost or mulch to suppress weeds.",
            "Inspect weekly for aphids or early fungal signs."
        ],
        "chemical_treatment": ["No treatment required. Maintain standard preventive care."]
    },

    # Potato
    "Potato with Early Blight": {
        "crop": "Potato (Solanum tuberosum)",
        "status": "Diseased",
        "severity": "Moderate to High",
        "pathogen": "Alternaria solani (Fungus)",
        "symptoms": [
            "Dark brown to black lesions showing concentric rings ('target-board' or 'bullseye' appearance).",
            "Yellow halo often surrounding older lesions on lower foliage.",
            "Leaves turn dry, papery, and drop from bottom upward."
        ],
        "causes": [
            "Alternating periods of heavy dew, warm sunny days, and high humidity.",
            "Stressed plants due to nutrient deficiency (especially nitrogen) or drought."
        ],
        "organic_prevention": [
            "Ensure proper plant spacing for maximum air circulation.",
            "Apply thick organic straw mulch to prevent soil spores from splashing onto lower leaves.",
            "Prune infected bottom leaves and dispose of them away from the field.",
            "Apply bio-fungicides like Trichoderma or neem oil extract."
        ],
        "chemical_treatment": [
            "Chlorothalonil (Bravo) or Mancozeb applied preventatively.",
            "Azoxystrobin or Pyraclostrobin alternating with Difenoconazole to prevent resistance.",
            "Apply every 7-14 days depending on disease pressure."
        ]
    },
    "Potato with Late Blight": {
        "crop": "Potato (Solanum tuberosum)",
        "status": "Diseased",
        "severity": "Critical / Severe",
        "pathogen": "Phytophthora infestans (Oomycete)",
        "symptoms": [
            "Large, irregular water-soaked pale-to-dark green lesions that rapidly turn purplish-brown/black.",
            "White, velvety fungal-like downy growth on the underside of leaves during wet/humid mornings.",
            "Rapid stem browning and entire plant collapse within days if untreated.",
            "Rotting tubers with brown granular dry rot beneath the skin."
        ],
        "causes": [
            "Cool, wet, cloudy weather (temperatures 10°C - 20°C and relative humidity >90%).",
            "Windborne sporangia travelling miles from infected fields or cull piles."
        ],
        "organic_prevention": [
            "Plant certified disease-free seed tubers.",
            "Destroy all volunteer potato plants and cull piles in early spring.",
            "Copper octanoate (copper soap) sprays applied before blight arrives.",
            "Hill up soil well over developing tubers to prevent spores washing down."
        ],
        "chemical_treatment": [
            "Metalaxyl / Mefenoxam (Ridomil Gold) combined with Mancozeb.",
            "Mandipropamid (Revus), Cymoxanil (Curzate), or Fluopicolide.",
            "Immediate preventative spraying schedule is vital once blight alerts are active."
        ]
    },
    "Healthy Potato Plant": {
        "crop": "Potato (Solanum tuberosum)",
        "status": "Healthy",
        "severity": "None",
        "pathogen": "None (Plant is healthy)",
        "symptoms": [
            "Lush green foliage with smooth, well-formed leaf margins.",
            "Vigorous stem growth without wilting or spotting.",
            "Uniform canopy development."
        ],
        "causes": ["Good soil fertility, optimal moisture, and adequate sunlight."],
        "organic_prevention": [
            "Maintain consistent soil hilling around potato bases.",
            "Monitor soil moisture to prevent waterlogging or drought stress.",
            "Check regularly for Colorado potato beetles and blight signs."
        ],
        "chemical_treatment": ["No chemical treatment needed."]
    },

    # Tomato
    "Tomato with Bacterial Spot": {
        "crop": "Tomato (Solanum lycopersicum)",
        "status": "Diseased",
        "severity": "High",
        "pathogen": "Xanthomonas spp. (Bacterium)",
        "symptoms": [
            "Small (less than 3mm), dark brown to black water-soaked spots on leaves.",
            "Spots may coalesce into large dead patches causing leaves to curl and drop.",
            "Fruits develop small, raised, black blister-like spots with a rough surface."
        ],
        "causes": [
            "Warm temperatures (24°C - 30°C) with persistent high humidity or rain.",
            "Contaminated seed stock, tools, or overhead sprinkling."
        ],
        "organic_prevention": [
            "Hot water treatment of seeds (50°C for 25 minutes) before planting.",
            "Avoid working in the garden when tomato plants are wet.",
            "Apply copper sulfate or fixed copper bactericides combined with bio-fungicides."
        ],
        "chemical_treatment": [
            "Fixed copper sprays tank-mixed with Mancozeb for synergistic bacterial knockdown.",
            "Acibenzolar-S-methyl (Actigard) plant defense activator."
        ]
    },
    "Tomato with Early Blight": {
        "crop": "Tomato (Solanum lycopersicum)",
        "status": "Diseased",
        "severity": "Moderate to High",
        "pathogen": "Alternaria solani (Fungus)",
        "symptoms": [
            "Dark brown concentric rings forming a bullseye pattern on older lower leaves.",
            "Yellowing tissue surrounding lesions, progressing upwards.",
            "Stem collar rot and sunken dark leathery lesions at the stem end of fruits."
        ],
        "causes": [
            "Warm temperatures (24°C - 29°C) with frequent rainfall or heavy dew.",
            "Overwintered fungal spores in tomato residue and solanaceous weeds."
        ],
        "organic_prevention": [
            "Prune the lowest 30cm of leaves from mature tomato plants to prevent soil contact.",
            "Mulch heavily beneath plants.",
            "Rotate crops with beans, corn, or brassicas.",
            "Apply bio-fungicides (Bacillus amyloliquefaciens, Serenade)."
        ],
        "chemical_treatment": [
            "Chlorothalonil, Mancozeb, or Copper formulations as protective sprays.",
            "Difenoconazole, Azoxystrobin, or Boscalid for active infection management."
        ]
    },
    "Tomato with Late Blight": {
        "crop": "Tomato (Solanum lycopersicum)",
        "status": "Diseased",
        "severity": "Critical / Severe",
        "pathogen": "Phytophthora infestans (Oomycete)",
        "symptoms": [
            "Large, irregularly shaped greasy dark-green to brown water-soaked blotches.",
            "Cottony white fuzzy sporulation on leaf undersides in high moisture conditions.",
            "Stems develop dark brown greasy lesions, causing whole branches to wilt.",
            "Green and ripe tomatoes develop firm, bumpy, brown rot."
        ],
        "causes": [
            "Cool, damp, fog/dew conditions (15°C - 22°C with high relative humidity).",
            "Airborne spores spreading rapidly across neighborhoods."
        ],
        "organic_prevention": [
            "Plant late blight-resistant varieties (e.g., Defiant, Mountain Merit, Legend).",
            "Grow in greenhouses or high tunnels to keep foliage completely dry.",
            "Remove and incinerate or bag infected plants immediately; do not compost."
        ],
        "chemical_treatment": [
            "Mefenoxam + Chlorothalonil or Mancozeb.",
            "Fluopicolide (Presidio), Cymoxanil (Curzate), or Propamocarb."
        ]
    },
    "Tomato with Leaf Mold": {
        "crop": "Tomato (Solanum lycopersicum)",
        "status": "Diseased",
        "severity": "Moderate",
        "pathogen": "Passalora fulva / Fulvia fulva (Fungus)",
        "symptoms": [
            "Pale yellow chlorotic spots with indefinite margins on upper leaf surfaces.",
            "Dense olive-green to brownish velvety mold growth directly underneath the spots.",
            "Leaves turn completely yellow, wither, and drop prematurely."
        ],
        "causes": [
            "High relative humidity (>85%) and moderate temperatures (20°C - 25°C).",
            "Very common in enclosed greenhouses or poorly ventilated hoop houses."
        ],
        "organic_prevention": [
            "Significantly increase greenhouse ventilation and airflow using circulating fans.",
            "Space plants generously and avoid excess humidity.",
            "Spray copper-based organic formulations or potassium bicarbonate."
        ],
        "chemical_treatment": [
            "Chlorothalonil, Mancozeb, or copper hydroxide.",
            "Thiophanate-methyl, Boscalid, or Cyazofamid if severe."
        ]
    },
    "Tomato with Septoria Leaf Spot": {
        "crop": "Tomato (Solanum lycopersicum)",
        "status": "Diseased",
        "severity": "Moderate to High",
        "pathogen": "Septoria lycopersici (Fungus)",
        "symptoms": [
            "Numerous tiny circular spots (1.5 - 3 mm) with dark brown margins and gray or tan centers.",
            "Tiny black specks (pycnidia fruiting bodies) visible in the center of spots with a magnifying glass.",
            "Leaves turn yellow, dry up, and fall off from ground level upward."
        ],
        "causes": [
            "Warm, wet weather (20°C - 27°C) with prolonged leaf wetness.",
            "Splashing water from contaminated soil."
        ],
        "organic_prevention": [
            "Bottom-pruning and staking tomatoes upright.",
            "Mulching soil with clean straw or plastic barrier.",
            "Avoid sprinkler irrigation; use soaker hoses or drip lines."
        ],
        "chemical_treatment": [
            "Chlorothalonil, Mancozeb, or Copper sulfate at 7-10 day intervals.",
            "Azoxystrobin or Pyraclostrobin rotated with protectants."
        ]
    },
    "Tomato with Spider Mites or Two-spotted Spider Mite": {
        "crop": "Tomato (Solanum lycopersicum)",
        "status": "Diseased (Pest Infestation)",
        "severity": "Moderate to High",
        "pathogen": "Tetranychus urticae (Two-Spotted Spider Mite)",
        "symptoms": [
            "Fine pale yellow stippling (tiny speckled dots) across the top leaf surface.",
            "Leaves appear bronzed, dirty, dry, and papery.",
            "Delicate silken webbing visible on leaf undersides and branch forks.",
            "Severe infestation causes complete leaf defoliation and plant decline."
        ],
        "causes": [
            "Hot, dry, dusty weather conditions.",
            "Overuse of broad-spectrum insecticides that kill natural predatory mites."
        ],
        "organic_prevention": [
            "Spray plant undersides with strong jets of water to dislodge mites and webs.",
            "Release biological predators such as Phytoseiulus persimilis or lacewings.",
            "Apply insecticidal soap or neem oil spray thoroughly on foliage undersides."
        ],
        "chemical_treatment": [
            "Specific miticides/acaricides: Abamectin, Bifenazate (Floramite), or Spiromesifen.",
            "Rotate active ingredients to prevent rapid miticide resistance."
        ]
    },
    "Tomato with Target Spot": {
        "crop": "Tomato (Solanum lycopersicum)",
        "status": "Diseased",
        "severity": "Moderate to High",
        "pathogen": "Corynespora cassiicola (Fungus)",
        "symptoms": [
            "Small pinpoint water-soaked spots that expand into brown lesions with concentric rings.",
            "Lesions have distinct dark margins and often cause extensive foliar blight.",
            "Circular, sunken brown lesions on green and ripening tomato fruits."
        ],
        "causes": [
            "High humidity and warm temperatures (20°C - 32°C).",
            "Dense canopy with poor air penetration."
        ],
        "organic_prevention": [
            "Ensure wide spacing and frequent pruning of suckers for airflow.",
            "Sanitize garden stakes and cages with bleach solution between seasons.",
            "Apply bio-fungicides early before spots spread."
        ],
        "chemical_treatment": [
            "Chlorothalonil, Mancozeb, or Famoxadone + Cymoxanil.",
            "Pyraclostrobin + Boscalid or Fluopyram."
        ]
    },
    "Tomato Yellow Leaf Curl Virus": {
        "crop": "Tomato (Solanum lycopersicum)",
        "status": "Diseased (Viral)",
        "severity": "Critical",
        "pathogen": "Tomato Yellow Leaf Curl Virus (TYLCV - Begomovirus)",
        "symptoms": [
            "Pronounced upward curling and cupping of leaflets.",
            "Leaves become distinctly yellow (chlorotic), especially along margins.",
            "Severe plant stunting, erect/bushy appearance with shortened internodes.",
            "Flower drop; drastically reduced fruit production and yield."
        ],
        "causes": [
            "Transmitted exclusively by the Sweetpotato Whitefly (Bemisia tabaci).",
            "Not seedborne; requires whitefly vector feeding."
        ],
        "organic_prevention": [
            "Control whiteflies using yellow sticky traps placed above the canopy.",
            "Use fine mesh insect screening (50-mesh) in nurseries and greenhouses.",
            "Plant TYLCV-resistant or tolerant cultivars (e.g., Tycoon, Dixie Red, Chef's Choice).",
            "Promptly eradicate virus-infected plants to prevent whiteflies spreading it."
        ],
        "chemical_treatment": [
            "No chemical cure exists for viral diseases once the plant is infected.",
            "Focus chemical control on the whitefly vector: Acetamiprid, Imidacloprid, or Spirotetramat."
        ]
    },
    "Tomato Mosaic Virus": {
        "crop": "Tomato (Solanum lycopersicum)",
        "status": "Diseased (Viral)",
        "severity": "High",
        "pathogen": "Tomato Mosaic Tobamovirus (ToMV)",
        "symptoms": [
            "Mottling with alternating light green and dark green patches on foliage ('mosaic' pattern).",
            "Distortion, blistering, and 'fern-like' or 'shoestring' leaf malformation.",
            "Internal browning of fruit walls and uneven ripening."
        ],
        "causes": [
            "Extremely stable virus easily transmitted mechanically via hands, tools, grafting, or smoker hands.",
            "Can survive for years in dry plant debris and soil."
        ],
        "organic_prevention": [
            "Wash hands with milk or trisodium phosphate (TSP) after handling tobacco or suspect plants.",
            "Disinfect pruning shears between plants with 10% bleach solution.",
            "Plant resistant tomato varieties labeled with 'T' or 'ToMV'.",
            "Remove and burn infected plants immediately."
        ],
        "chemical_treatment": [
            "No chemical viricides available. Prevention and vector/sanitation control is mandatory."
        ]
    },
    "Healthy Tomato Plant": {
        "crop": "Tomato (Solanum lycopersicum)",
        "status": "Healthy",
        "severity": "None",
        "pathogen": "None (Plant is healthy)",
        "symptoms": [
            "Deep green, well-expanded leaves without spots, curling, or yellow halos.",
            "Strong, thick main stems with healthy hairs (trichomes).",
            "Abundant blossom clusters and clean fruit development."
        ],
        "causes": ["Balanced N-P-K fertilization, regular watering, and good sunlight."],
        "organic_prevention": [
            "Continue deep, infrequent watering at soil level.",
            "Prune lower foliage and suckers to encourage fruit ripening and airflow.",
            "Apply calcium or gypsum to prevent Blossom End Rot."
        ],
        "chemical_treatment": ["No chemical treatment needed."]
    }
}

# Generic fallback for unlisted classes
DEFAULT_INFO = {
    "crop": "Agricultural Crop",
    "status": "Diagnosed Leaf",
    "severity": "Normal",
    "pathogen": "Identified by PlantVillage deep learning classifier",
    "symptoms": ["Visible spotting, discoloration, or pattern variation on leaf surface."],
    "causes": ["Environmental stress, fungal, bacterial, or viral agents."],
    "organic_prevention": [
        "Maintain proper plant hygiene and crop rotation.",
        "Ensure good airflow and avoid wetting leaves when watering.",
        "Apply organic bio-fungicides or neem extracts preventatively."
    ],
    "chemical_treatment": [
        "Consult local agricultural extension service for recommended local treatments."
    ]
}

def get_disease_info(prediction_name: str) -> dict:
    """Returns disease details and recommendations for a given prediction."""
    for key, val in DISEASE_DATA.items():
        if key.lower() == prediction_name.lower():
            return val
        # Check partial match
        if key.lower() in prediction_name.lower() or prediction_name.lower() in key.lower():
            return val
    return DEFAULT_INFO
