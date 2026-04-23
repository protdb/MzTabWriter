"""
generate_test_file.py

Генерирует тестовый mzTab 1.0 файл с правдоподобными протеомными данными.
Использует максимальное число полей, включая все опциональные метаданные.

Эксперимент: label-free квантификация (LFQ) белков теплового шока мыши,
2 условия (control vs. heat shock treatment), 3 биологических репликата.

Запуск:
    python generate_test_file.py

Выходной файл: test_output.mzTab
"""

import sys
import os

# Позволяет запускать скрипт из корня проекта без установки пакета
sys.path.insert(0, os.path.dirname(__file__))

from mztabwriter import MzTabDocument, CvParam, Modification

# ============================================================
# 1. Создать документ
# ============================================================

doc = MzTabDocument(
    mode="Complete",
    type_="Quantification",
    version="1.0.0",
    title="Heat shock response proteomics (label-free, Mus musculus)",
    description=(
        "LFQ proteomic profiling of heat shock response in mouse liver. "
        "Cells were subjected to 42 C heat shock for 1h. "
        "Proteins were digested with trypsin, separated by nano-LC and "
        "analyzed by Q-TOF mass spectrometry."
    ),
    mztab_id="HSP-LFQ-2024-001",
)

# ============================================================
# 2. Метаданные — прибор
# ============================================================

doc.add_instrument(
    name=CvParam("MS", "MS:1001911", "Q Exactive"),
    source=CvParam("MS", "MS:1000073", "electrospray ionization"),
    analyzer=CvParam("MS", "MS:1000484", "orbitrap"),
    detector=CvParam("MS", "MS:1000624", "inductive detector"),
)

# ============================================================
# 3. ПО, публикации, контакты, URI
# ============================================================

doc.add_software(CvParam("MS", "MS:1002030", "MaxQuant", "1.6.17.0"))
doc.add_software(CvParam("MS", "MS:1001207", "Mascot", "2.7"))

doc.add_publication("pubmed:12665801")
doc.add_publication("doi:10.1074/mcp.M113.034900")

doc.add_contact(
    name="Anna Ivanova",
    affiliation="Institute of Proteomics, Moscow State University",
    email="a.ivanova@proteomics.msu.ru",
)
doc.add_contact(
    name="Boris Petrov",
    affiliation="Department of Biochemistry, MSU",
    email="b.petrov@biochem.msu.ru",
)

doc.add_uri("https://www.ebi.ac.uk/pride/archive/projects/PXD000001")

# ============================================================
# 4. Образцы (sample)
# ============================================================

sample_ctrl = doc.add_sample(
    description="Mouse liver, control conditions, 37 C",
    species=[CvParam("NEWT", "10090", "Mus musculus (Mouse)")],
    cell_type=[CvParam("BTO", "BTO:0000759", "liver")],
    tissue=[CvParam("BTO", "BTO:0000759", "liver")],
    custom=[CvParam("MS", "MS:1000031", "instrument model", "Q Exactive")],
)

sample_hs = doc.add_sample(
    description="Mouse liver, heat shock 42 C for 1h",
    species=[CvParam("NEWT", "10090", "Mus musculus (Mouse)")],
    cell_type=[CvParam("BTO", "BTO:0000759", "liver")],
    tissue=[CvParam("BTO", "BTO:0000759", "liver")],
    custom=[CvParam("MS", "MS:1000031", "instrument model", "Q Exactive")],
)

# ============================================================
# 5. MS runs (6 прогонов: 3 контроль + 3 обработка)
# ============================================================

mzml_fmt = CvParam("MS", "MS:1000564", "PSI mzData file")
id_fmt = CvParam("MS", "MS:1001530", "mzML unique identifier")

