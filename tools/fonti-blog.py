#!/usr/bin/env python3
"""Aggiunge (o sostituisce) la sezione «Fonti» in fondo agli articoli in tools/blog-revisione/<slug>.txt.

Le fonti sono quelle del documento «Fonti scientifiche per gli articoli del blog» (dicembre 2026).
Formato di ogni voce: Autori. Titolo. *Rivista*, anno. [Link](url)

Uso: python3 tools/fonti-blog.py   poi: python3 tools/applica-blog.py   (che rigenera anche le sitemap)
"""
import pathlib, re

REV = pathlib.Path(__file__).resolve().parent / "blog-revisione"
INTRO = "Per approfondire, alcune pubblicazioni scientifiche e linee guida sull’argomento:"

def pm(n): return f"[PubMed](https://pubmed.ncbi.nlm.nih.gov/{n}/)"
def pmc(n): return f"[PubMed Central](https://pmc.ncbi.nlm.nih.gov/articles/PMC{n}/)"
def doi(d): return f"[DOI {d}](https://doi.org/{d})"

ROSCO = f"Schaller M, et al. Recommendations for rosacea diagnosis, classification and management: update from the global ROSacea COnsensus 2019 panel. *British Journal of Dermatology*, 2020. {pmc(7317217)}"
EADO1 = f"Garbe C, et al. European consensus-based interdisciplinary guideline for melanoma. Part 1: Diagnostics – Update 2024. *European Journal of Cancer*, 2025. {doi('10.1016/j.ejca.2024.115152')}"
EADO2 = f"Garbe C, et al. European consensus-based interdisciplinary guideline for melanoma. Part 2: Treatment – Update 2024. *European Journal of Cancer*, 2025. {doi('10.1016/j.ejca.2024.115153')}"

