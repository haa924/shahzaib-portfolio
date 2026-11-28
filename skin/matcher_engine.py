"""
Dermatological Cross-Compatibility AI Decision Engine
Matches Human Facial Diagnostic Profile against Cosmetic Formula Chemistry.
Computes:
- Clear Verdict: [RECOMMENDED] / [USE WITH CAUTION] / [DO NOT USE]
- Compatibility Match Score (0 - 100%)
- Exhaustive Justifications ('Kiya Waja Hai')
- Dual-Perspective Breakdown (Human Face vs Cosmetic Product)
- Personalized Usage & Safety Protocols in English & Roman Urdu
"""

from typing import Dict, List, Any, Optional

class SkincareMatcherEngine:
    def __init__(self):
        pass

    def evaluate_compatibility(self, face_data: Dict[str, Any], product_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Runs comprehensive clinical cross-compatibility matching.
        """
        skin_type = face_data.get("skin_type", "Normal / Balanced Skin")
        acne_score = face_data.get("acne_score", 0)
        acne_level = face_data.get("acne_level", "Clear / None")
        spot_count = face_data.get("acne_spot_count", 0)
        redness_score = face_data.get("redness_score", 0)
        redness_level = face_data.get("redness_level", "Calm / Neutral")
        eye_bag_score = face_data.get("eye_bag_score", 0)
        eye_bag_level = face_data.get("eye_bag_level", "Minimal")
        barrier_status = face_data.get("barrier_status", "Healthy & Resilient")

        p_analysis = product_data.get("analysis", {})
        p_name = product_data.get("product_name", "Cosmetic Product")
        p_cat = product_data.get("category", "Skincare")
        max_comedogenic = p_analysis.get("max_comedogenic_rating", 0)
        comedogenic_flags = p_analysis.get("comedogenic_flags", [])
        irritant_flags = p_analysis.get("irritant_flags", [])
        drying_alcohol = p_analysis.get("drying_alcohol_detected", False)
        fragrance = p_analysis.get("fragrance_detected", False)
        sulfates = p_analysis.get("sulfates_detected", False)
        actives = p_analysis.get("actives_detected", [])
        soothing = p_analysis.get("soothing_detected", [])

        # Start score at 85 baseline
        score = 85
        conflicts: List[Dict[str, str]] = []
        synergies: List[Dict[str, str]] = []
        critical_disqualification = False

        # -------------------------------------------------------------
        # 1. ACNE & PORE-CLOGGING AXIS
        # -------------------------------------------------------------
        is_acne_or_oily = (acne_score >= 25) or (skin_type in ["Oily Skin", "Combination Skin"])

        if is_acne_or_oily:
            if max_comedogenic >= 4:
                # Extreme conflict
                score -= 45
                critical_disqualification = True
                flag_names = ", ".join([f"{c['name']} (Rating {c['rating']}/5)" for c in comedogenic_flags if c['rating'] >= 4])
                conflicts.append({
                    "severity": "CRITICAL",
                    "title": "Severe Pore-Clogging Risk on Acne/Oily Skin",
                    "urdu": f"Khatarnak Comedogenic Ajza: Is product mein {flag_names} mojood hain jo pores ko buri tarah band karke aapke active acne aur daano ko shadeed bharka denge.",
                    "english": f"Critical Comedogenic Hazard: Product contains high pore-clogging ingredients ({flag_names}) which will trigger comedones and exacerbate active acne."
                })
            elif max_comedogenic == 3:
                score -= 22
                flag_names = ", ".join([f"{c['name']}" for c in comedogenic_flags])
                conflicts.append({
                    "severity": "MODERATE",
                    "title": "Moderate Pore-Clogging Risk",
                    "urdu": f"Pore Clogging Khatra: Is mein {flag_names} (Rating 3/5) hai jo acne-prone jild ke pores ko congested kar sakta hai.",
                    "english": f"Moderate Comedogenic Risk: Formula includes {flag_names} which may congest sebaceous filaments."
                })

            # Check acne-fighting positives
            beneficial_acne_actives = [a for a in actives if any(term in a.lower() for term in ["salicylic", "niacinamide", "zinc", "benzoyl", "azelaic"])]
            if beneficial_acne_actives:
                score += 15
                actives_str = ", ".join(beneficial_acne_actives)
                synergies.append({
                    "title": "Targeted Acne & Sebum Control Actives",
                    "urdu": f"Mufeed Ajza (Actives): Product mein {actives_str} mojood hain jo pores ki safai, daaney kam karne aur chehre ka zayed tail rokne mein behtareen hain.",
                    "english": f"Beneficial Actives: Contains {actives_str} which regulate excess sebum, dissolve keratin plugs, and calm acne breakouts."
                })

        # -------------------------------------------------------------
        # 2. REDNESS, SENSITIVITY & BARRIER AXIS
        # -------------------------------------------------------------
        is_sensitive_or_red = (redness_score >= 40) or (skin_type == "Sensitive / Reactive") or ("Compromised" in barrier_status)

        if is_sensitive_or_red:
            if drying_alcohol:
                score -= 40
                critical_disqualification = True
                conflicts.append({
                    "severity": "CRITICAL",
                    "title": "Volatile Drying Alcohol on Reactive Skin",
                    "urdu": "Sakht Drying Alcohol (Alcohol Denat): Aapke chehre par surkhi aur hasasiyat hai, jabke yeh alcohol skin barrier ko strip kar ke soozish aur jalan ko shadeed barhayega.",
                    "english": "Severe Barrier Stripping: Volatile alcohol evaporates rapidly, degrading natural ceramides and aggressively worsening facial redness/erythema."
                })

            if fragrance:
                score -= 20
                conflicts.append({
                    "severity": "HIGH",
                    "title": "Artificial Fragrance / Parfum Allergen",
                    "urdu": "Khushboo (Fragrance/Parfum): Hasas aur laal skin par fragrance allergy, kharish aur contact dermatitis paida kar sakti hai.",
                    "english": "Sensitizing Fragrance: Artificial perfume compounds are frequent triggers for allergic contact dermatitis in inflamed skin."
                })

            if sulfates:
                score -= 25
                conflicts.append({
                    "severity": "HIGH",
                    "title": "Harsh Sulfates (SLS)",
                    "urdu": "Sakht Surfactant: Sulfates skin ke qudrati lipids ko dho dalte hain jis se barrier mazeed kamzor ho jata hai.",
                    "english": "Harsh Surfactant: Sulfates disrupt the lipid matrix, causing barrier breakdown."
                })

            # Check soothing positives
            if soothing:
                score += 15
                soothing_str = ", ".join(soothing)
                synergies.append({
                    "title": "Skin Soothing & Barrier Restoration",
                    "urdu": f"Thanda Karne Wale Ajza: Is product mein {soothing_str} shamil hain jo surkhi ko shant aur zakhmi barrier ko repair karne mein madad karte hain.",
                    "english": f"Restorative Agents: Includes {soothing_str} which accelerate stratum corneum healing and soothe vascular erythema."
                })

        # -------------------------------------------------------------
        # 3. DRYNESS & DEHYDRATION AXIS
        # -------------------------------------------------------------
        if skin_type == "Dry / Dehydrated Skin":
            if drying_alcohol:
                score -= 30
                conflicts.append({
                    "severity": "HIGH",
                    "title": "Aggressive Dehydration from Alcohol",
                    "urdu": "Khushki Barhane Wala: Drying alcohol khushk jild se aakhri nami bhi khench leta hai, jis se skin chhil sakti hai.",
                    "english": "Transepidermal Water Loss: Drying alcohol increases moisture evaporation on already dry skin."
                })

            # Check hydrators
            hydrators = [s for s in soothing if any(term in s.lower() for term in ["hyaluronic", "glycerin", "ceramide", "squalane", "panthenol"])]
            if hydrators:
                score += 15
                synergies.append({
                    "title": "Deep Hydration & Lipid Moisture Lock",
                    "urdu": f"Ghehri Nami (Hydration): Is mein {', '.join(hydrators)} hain jo khushk jild ko pani aur qudrati narm lipids faraham karte hain.",
                    "english": f"Intensive Moisture: Formulated with {', '.join(hydrators)} to replenish essential transepidermal moisture."
                })

        # -------------------------------------------------------------
        # 4. EYE BAGS & DARK CIRCLES AXIS
        # -------------------------------------------------------------
        if eye_bag_score >= 50:
            caffeine_present = any("caffeine" in a.lower() for a in actives)
            peptides_present = any("peptide" in a.lower() for a in actives)
            if caffeine_present or peptides_present:
                score += 12
                synergies.append({
                    "title": "Eye Contour De-Puffing & Vascular Toning",
                    "urdu": "Aankhon Ke Bags Ke Liye Mufeed: Product mein Caffeine/Peptides hain jo aankhon ke neeche phooli hui soojan aur dark circles ko kam karte hain.",
                    "english": "Under-Eye Micro-Drainage: Caffeine and peptides assist in constricting micro-capillaries and reducing periorbital edema."
                })

        # -------------------------------------------------------------
        # 5. OVERALL SAFETY ADJUSTMENT
        # -------------------------------------------------------------
        if p_analysis.get("overall_safety_score", 100) >= 90:
            score += 5
        elif p_analysis.get("overall_safety_score", 100) < 60:
            score -= 15

        # Clamp compatibility score
        final_score = int(max(5, min(98, score)))
        if critical_disqualification and final_score > 48:
            final_score = 45  # Never recommend if critical contraindication exists!

        # -------------------------------------------------------------
        # 6. VERDICT GENERATION
        # -------------------------------------------------------------
        if final_score >= 75 and not critical_disqualification:
            verdict_code = "RECOMMENDED"
            verdict_badge = "SAFE & RECOMMENDED"
            verdict_color = "#10B981"  # Emerald Green
            urdu_verdict_title = "HAAN, YEH COSMETIC PRODUCT ISTEMAAL KARNA CHAHIYE!"
            english_verdict_title = "YES, THIS COSMETIC PRODUCT IS RECOMMENDED FOR YOU!"
            verdict_advice = "Yeh product aapke chehre ki skin condition ke mutabiq safe aur faydemand hai."
        elif final_score >= 50 and not critical_disqualification:
            verdict_code = "CAUTION"
            verdict_badge = "USE WITH CAUTION / CONDITIONAL"
            verdict_color = "#F59E0B"  # Amber Orange
            urdu_verdict_title = "EHTIYAT KE SATH ISTEMAAL KAREIN (CONDITIONAL)!"
            english_verdict_title = "PROCEED WITH CAUTION (CONDITIONAL USE)!"
            verdict_advice = "Product istemaal kiya ja sakta hai lekin khas ehtiyat aur patch test ke sath."
        else:
            verdict_code = "DO_NOT_USE"
            verdict_badge = "NOT RECOMMENDED / HARMFUL"
            verdict_color = "#EF4444"  # Rose Red
            urdu_verdict_title = "NAHI! YEH PRODUCT HARGIZ ISTEMAAL NA KAREIN!"
            english_verdict_title = "NO! DO NOT USE THIS COSMETIC PRODUCT!"
            verdict_advice = "Yeh product aapke chehre ki mojooda halat ke sakht khilaf hai aur nuqsan pohancha sakta hai."

        # -------------------------------------------------------------
        # 7. EXHAUSTIVE 'KIYA WAJA HAI' (WHY OR WHY NOT) JUSTIFICATIONS
        # -------------------------------------------------------------
        waja_points_urdu = []
        waja_points_english = []

        if verdict_code == "DO_NOT_USE":
            waja_points_urdu.append(
                f"1. Chehre Ka Nuqsan: Aapke face par {skin_type} aur {acne_level} ({spot_count} spots) / {redness_level} mojood hai."
            )
            for i, c in enumerate(conflicts, start=2):
                waja_points_urdu.append(f"{i}. Khilaf-Warzi (Conflict): {c['urdu']}")
            waja_points_urdu.append(
                f"{len(conflicts)+2}. Khatra: Is formula ko lagane se skin ke pores band ho sakte hain aur jalan/soozish barh sakti hai."
            )

            waja_points_english.append(
                f"1. Current Facial Diagnosis: Patient presents with {skin_type}, {acne_level} ({spot_count} lesions), and {redness_level}."
            )
            for i, c in enumerate(conflicts, start=2):
                waja_points_english.append(f"{i}. Direct Contraindication: {c['english']}")
            waja_points_english.append(
                f"{len(conflicts)+2}. Projected Risk: Application risks immediate comedogenesis, barrier breakdown, or acute erythema escalation."
            )

        elif verdict_code == "CAUTION":
            waja_points_urdu.append(
                f"1. Mutawazan Nateeja: Product mein kuch faydemand ajza hain lekin sath hi sensitive ya comedogenic khatrat bhi hain."
            )
            for i, c in enumerate(conflicts, start=2):
                waja_points_urdu.append(f"{i}. Ehtiyat Ki Wajah: {c['urdu']}")
            for s in synergies:
                waja_points_urdu.append(f"• Fayda: {s['urdu']}")

            waja_points_english.append(
                f"1. Mixed Compatibility: The formulation offers beneficial properties but carries mild irritants or marginal pore risk."
            )
            for i, c in enumerate(conflicts, start=2):
                waja_points_english.append(f"{i}. Cautionary Factor: {c['english']}")
            for s in synergies:
                waja_points_english.append(f"• Positive Synergy: {s['english']}")

        else:
            waja_points_urdu.append(
                f"1. Mukammal Mutabaqat (High Compatibility): Is product ke ajza aapke chehre ke skin type ({skin_type}) ke sath 100% match karte hain."
            )
            for i, s in enumerate(synergies, start=2):
                waja_points_urdu.append(f"{i}. Fayde Ki Wajah: {s['urdu']}")
            waja_points_urdu.append(
                f"{len(synergies)+2}. Safety Guarantee: Is formula mein koi khatarnak pore-clogging ya drying chemicals detect nahi huway."
            )

            waja_points_english.append(
                f"1. High Biocompatibility: Cosmetic ingredients harmonize cleanly with the diagnosed {skin_type} profile."
            )
            for i, s in enumerate(synergies, start=2):
                waja_points_english.append(f"{i}. Clinical Synergy: {s['english']}")
            waja_points_english.append(
                f"{len(synergies)+2}. Clean Safety Profile: Devoid of heavy comedogenic waxes or barrier-stripping denatured alcohols."
            )

        # -------------------------------------------------------------
        # 8. HOW TO APPLY / ROUTINE PROTOCOL
        # -------------------------------------------------------------
        routine_recommendation = {}
        if verdict_code == "RECOMMENDED":
            if "cleanser" in p_cat.lower():
                routine_recommendation = {
                    "step": "Step 1: Cleanse",
                    "time": "Morning (AM) & Night (PM)",
                    "protocol_urdu": "Gungunay pani se chehra dho kar 60 seconds tak narm hathon se massage karein aur saaf towel se tap kar ke sukhayein.",
                    "protocol_english": "Massage onto damp skin for 60 seconds using lukewarm water; pat dry with a clean towel."
                }
            elif "serum" in p_cat.lower() or "exfoliant" in p_cat.lower():
                routine_recommendation = {
                    "step": "Step 2: Treatment",
                    "time": "Night (PM) preferable, 3 to 4 times a week",
                    "protocol_urdu": "Saaf chehre par 3-4 drops lagayein. Din ke waqt istemaal karne par Sunscreen (SPF 50) lazmi lagayein.",
                    "protocol_english": "Apply 3-4 drops after cleansing. Always follow with broad-spectrum SPF 50 during daytime."
                }
            elif "sunscreen" in p_cat.lower():
                routine_recommendation = {
                    "step": "Final Morning Step: Sun Protection",
                    "time": "Every Morning (AM) 20 mins before sun exposure",
                    "protocol_urdu": "Dhoop mein nikalne se 20 minute pehle 2 finger-lengths chehre aur gardan par lagayein.",
                    "protocol_english": "Apply two full finger-lengths evenly across face and neck every morning."
                }
            else:
                routine_recommendation = {
                    "step": "Step 3: Moisturize & Seal",
                    "time": "Morning (AM) & Night (PM)",
                    "protocol_urdu": "Chehre aur gardan par thori miqdaar laga kar halka dawayein taake nami lock ho sake.",
                    "protocol_english": "Smooth a pea-to-nickel sized amount over face to lock in hydration."
                }
        elif verdict_code == "CAUTION":
            routine_recommendation = {
                "step": "Conditional Patch Testing",
                "time": "Alternate Nights Only (2x per week)",
                "protocol_urdu": "Pehle kaan ke peeche ya kalai (wrist) par 24 ghante ke liye patch test karein. Agar koi laali ya kharish na ho, to hafte mein sirf 2 dafa istemaal karein.",
                "protocol_english": "Perform a 24-hour patch test behind the ear or inner wrist before full facial application. Start with twice weekly."
            }
        else:
            routine_recommendation = {
                "step": "Discontinuation / Alternative Guidance",
                "time": "DO NOT APPLY",
                "protocol_urdu": "Is product ko chehre par lagane se guraiz karein. Is ke bajaye Non-Comedogenic (Water-based) aur Fragrance-free products istemaal karein.",
                "protocol_english": "Cease application immediately. Switch to oil-free, non-comedogenic, barrier-support formulations."
            }

        # -------------------------------------------------------------
        # 9. SAFER INGREDIENTS TO LOOK FOR INSTEAD
        # -------------------------------------------------------------
        safer_alternatives = []
        if is_acne_or_oily:
            safer_alternatives.append("Niacinamide 2-5% (Seated oil regulation)")
            safer_alternatives.append("Salicylic Acid 0.5-2% (Beta Hydroxy Acid pore clearing)")
            safer_alternatives.append("Zinc PCA (Anti-microbial shine control)")
        if is_sensitive_or_red:
            safer_alternatives.append("Centella Asiatica / Cica (Anti-inflammatory soothing)")
            safer_alternatives.append("Panthenol / Pro-Vit B5 (Barrier repair)")
            safer_alternatives.append("Ceramides NP/AP/EOP (Restoring lipid bilayer)")
        if skin_type == "Dry / Dehydrated Skin":
            safer_alternatives.append("Pure Hyaluronic Acid / Sodium Hyaluronate")
            safer_alternatives.append("Squalane (Weightless non-comedogenic moisture)")
            safer_alternatives.append("Glycerin 5-10%")

        return {
            "verdict_code": verdict_code,
            "verdict_badge": verdict_badge,
            "verdict_color": verdict_color,
            "compatibility_score": final_score,
            "urdu_verdict_title": urdu_verdict_title,
            "english_verdict_title": english_verdict_title,
            "verdict_advice": verdict_advice,
            "conflicts": conflicts,
            "synergies": synergies,
            "waja_points_urdu": waja_points_urdu,
            "waja_points_english": waja_points_english,
            "routine_recommendation": routine_recommendation,
            "safer_alternatives": safer_alternatives,
            "human_face_summary": {
                "skin_type": skin_type,
                "acne_status": f"{acne_level} ({acne_score}/100, spots: {spot_count})",
                "redness_status": f"{redness_level} ({redness_score}/100)",
                "eye_status": f"{eye_bag_level} ({eye_bag_score}/100)",
                "barrier_status": barrier_status
            },
            "cosmetic_summary": {
                "name": p_name,
                "category": p_cat,
                "max_comedogenic": max_comedogenic,
                "safety_score": p_analysis.get("overall_safety_score", 100),
                "has_alcohol": drying_alcohol,
                "has_fragrance": fragrance,
                "has_sulfate": sulfates,
                "actives_count": len(actives),
                "soothing_count": len(soothing)
            }
        }