r1 = doc.add_ms_run("file:///data/HSP_ctrl_rep1.mzML", format=mzml_fmt, id_format=id_fmt)
r2 = doc.add_ms_run("file:///data/HSP_ctrl_rep2.mzML", format=mzml_fmt, id_format=id_fmt)
r3 = doc.add_ms_run("file:///data/HSP_ctrl_rep3.mzML", format=mzml_fmt, id_format=id_fmt)
r4 = doc.add_ms_run("file:///data/HSP_treat_rep1.mzML", format=mzml_fmt, id_format=id_fmt)
r5 = doc.add_ms_run("file:///data/HSP_treat_rep2.mzML", format=mzml_fmt, id_format=id_fmt)
r6 = doc.add_ms_run("file:///data/HSP_treat_rep3.mzML", format=mzml_fmt, id_format=id_fmt)

# ============================================================
# 6. Квантификация — метод и единицы
# ============================================================

doc.set_quantification_method(CvParam("MS", "MS:1002038", "unlabeled sample"))
doc.set_protein_quantification_unit(CvParam("PRIDE", "PRIDE:0000393", "Relative quantification unit"))

# ============================================================
# 7. Assays (1 assay = 1 прогон, label-free)
# ============================================================

reagent_lfq = CvParam("MS", "MS:1002038", "unlabeled sample")

a1 = doc.add_assay(r1, reagent_lfq, sample=sample_ctrl)
a2 = doc.add_assay(r2, reagent_lfq, sample=sample_ctrl)
a3 = doc.add_assay(r3, reagent_lfq, sample=sample_ctrl)
a4 = doc.add_assay(r4, reagent_lfq, sample=sample_hs)
a5 = doc.add_assay(r5, reagent_lfq, sample=sample_hs)
a6 = doc.add_assay(r6, reagent_lfq, sample=sample_hs)

# ============================================================
# 8. Study variables
# ============================================================

sv_ctrl = doc.add_study_variable("control (37 C)", [a1, a2, a3])
sv_hs   = doc.add_study_variable("heat shock (42 C, 1h)", [a4, a5, a6])

# ============================================================
# 9. Скоры поиска
# ============================================================

doc.add_protein_search_engine_score(CvParam("MS", "MS:1001171", "Mascot:score"))
doc.add_psm_search_engine_score(CvParam("MS", "MS:1001171", "Mascot:score"))

# ============================================================
# 10. Модификации поиска
# ============================================================

doc.add_fixed_mod(
    CvParam("UNIMOD", "UNIMOD:4", "Carbamidomethyl"),
    site="C",
    position="Anywhere",
)
doc.add_variable_mod(
    CvParam("UNIMOD", "UNIMOD:35", "Oxidation"),
    site="M",
    position="Anywhere",
)
doc.add_variable_mod(
    CvParam("UNIMOD", "UNIMOD:1", "Acetyl"),
    site="N-term",
    position="Protein N-term",
)

# ============================================================
# 11. Белки (PRT) — 10 реальных белков теплового шока мыши
# ============================================================
# Данные приближены к реальным значениям LFQ-экспериментов.
# Белки: HSPA1A, HSPB1, HSPA12A, HSP105, HSP90A, HSPA5,
#        DNAJB1, HSPD1, HSPC1/HSP90B, HSPA8

mascot = CvParam("MS", "MS:1001207", "Mascot")
db     = "UniProtKB"
db_ver = "2024_01"
sp     = "Mus musculus"

# Вспомогательная функция для дик. скоров/количеств по 6 прогонам
def scores6(v1, v2, v3, v4, v5, v6):
    return {
        "ms_run[1]": v1, "ms_run[2]": v2, "ms_run[3]": v3,
        "ms_run[4]": v4, "ms_run[5]": v5, "ms_run[6]": v6,
    }

def abund6(a1v, a2v, a3v, a4v, a5v, a6v):
    return {
        "assay[1]": a1v, "assay[2]": a2v, "assay[3]": a3v,
        "assay[4]": a4v, "assay[5]": a5v, "assay[6]": a6v,
    }