FONTI = {
"brachioplastica-rimodellare-braccia-dopo-dimagrimento": [
    f"Complications associated with brachioplasty: a literature review. *Acta Biomedica*, 2017. {pmc(6166161)}",
    f"Knoetgen J, Moran SL. Long-term outcomes and complications associated with brachioplasty. *Plastic and Reconstructive Surgery*, 2006. {pm(16772920)}",
    "Brachioplasty. *StatPearls*, NCBI Bookshelf. [NCBI Bookshelf](https://www.ncbi.nlm.nih.gov/books/NBK585115/)",
],
"come-prendersi-cura-del-seno-dopo-mastoplastica-additiva": [
    "U.S. Food and Drug Administration. Risks and Complications of Breast Implants, 2023. [fda.gov](https://www.fda.gov/medical-devices/breast-implants/risks-and-complications-breast-implants)",
    f"Wound drainage after plastic and reconstructive surgery of the breast. *Cochrane Database of Systematic Reviews*, 2013. {pm(23543550)}",
    f"Breast massage, implant displacement, and prevention of capsular contracture after breast augmentation: a review of the literature. *Eplasty*, 2017. {pmc(5749369)}",
],
"come-proteggere-seno-dalle-protesi-bia-alcl": [
    "U.S. Food and Drug Administration. Questions and Answers about Breast Implant-Associated Anaplastic Large Cell Lymphoma (BIA-ALCL). [fda.gov](https://www.fda.gov/medical-devices/breast-implants/breast-implant-associated-anaplastic-large-cell-lymphoma-bia-alcl)",
    f"Clemens MW, Horwitz SM. NCCN Consensus Guidelines for the Diagnosis and Management of BIA-ALCL. *Aesthetic Surgery Journal*, 2017. {pm(28184418)}",
    f"2019 NCCN Consensus Guidelines on the Diagnosis and Treatment of BIA-ALCL. *Aesthetic Surgery Journal*, 2019. {pm(30715173)}",
    f"Jaffe ES, et al. Best practices guideline for the pathologic diagnosis of BIA-ALCL. *American Journal of Surgical Pathology*, 2020. {pmc(7106983)}",
],
"prevenire-curare-contrattura-capsulare-dopo-mastoplastica-additiva": [
    f"Capsular Contracture After Breast Augmentation: A Systematic Review and Meta-Analysis. *Aesthetic Surgery Journal Open Forum*, 2025. {pmc(11842228)}",
    f"Headon H, Kasem A, Mokbel K. Capsular Contracture after Breast Augmentation: An Update for Clinical Practice. *Archives of Plastic Surgery*, 2015. {pmc(4579163)}",
    f"Overview of Risk Factors and Prevention of Capsular Contracture Following Implant-Based Breast Reconstruction and Cosmetic Surgery: A Systematic Review. 2020. {pmc(7549852)}",
],
"chirurgia-mohs-soluzione-tumori-cutanei-roma": [
    f"Connolly SM, et al. AAD/ACMS/ASDSA/ASMS 2012 Appropriate Use Criteria for Mohs Micrographic Surgery. *Journal of the American Academy of Dermatology*, 2012. {pm(22959232)}",
    f"Mosterd K, et al. Surgical excision versus Mohs’ micrographic surgery for primary and recurrent basal-cell carcinoma of the face: a prospective randomised controlled trial with 5-years’ follow-up. *Lancet Oncology*, 2008. {pm(19010733)}",
    f"van Loo E, et al. Surgical excision versus Mohs’ micrographic surgery for basal cell carcinoma of the face: a randomised clinical trial with 10 year follow-up. *European Journal of Cancer*, 2014. {pm(25262378)}",
],
"come-eliminare-imperfezioni-pelle-laser-chirurgici": [
    f"The Role of the CO2 Laser and Fractional CO2 Laser in Dermatology. *Laser Therapy*, 2014. {pm(24771971)}",
    "Laser thermal therapy of benign skin tumours: review and update. *International Journal of Hyperthermia*, 2011. [Taylor & Francis](https://informahealthcare.com/doi/full/10.3109/02656736.2011.599049)",
    EADO1,
],
"melanoma-come-prevenirlo-e-curarlo": [
    EADO1, EADO2,
    f"Green AC, Williams GM, Logan V, Strutton GM. Reduced melanoma after regular sunscreen use: randomized trial follow-up. *Journal of Clinical Oncology*, 2011. {pm(21135266)}",
],
"melanoma-riconoscerlo-curarlo-in-tempo": [
    f"Abbasi NR, et al. Early diagnosis of cutaneous melanoma: revisiting the ABCD criteria. *JAMA*, 2004. {pm(15585738)}",
    f"Early detection of melanoma: reviewing the ABCDEs. *Journal of the American Academy of Dermatology*, 2015. {pm(25698455)}",
    EADO2,
],
"come-avere-pelle-perfetta-laser-erbium-ablativo": [
    "Laser Erbium-YAG Resurfacing. *StatPearls*, NCBI Bookshelf. [NCBI Bookshelf](https://www.ncbi.nlm.nih.gov/books/NBK560931/)",
    f"Efficacy, safety, and guidelines of application of the fractional ablative laser erbium YAG 2940 nm and non-ablative laser erbium glass in rejuvenation, skin spots, and acne in different skin phototypes: a systematic review. *Lasers in Medical Science*, 2020. {pm(32472427)}",
    "Ablative Laser Resurfacing. *StatPearls*, NCBI Bookshelf. [NCBI Bookshelf](https://www.ncbi.nlm.nih.gov/books/NBK557474/)",
],
"come-curare-cicatrici-patologiche": [
    "Gold MH, et al. Updated international clinical recommendations on scar management: Part 1 – Evaluating the evidence. *Dermatologic Surgery*, 2014.",
    "Gold MH, et al. Updated international clinical recommendations on scar management: Part 2 – Algorithms for scar prevention and treatment. *Dermatologic Surgery*, 2014.",
    f"Monstrey S, et al. Updated scar management practical guidelines: non-invasive and invasive measures. *Journal of Plastic, Reconstructive & Aesthetic Surgery*, 2014. {pm(24888226)}",
    f"Management of scars: updated practical guidelines and use of silicones. *European Journal of Dermatology*, 2014. {pm(25141160)}",
],
"come-eliminare-capillari-macchie-rosse-viso-laser-ktp": [
    f"A split-face comparison study of pulsed 532-nm KTP laser and 595-nm pulsed dye laser in the treatment of facial telangiectasias and diffuse telangiectatic facial erythema. *Dermatologic Surgery*, 2007. {pm(17430378)}",
    f"Laser and energy-based devices for treating rosacea: a systematic review and network meta-analysis. *Journal der Deutschen Dermatologischen Gesellschaft*, 2025. {pmc(12800891)}",
    ROSCO,
],
"come-eliminare-cicatrici-acne-laser-ultrapulse-lumenis": [
    f"A systematic review and meta-analysis on the effects of the ultra-pulse CO2 fractional laser in the treatment of depressed acne scars. *Annals of Palliative Medicine*, 2022. {pm(35249351)}",
    "Xu Y, Deng Y. Ablative Fractional CO2 Laser for Facial Atrophic Acne Scars. *Facial Plastic Surgery*, 2018. " + doi("10.1055/s-0037-1606096"),
    f"The efficacy of fractional CO2 laser in acne scar treatment: a meta-analysis. *Dermatologic Therapy*, 2021. {pm(33190373)}",
],
"fraxel-laser-cura-pelle": [
    f"Manstein D, Herron GS, Sink RK, Tanner H, Anderson RR. Fractional photothermolysis: a new concept for cutaneous remodeling using microscopic patterns of thermal injury. *Lasers in Surgery and Medicine*, 2004. {pm(15216537)}",
    f"Fractional photothermolysis: current and future applications. *Lasers in Surgery and Medicine*, 2006. {pm(16532440)}",
],
"luce-pulsata-alta-intensita-soluzione-per-acne-rosacea": [
    f"Meta-analysis of the efficacy of intense pulsed light and pulsed-dye laser therapy in the management of rosacea. *Journal of Cosmetic Dermatology*, 2024. {pmc(11626304)}",
    "Efficacy and safety of intense pulsed light in rosacea: a systematic review. *Indian Journal of Dermatology, Venereology and Leprology*, 2024. [IJDVL](https://ijdvl.com/efficacy-and-safety-of-intense-pulsed-light-in-rosacea-a-systematic-review/)",
    ROSCO,
],
"luce-pulsata-laser-quale-scegliere-per-bellezza": [
    f"Husain Z, Alster TS. The role of lasers and intense pulsed light technology in dermatology. *Clinical, Cosmetic and Investigational Dermatology*, 2016. {pmc(4745852)}",
    f"Babilas P, et al. Intense pulsed light (IPL): a review. *Lasers in Surgery and Medicine*, 2010. {pm(20166155)}",
    f"Goldberg DJ. Current trends in intense pulsed light. *Journal of Clinical and Aesthetic Dermatology*, 2012. {pmc(3390232)}",
],
"ringiovanire-sguardo-senza-bisturi-il-laser-resurfacing-palpebra-inferiore": [
    f"Patient satisfaction and management of postoperative complications following ablative carbon dioxide laser resurfacing of the lower eyelids. *Ophthalmic Plastic and Reconstructive Surgery*, 2021. {pm(33481534)}",
    f"Ocular and periocular complications of laser surgery. {pmc(2884823)}",
    "Laser Resurfacing of the Eyelids and Face. *EyeWiki*, American Academy of Ophthalmology. [EyeWiki](https://eyewiki.aao.org/Laser_Resurfacing_of_the_Eyelids_and_Face)",
],
"come-scegliere-centro-giusto-trattamento-prp-calvizie": [
    f"Platelet-rich plasma preparation: recommendations for dermatological indications. IADVL Academy of Dermatology. {pmc(8664176)}",
    f"Dhurat R, Sukesh M. Principles and Methods of Preparation of Platelet-Rich Plasma: A Review and Author’s Perspective. *Journal of Cutaneous and Aesthetic Surgery*, 2014. {pm(25722595)}",
    f"Platelet-Rich Plasma in Androgenetic Alopecia. {pm(34976879)}",
],
"fosfatidilcolina-alleato-naturale-contro-cellulite-grasso-localizzato": [
    "American Society of Plastic Surgeons. Policy Statement on Mesotherapy/Injection Lipolysis, 2019. [plasticsurgery.org](https://www.plasticsurgery.org/documents/Health-Policy/Resources/2019-mesotherapy-injection-lipolysis.pdf)",
    f"Phosphatidylcholine and sodium deoxycholate in the treatment of localized fat: a double-blind, randomized study. *Dermatologic Surgery*, 2008. {pm(18053049)}",
    f"Injection Lipolysis: A Systematic Review of Literature and Our Experience with a Combination of Phosphatidylcholine and Deoxycholate over a Period of 14 Years in 1269 Patients. {pmc(6371720)}",
],
"medicina-rigenerativa-prp-cellule-staminali-ringiovanire-corpo": [
    f"Procedure, applications, and outcomes of autologous fat grafting. *Annals of Medicine and Surgery*, 2017. {pmc(5491488)}",
    f"Adipose-Derived Stem Cell, Stromal Vascular Fraction, and Regenerative Cell Enrichment in Fat Grafting: A Systematic Review of Safety and Functional Outcomes. *Cureus*, 2025. {pmc(12812246)}",
    "Role of mesenchymal cells in enhancing cosmetic outcomes for autologous augmented fat transfers for facial rejuvenation and reconstructive surgery. *Frontiers in Medicine*, 2024. " + doi("10.3389/fmed.2024.1466939"),
    f"Li M, et al. Effectiveness of Platelet-Rich Plasma in the Treatment of Androgenic Alopecia: A Meta-Analysis. *Aesthetic Plastic Surgery*, 2023. {pmc(10980625)}",
],
"onde-durto-soluzione-eliminare-cellulite": [
    "Knobloch K, Kraemer R. Extracorporeal shock wave therapy (ESWT) for the treatment of cellulite – A current metaanalysis. 2015. [Università di Lubecca](https://research.uni-luebeck.de/en/publications/extracorporeal-shock-wave-therapy-eswt-for-the-treatment-of-cellu/)",
    f"Placebo controlled, prospectively randomized, double-blinded study for the investigation of the effectiveness and safety of the acoustic wave therapy (AWT) for cellulite treatment. 2013. {pm(23688206)}",
    "Wigley CH, Janssen TJ, Mosahebi A. Shock Wave Therapy in Plastic Surgery: A Review of the Current Indications. *Aesthetic Surgery Journal*, 2023. " + doi("10.1093/asj/sjac262"),
    f"Luebberding S, Krueger N, Sadick NS. Cellulite: an evidence-based review. *American Journal of Clinical Dermatology*, 2015. {pm(25940753)}",
],
"profhilo-ringiovanire-viso-naturale-duraturo": [
    f"Efficacy and Tolerability of Hybrid Complexes of High- and Low-Molecular-Weight Hyaluronan Intradermal Injections for the Treatment of Skin Roughness and Laxity of the Neck. 2022. {pmc(9509274)}",
    f"Hyaluronic Acid Hybrid Cooperative Complexes Nearing 10 Years of Use: Update on Safety Assessment Based on Post-Marketing Surveillance Data. {pmc(12257262)}",
    f"Hyaluronan Hybrid Cooperative Complexes as a Novel Frontier for Cellular Bioprocesses Re-Activation. *PLoS One*, 2016. {pm(27723763)}",
],
"trattamento-iperidrosi-roma-cura-tossina-botulinica": [
    f"Heckmann M, Ceballos-Baumann AO, Plewig G. Botulinum toxin A for axillary hyperhidrosis (excessive sweating). *New England Journal of Medicine*, 2001. {pm(11172190)}",
    f"Naumann M, Lowe NJ. Botulinum toxin type A in treatment of bilateral primary axillary hyperhidrosis: randomised, parallel group, double blind, placebo controlled trial. *BMJ*, 2001. {pmc(55572)}",
    f"Lowe NJ, et al. Efficacy and safety of botulinum toxin type A in the treatment of primary axillary hyperhidrosis: a 52-week multicenter double-blind study. *Journal of the American Academy of Dermatology*, 2007. {pm(17306417)}",
],
"trattamento-prp-roma-soluzione-alopecia": [
    f"Platelet-Rich Plasma for Androgenetic Alopecia: A Systematic Review and Meta-Analysis of Randomized Controlled Trials. *Journal of Cutaneous Medicine and Surgery*, 2023. {pm(37533146)}",
    f"Li M, et al. Effectiveness of Platelet-Rich Plasma in the Treatment of Androgenic Alopecia: A Meta-Analysis. *Aesthetic Plastic Surgery*, 2023. {pmc(10980625)}",
    f"Kieling L, et al. Is autologous platelet-rich plasma capable of increasing hair density in patients with androgenic alopecia? A systematic review and meta-analysis of randomized clinical trials. 2024. {pmc(11551241)}",
],
"dismorfofobia-corpo-ossessione": [
    "NICE. Obsessive-compulsive disorder and body dysmorphic disorder: treatment (CG31). [nice.org.uk](https://www.nice.org.uk/guidance/CG31)",
    f"Veale D, et al. Body dysmorphic disorder in different settings: a systematic review and estimated weighted prevalence. *Body Image*, 2016. {pm(27498379)}",
    f"Prevalence of Body Dysmorphic Disorder in Plastic Surgery and Dermatology Patients: A Systematic Review with Meta-Analysis. *Aesthetic Plastic Surgery*, 2017. {pm(28411353)}",
    f"Kaleeny JD, Janis JE. Body Dysmorphic Disorder in Aesthetic and Reconstructive Plastic Surgery: A Systematic Review and Meta-Analysis. *Healthcare*, 2024. {pmc(11241264)}",
],
"equilibrio-armonia-principi-chirurgia-medicina-estetica": [
    f"Naini FB. The golden ratio: dispelling the myth. *Maxillofacial Plastic and Reconstructive Surgery*, 2024. {pm(38228978)}",
    f"Quantitative facial measurements in assessing beauty: a review. *Aesthetic Plastic Surgery*, 2018. {pmc(5786654)}",
    f"Arian H, et al. Cosmetic Surgery and the Diversity of Cultural and Ethnic Perceptions of Facial, Breast, and Gluteal Aesthetics in Women: A Comprehensive Review. 2023. {pmc(10258039)}",
],
"gaspare-tagliacozzi-il-genio-italiano-della-chirurgia-plastica-e-le-prospettive-future-della-sua-disciplina": [
    "Tagliacozzi G. *De Curtorum Chirurgia per Insitionem*. Venezia, Gaspare Bindoni il Giovane, 1597.",
    f"Gaspare Tagliacozzi, pioneer of plastic surgery and the spread of his technique throughout Europe in «De Curtorum Chirurgia per Insitionem». *European Review for Medical and Pharmacological Sciences*, 2014. {pm(24610608)}",
    f"Zimbler MS. Gaspare Tagliacozzi (1545–1599): renaissance surgeon. *Archives of Facial Plastic Surgery*, 2001. {pm(11710869)}",
],
}

if __name__ == "__main__":
    assert set(FONTI) == {p.stem for p in REV.glob("*.txt")}, set(FONTI) ^ {p.stem for p in REV.glob("*.txt")}
    for slug, voci in FONTI.items():
        p = REV / f"{slug}.txt"
        t = re.sub(r"\n+## Fonti\n.*\Z", "", p.read_text(encoding="utf-8").rstrip(), flags=re.S)
        t += "\n\n## Fonti\n\n" + INTRO + "\n\n" + "\n".join(f"- {v}" for v in voci) + "\n"
        p.write_text(t, encoding="utf-8")
    print(f"Fonti aggiunte a {len(FONTI)} articoli")
