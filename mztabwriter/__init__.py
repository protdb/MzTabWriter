"""
mztabwriter — минималистичная библиотека для формирования mzTab 1.0 файлов
протеомного типа.

Поддерживаемые режимы:
    - mzTab-mode: Complete / Summary
    - mzTab-type: Quantification / Identification

Зависимости:
    Обязательные: нет (только стандартная библиотека Python 3.10+)
    Опциональные: pandas (для методов add_proteins_from_dataframe /
                  add_psms_from_dataframe)

Быстрый старт::

    from mztabwriter import MzTabDocument, CvParam, Modification

    doc = MzTabDocument(
        mode="Complete",
        type_="Quantification",
        description="Label-free quantification experiment",
    )

    run1 = doc.add_ms_run("file:///data/sample1.mzML")
    run2 = doc.add_ms_run("file:///data/sample2.mzML")

    reagent = CvParam("MS", "MS:1002038", "unlabeled sample")
    a1 = doc.add_assay(run1, reagent)
    a2 = doc.add_assay(run2, reagent)

    doc.add_study_variable("control", [a1])
    doc.add_study_variable("treatment", [a2])

    doc.add_protein_search_engine_score(CvParam("MS", "MS:1001171", "Mascot:score"))
    doc.add_fixed_mod(CvParam("UNIMOD", "UNIMOD:4", "Carbamidomethyl"), site="C")
    doc.add_variable_mod(CvParam("UNIMOD", "UNIMOD:35", "Oxidation"), site="M")

    doc.add_protein(
        accession="P63017",
        description="Heat shock cognate 71 kDa protein",
        taxid=10090,
        species="Mus musculus",
        database="UniProtKB",
        database_version="2013_08",
        search_engine=CvParam("MS", "MS:1001207", "Mascot"),
        best_search_engine_score=46.0,
        protein_coverage=0.34,
        protein_abundance_assay={"assay[1]": 34.3, "assay[2]": 266.9},
        protein_abundance_study_variable={"study_variable[1]": 34.3, "study_variable[2]": 266.9},
    )

    print(doc.to_string())
    doc.to_file("output.mzTab")
"""

from .document import MzTabDocument
from .types import (
    Assay,
    CvParam,
    Modification,
    MsRun,
    Sample,
    SearchEngineScore,
    SearchModification,
    StudyVariable,
)
from .rows import ProteinRow, PsmRow

__all__ = [
    "MzTabDocument",
    "CvParam",
    "Modification",
    "MsRun",
    "Sample",
    "Assay",
    "StudyVariable",
    "SearchEngineScore",
    "SearchModification",
    "ProteinRow",
    "PsmRow",
]

__version__ = "0.1.0"