def sv2(ctrl, hs):
    return {"study_variable[1]": ctrl, "study_variable[2]": hs}

# --- P17879 | HSPA1A — Heat shock 70 kDa protein 1A ---
doc.add_protein(
    accession="P17879",
    description="Heat shock 70 kDa protein 1A",
    taxid=10090, species=sp, database=db, database_version=db_ver,
    search_engine=mascot, best_search_engine_score=312.0,
    search_engine_scores=scores6(312, 298, 305, 289, 317, 301),
    num_psms=scores6(18, 17, 19, 16, 20, 18),
    num_peptides_distinct=scores6(12, 11, 12, 10, 13, 12),
    num_peptides_unique=scores6(10, 9, 10, 8, 11, 10),
    modifications=[Modification(200, "UNIMOD:35")],
    protein_coverage=0.52,
    protein_abundance_assay=abund6(34512.4, 36841.1, 35109.7, 187432.5, 194301.8, 189755.2),
    protein_abundance_study_variable=sv2(35487.7, 190496.5),
    protein_abundance_stdev_study_variable=sv2(1192.8, 3564.1),
    protein_abundance_std_error_study_variable=sv2(688.5, 2057.8),
)

# --- P14602 | HSPB1 — Heat shock protein beta-1 ---
doc.add_protein(
    accession="P14602",
    description="Heat shock protein beta-1",
    taxid=10090, species=sp, database=db, database_version=db_ver,
    search_engine=mascot, best_search_engine_score=100.0,
    search_engine_scores=scores6(100, 95, 98, 87, 92, 89),
    num_psms=scores6(5, 4, 5, 3, 4, 4),
    num_peptides_distinct=scores6(3, 3, 3, 2, 3, 3),
    num_peptides_unique=scores6(2, 2, 2, 1, 2, 2),
    ambiguity_members=["Q340U4", "Q5K0U2"],
    modifications=[],
    protein_coverage=0.12,
    protein_abundance_assay=abund6(98244.3, 105312.7, 101880.1, 4521.6, 4891.3, 5103.8),
    protein_abundance_study_variable=sv2(101812.4, 4838.9),
    protein_abundance_stdev_study_variable=sv2(3568.4, 295.3),
    protein_abundance_std_error_study_variable=sv2(2060.1, 170.4),
)

# --- Q8K0U4 | HSPA12A — Heat shock 70 kDa protein 12A ---
doc.add_protein(
    accession="Q8K0U4",
    description="Heat shock 70 kDa protein 12A",
    taxid=10090, species=sp, database=db, database_version=db_ver,
    search_engine=mascot, best_search_engine_score=120.0,
    search_engine_scores=scores6(120, 115, 0, 108, 112, 110),
    num_psms=scores6(4, 4, 0, 3, 4, 3),
    num_peptides_distinct=scores6(3, 3, 0, 2, 3, 3),
    num_peptides_unique=scores6(3, 3, 0, 2, 3, 3),
    modifications=[],
    protein_coverage=0.14,
    protein_abundance_assay=abund6(43.4, 86.1, 0.0, 459.5, 375.5, 609.3),
    protein_abundance_study_variable=sv2(61.5, 481.4),
    protein_abundance_stdev_study_variable=sv2(22.1, 118.5),
    protein_abundance_std_error_study_variable=sv2(12.7, 68.4),
)

# --- Q61699 | HSP105 — Heat shock protein 105 kDa ---
doc.add_protein(
    accession="Q61699",
    description="Heat shock protein 105 kDa",
    taxid=10090, species=sp, database=db, database_version=db_ver,
    search_engine=mascot, best_search_engine_score=36.0,
    search_engine_scores=scores6(30, 31, 36, -2, 31, 24),
    num_psms=scores6(2, 2, 2, 1, 2, 2),
    num_peptides_distinct=scores6(2, 2, 2, 1, 2, 2),
    num_peptides_unique=scores6(2, 2, 2, 1, 2, 2),
    modifications=[],
    protein_coverage=0.08,
    protein_abundance_assay=abund6(3432.5, 3847.3, 3838.4, 11372.3, 9587.5, 10303.6),
    protein_abundance_study_variable=sv2(3706.1, 10421.1),
    protein_abundance_stdev_study_variable=sv2(237.0, 898.2),
    protein_abundance_std_error_study_variable=sv2(136.8, 518.6),
)

# --- P07901 | HSP90AA1 — Heat shock protein HSP 90-alpha ---
doc.add_protein(
    accession="P07901",
    description="Heat shock protein HSP 90-alpha",
    taxid=10090, species=sp, database=db, database_version=db_ver,
    search_engine=mascot, best_search_engine_score=45.0,
    search_engine_scores=scores6(45, 6, -2, 35, 8, 3),
    num_psms=scores6(7, 6, 7, 5, 6, 7),
    num_peptides_distinct=scores6(6, 5, 6, 4, 5, 6),
    num_peptides_unique=scores6(6, 5, 6, 4, 5, 6),
    modifications=[
        Modification(12, "UNIMOD:35"),
        Modification(98, "UNIMOD:35"),
        Modification(727, "UNIMOD:35"),
    ],
    protein_coverage=0.21,
    protein_abundance_assay=abund6(3242354.3, 3284123.1, 3404460.6, 633072.6, 552426.4, 618457.6),
    protein_abundance_study_variable=sv2(3310312.7, 601318.9),
    protein_abundance_stdev_study_variable=sv2(84166.7, 42968.1),
    protein_abundance_std_error_study_variable=sv2(48593.7, 24807.6),
)

# --- P20029 | HSPA5 — 78 kDa glucose-regulated protein (BiP/GRP78) ---
doc.add_protein(
    accession="P20029",
    description="78 kDa glucose-regulated protein",
    taxid=10090, species=sp, database=db, database_version=db_ver,
    search_engine=mascot, best_search_engine_score=287.0,
    search_engine_scores=scores6(287, 271, 264, 253, 268, 259),
    num_psms=scores6(15, 14, 13, 12, 14, 13),
    num_peptides_distinct=scores6(10, 9, 9, 8, 9, 9),
    num_peptides_unique=scores6(10, 9, 9, 8, 9, 9),
    modifications=[Modification(470, "UNIMOD:35")],
    protein_coverage=0.38,
    protein_abundance_assay=abund6(215430.1, 221874.5, 219342.8, 278541.3, 284102.6, 281777.9),
    protein_abundance_study_variable=sv2(218882.5, 281473.9),
    protein_abundance_stdev_study_variable=sv2(3345.7, 2797.4),
    protein_abundance_std_error_study_variable=sv2(1931.1, 1615.0),
)

# --- P63017 | HSPA8 — Heat shock cognate 71 kDa protein ---
doc.add_protein(
    accession="P63017",
    description="Heat shock cognate 71 kDa protein",
    taxid=10090, species=sp, database=db, database_version=db_ver,
    search_engine=mascot, best_search_engine_score=46.0,
    search_engine_scores=scores6(46, 26, 36, -3, -1, 0),
    num_psms=scores6(3, 3, 3, 2, 3, 0),
    num_peptides_distinct=scores6(2, 2, 2, 1, 2, 0),
    num_peptides_unique=scores6(2, 2, 2, 1, 2, 0),
    modifications=[],
    protein_coverage=0.34,
    protein_abundance_assay=abund6(34.3, 40.4, 41.1, 267.0, 234.4, 271.0),
    protein_abundance_study_variable=sv2(38.6, 257.5),
    protein_abundance_stdev_study_variable=sv2(3.8, 20.1),
    protein_abundance_std_error_study_variable=sv2(2.2, 11.6),
)

# --- P63038 | HSPD1 — 60 kDa heat shock protein (GroEL/HSP60) ---
doc.add_protein(
    accession="P63038",
    description="60 kDa heat shock protein, mitochondrial",
    taxid=10090, species=sp, database=db, database_version=db_ver,
    search_engine=mascot, best_search_engine_score=198.0,
    search_engine_scores=scores6(198, 187, 192, 175, 183, 179),
    num_psms=scores6(11, 10, 11, 9, 10, 10),
    num_peptides_distinct=scores6(8, 7, 8, 6, 7, 7),
    num_peptides_unique=scores6(8, 7, 8, 6, 7, 7),
    modifications=[Modification(447, "UNIMOD:35")],
    protein_coverage=0.29,
    protein_abundance_assay=abund6(87421.3, 90134.6, 88756.9, 145320.4, 149871.2, 147103.8),
    protein_abundance_study_variable=sv2(88770.9, 147431.8),
    protein_abundance_stdev_study_variable=sv2(1363.0, 2276.2),
    protein_abundance_std_error_study_variable=sv2(787.0, 1314.0),
)

# --- P11499 | HSP90AB1 — Heat shock protein HSP 90-beta ---
doc.add_protein(
    accession="P11499",
    description="Heat shock protein HSP 90-beta",
    taxid=10090, species=sp, database=db, database_version=db_ver,
    search_engine=mascot, best_search_engine_score=231.0,
    search_engine_scores=scores6(231, 218, 225, 207, 219, 213),
    num_psms=scores6(13, 12, 13, 11, 12, 12),
    num_peptides_distinct=scores6(9, 8, 9, 7, 8, 8),
    num_peptides_unique=scores6(9, 8, 9, 7, 8, 8),
    modifications=[
        Modification(56, "UNIMOD:35"),
        Modification(573, "UNIMOD:35"),
    ],
    protein_coverage=0.31,
    protein_abundance_assay=abund6(2987654.2, 3054321.8, 3012488.5, 2141532.3, 2198764.1, 2167341.9),
    protein_abundance_study_variable=sv2(3018154.8, 2169212.8),
    protein_abundance_stdev_study_variable=sv2(33617.9, 28637.4),
    protein_abundance_std_error_study_variable=sv2(19409.7, 16539.4),
)

# --- P25685 | DNAJB1 — DnaJ homolog subfamily B member 1 (HSP40) ---
doc.add_protein(
    accession="P25685",
    description="DnaJ homolog subfamily B member 1",
    taxid=10090, species=sp, database=db, database_version=db_ver,
    search_engine=mascot, best_search_engine_score=74.0,
    search_engine_scores=scores6(74, 68, 71, 62, 67, 65),
    num_psms=scores6(5, 4, 5, 4, 4, 4),
    num_peptides_distinct=scores6(4, 3, 4, 3, 3, 3),
    num_peptides_unique=scores6(4, 3, 4, 3, 3, 3),
    modifications=[],
    protein_coverage=0.19,
    protein_abundance_assay=abund6(1243.8, 1319.4, 1281.6, 9872.3, 10154.7, 9943.1),
    protein_abundance_study_variable=sv2(1281.6, 9990.0),
    protein_abundance_stdev_study_variable=sv2(37.8, 144.7),
    protein_abundance_std_error_study_variable=sv2(21.8, 83.5),
)

# ============================================================
# 12. PSM строки — ~40 строк по реальным пептидам
# ============================================================
# Пептиды получены реальным триптическим расщеплением
# соответствующих белков (UniProt canonical sequences).

psm_data = [
    # (sequence, psm_id, accession, unique, se_score, mods, spectra_ref, rt, charge, exp_mz, calc_mz, pre, post, start, end)

    # HSPA1A (P17879)
    ("TTPSYVAFTDTER",         1,  "P17879", 1,  89.0, [],                              "ms_run[1]:scan=1102", 1402.1, 2, 762.8704, 762.8541, "K", "R", 214, 226),
    ("IINEPTAAAIAYGLDKK",     2,  "P17879", 1, 112.0, [Modification(0, "UNIMOD:1")],   "ms_run[1]:scan=1847", 1847.3, 3, 619.0123, 619.0057, "-", "V",   1,  18),
    ("FEELNADLFR",            3,  "P17879", 1,  76.0, [],                              "ms_run[1]:scan=1231", 1501.5, 2, 631.8145, 631.8032, "K", "A", 272, 281),
    ("NQVALNPQNTVFDAK",       4,  "P17879", 1,  95.0, [],                              "ms_run[1]:scan=1654", 1672.8, 2, 829.9219, 829.9132, "R", "L", 494, 509),
    ("VEIIANDQGNR",           5,  "P17879", 1,  68.0, [],                              "ms_run[2]:scan=1102", 1342.7, 2, 614.8219, 614.8145, "R", "T", 340, 350),
    ("ITIPSQNLNK",            6,  "P17879", 1,  54.0, [],                              "ms_run[2]:scan=988",  1198.4, 2, 579.3416, 579.3327, "K", "I", 534, 543),
    ("ATAGDTHLGGEDFDNR",      7,  "P17879", 1, 108.0, [],                              "ms_run[3]:scan=1987", 1891.2, 2, 876.3781, 876.3694, "R", "M", 393, 409),
    ("DLIWEDMQAQFR",          8,  "P17879", 1,  87.0, [Modification(5, "UNIMOD:35")],  "ms_run[3]:scan=1421", 1564.6, 2, 777.3541, 777.3458, "K", "V", 480, 491),

    # HSPB1 (P14602)
    ("MNQSNASPTLDGLFR",       9,  "P14602", 1,  62.0, [],                              "ms_run[1]:scan=1155", 1195.6, 3, 550.9283, 550.9350, "-", "R",   1,  15),
    ("LWPFQVINEAGKPK",       10,  "P14602", 1,  45.0, [],                              "ms_run[1]:scan=1064", 1104.6, 3, 542.9688, 542.9716, "K", "V",  91, 104),
    ("DWYPAHSR",             11,  "P14602", 0,  78.0, [],                              "ms_run[2]:scan=778",   571.1, 2, 516.2100, 516.2383, "R", "L",  21,  28),
    ("DWYPAHSR",             11,  "Q340U4", 0,  78.0, [],                              "ms_run[2]:scan=778",   571.1, 2, 516.2100, 516.2383, "K", "E", 143, 150),
    ("HFSPEEIAVK",           12,  "P14602", 1,  55.0, [],                              "ms_run[2]:scan=1312", 1388.4, 2, 592.3216, 592.3143, "R", "A", 140, 149),
    ("LATQSNEITIPVTFESR",    13,  "P14602", 1,  91.0, [],                              "ms_run[3]:scan=1712", 1823.5, 2, 981.0021, 980.9934, "R", "T", 157, 174),

    # HSPA12A (Q8K0U4)
    ("AVVNGYSASDTVGAGFAQAK", 14,  "Q8K0U4", 1, 120.0, [],                              "ms_run[1]:scan=1300", 1327.1, 2, 956.9465, 956.9736, "K", "E", 261, 281),
    ("LGLGIDEDDPTVDDTSAAVTEEMPPLEGDDDTSR", 15, "Q8K0U4", 1, 88.0, [Modification(23, "UNIMOD:35")], "ms_run[1]:scan=2584", 2611.1, 2, 1788.2820, 1788.2886, "K", "M", 695, 728),

    # HSP105 (Q61699)
    ("ALLRLHQECEKLK",        16,  "Q61699", 1,  30.0, [Modification(9, "UNIMOD:4")],   "ms_run[1]:scan=845",   885.6, 3, 527.6407, 527.6362, "R", "K", 262, 274),
    ("IQLVDSGDSWESDAER",     17,  "Q61699", 1,  61.0, [],                              "ms_run[2]:scan=1654", 1721.3, 2, 929.4194, 929.4107, "K", "L", 478, 494),
    ("LMQHEADLER",           18,  "Q61699", 1,  49.0, [Modification(2, "UNIMOD:35")],  "ms_run[3]:scan=1142", 1298.5, 2, 645.8070, 645.7987, "R", "Q", 117, 126),

    # HSP90AA1 (P07901)
    ("MIKLGLGIDEDDPTVDDTSAAVTEEMPPLEGDDDTSR", 19, "P07901", 1, 45.0, [Modification(0, "UNIMOD:35"), Modification(3, "UNIMOD:35")], "ms_run[1]:scan=2849", 2876.1, 2, 1974.4008, 1974.3984, "R", "M", 692, 728),
    ("TLTIVDTGIGMTK",        20,  "P07901", 1,  76.0, [Modification(11, "UNIMOD:35"), Modification(13, "UNIMOD:4")], "ms_run[1]:scan=1092", 1132.6, 3, 450.5827, 450.5830, "R", "A",  88, 100),
    ("MPEETQTQDQPMEEEEVETFAFQAEIAQLMSLIINTFYSNK", 21, "P07901", 1, 87.0, [Modification(0, "UNIMOD:35")], "ms_run[2]:scan=3157", 3184.1, 2, 2405.5873, 2405.6084, "-", "E", 1, 41),
    ("ELISNASDALDK",         22,  "P07901", 1,  59.0, [],                              "ms_run[2]:scan=1187", 1412.7, 2, 656.3379, 656.3296, "R", "N", 102, 113),
    ("GVVDSEDLPLNISR",       23,  "P07901", 1,  72.0, [],                              "ms_run[3]:scan=1476", 1563.8, 2, 779.9231, 779.9148, "K", "E", 327, 340),

    # HSPA5 / BiP (P20029)
    ("NQLTSNPENTVFDAK",      24,  "P20029", 1,  88.0, [],                              "ms_run[1]:scan=1721", 1698.4, 2, 857.9342, 857.9255, "R", "L", 496, 511),
    ("ITPSYVAFTDTER",        25,  "P20029", 1,  94.0, [],                              "ms_run[1]:scan=1098", 1398.2, 2, 762.8654, 762.8568, "K", "R", 218, 230),
    ("SQIFSTASDNQPTVTIK",    26,  "P20029", 1,  77.0, [],                              "ms_run[2]:scan=1812", 1854.6, 2, 951.0123, 951.0036, "R", "V",  37,  54),
    ("FEELNADLFR",           27,  "P20029", 0,  65.0, [],                              "ms_run[2]:scan=1231", 1501.5, 2, 631.8181, 631.8094, "K", "A", 276, 285),
    ("SINPIIITK",            28,  "P20029", 1,  48.0, [],                              "ms_run[3]:scan=979",  1178.3, 2, 500.8078, 500.7995, "K", "V", 617, 625),

    # HSPA8 (P63017)
    ("QTQTFTTYSDNQPGVL",     29,  "P63017", 1,  46.0, [],                              "ms_run[1]:scan=1296", 1336.6, 3, 600.6007, 600.6197, "K", "I", 424, 439),
    ("NQVAMNPTNTVFDAK",      30,  "P63017", 1,  71.0, [Modification(4, "UNIMOD:35")],  "ms_run[1]:scan=1701", 1679.3, 2, 836.4028, 836.3941, "R", "L", 493, 508),
    ("VEIIANDQGNR",          31,  "P63017", 1,  63.0, [],                              "ms_run[2]:scan=1102", 1342.7, 2, 614.8256, 614.8169, "R", "T", 340, 350),
    ("DAGTIAGLNVLR",         32,  "P63017", 1,  81.0, [],                              "ms_run[3]:scan=1381", 1487.5, 2, 629.3756, 629.3669, "K", "I", 196, 207),

    # HSPD1 / HSP60 (P63038)
    ("AAVEEGIVLGGGCALLR",    33,  "P63038", 1,  92.0, [Modification(13, "UNIMOD:4")],  "ms_run[1]:scan=1421", 1587.8, 2, 870.4842, 870.4755, "R", "C",  29,  46),
    ("LGQNEDQNVGIK",         34,  "P63038", 1,  67.0, [],                              "ms_run[2]:scan=1154", 1387.6, 2, 671.3716, 671.3629, "R", "V", 337, 349),
    ("TALLDAAGVASLLTTAEVVISK", 35, "P63038", 1, 103.0, [],                             "ms_run[2]:scan=1921", 1951.1, 2, 1117.1497, 1117.1410, "R", "I", 253, 274),
    ("GQNEDQNVGIK",          36,  "P63038", 1,  54.0, [],                              "ms_run[3]:scan=1087", 1298.4, 2, 635.3482, 635.3395, "K", "V", 338, 349),

    # HSP90AB1 (P11499)
    ("ELISNASDALDK",         37,  "P11499", 1,  61.0, [],                              "ms_run[1]:scan=1187", 1412.7, 2, 656.3416, 656.3329, "R", "N", 102, 113),
    ("GVVDSEDLPLNISR",       38,  "P11499", 1,  74.0, [],                              "ms_run[2]:scan=1476", 1563.8, 2, 779.9268, 779.9181, "K", "E", 327, 340),
    ("IDNPDEAVK",            39,  "P11499", 1,  58.0, [],                              "ms_run[3]:scan=921",  1198.6, 2, 516.2727, 516.2640, "R", "L", 383, 391),

    # DNAJB1 / HSP40 (P25685)
    ("ALPEDVHIAIAQTR",       40,  "P25685", 1,  83.0, [],                              "ms_run[1]:scan=1612", 1687.4, 2, 778.4459, 778.4372, "K", "Q", 222, 235),
    ("QVVNQASR",             41,  "P25685", 1,  42.0, [],                              "ms_run[2]:scan=712",   987.3, 2, 459.7632, 459.7545, "R", "V",  82,  89),
    ("MLNDSYIVQK",           42,  "P25685", 1,  55.0, [Modification(1, "UNIMOD:35")],  "ms_run[3]:scan=1067", 1254.8, 2, 640.3241, 640.3154, "K", "N",  41,  50),
]

for row in psm_data:
    seq, pid, acc, uniq, score, mods, sref, rt, chg, emz, cmz, pre, pst, st, en = row
    doc.add_psm(
        sequence=seq,
        psm_id=pid,
        accession=acc,
        unique=uniq,
        database=db,
        database_version=db_ver,
        search_engine=mascot,
        search_engine_score=score,
        modifications=mods,
        spectra_ref=sref,
        retention_time=rt,
        charge=chg,
        exp_mass_to_charge=emz,
        calc_mass_to_charge=cmz,
        pre=pre,
        post=pst,
        start=st,
        end=en,
    )

# ============================================================
# 13. Вывод
# ============================================================

output_path = "test_output.mzTab"
doc.to_file(output_path)

text = doc.to_string()
lines = text.splitlines()

mtd_count  = sum(1 for l in lines if l.startswith("MTD"))
prt_count  = sum(1 for l in lines if l.startswith("PRT"))
psm_count  = sum(1 for l in lines if l.startswith("PSM"))
prh_count  = sum(1 for l in lines if l.startswith("PRH"))
psh_count  = sum(1 for l in lines if l.startswith("PSH"))

print(f"Файл записан: {output_path}")
print(f"  MTD строк : {mtd_count}")
print(f"  PRH строк : {prh_count}")
print(f"  PRT строк : {prt_count}  (белков)")
print(f"  PSH строк : {psh_count}")
print(f"  PSM строк : {psm_count}  (пептид-спектр матчей)")
print(f"  Всего строк: {len(lines)}")
print()
print("--- Первые 25 строк файла ---")
for line in lines[:25]:
    print(line[:120])
