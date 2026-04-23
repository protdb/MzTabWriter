"""
Строки данных для секций PRT (Protein), PEP (Peptide), PSM.

Каждый датакласс соответствует одной строке в соответствующей секции mzTab.
Значение None во всех числовых/строковых полях записывается как "null".
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Optional

from .types import CvParam, Modification


# ---------------------------------------------------------------------------
# Вспомогательная функция
# ---------------------------------------------------------------------------

def _fmt(value: object) -> str:
    """Форматировать значение для записи в tsv-ячейку mzTab.

    - None  → "null"
    - float → убирает лишние нули, но сохраняет точку при необходимости
    - остальное → str()
    """
    if value is None:
        return "null"
    if isinstance(value, float):
        # Форматируем без лишних нулей
        formatted = f"{value:.10g}"
        return formatted
    return str(value)


# ---------------------------------------------------------------------------
# ProteinRow
# ---------------------------------------------------------------------------

@dataclass
class ProteinRow:
    """Одна строка секции PRT (белок).

    Обязательные поля (не должны быть None в корректном файле):
        accession, database, database_version, search_engine

    Поля квантификации (protein_abundance_*) задаются отдельно через
    MzTabDocument и в строке хранятся как словари {assay/sv_ref: value}.

    Attributes:
        accession:           Идентификатор белка в БД (например P63017)
        description:         Описание белка (необязательно)
        taxid:               NCBI Taxonomy ID (необязательно)
        species:             Название вида (необязательно)
        database:            Название базы данных (UniProtKB, IPI и т.д.)
        database_version:    Версия базы данных
        search_engine:       CV-параметр поискового движка
        best_search_engine_score: Лучший скор из всех прогонов для score[1]
        search_engine_scores:  Dict[ms_run_ref → score], для score[1]_ms_run[N]
        num_psms:            Dict[ms_run_ref → int], число PSM
        num_peptides_distinct: Dict[ms_run_ref → int]
        num_peptides_unique:   Dict[ms_run_ref → int]
        ambiguity_members:   Список аккессионов групп неоднозначности (через запятую)
        modifications:       Список Modification, найденных для этого белка
        protein_coverage:    Доля покрытия белка (0.0–1.0)
        protein_abundance_assay:          Dict[assay_ref → float]
        protein_abundance_study_variable: Dict[sv_ref → float]
        protein_abundance_stdev_study_variable: Dict[sv_ref → float]
        protein_abundance_std_error_study_variable: Dict[sv_ref → float]
    """

    accession: str
    description: Optional[str] = None
    taxid: Optional[int] = None
    species: Optional[str] = None
    database: Optional[str] = None
    database_version: Optional[str] = None
    search_engine: Optional[CvParam] = None
    best_search_engine_score: Optional[float] = None
    search_engine_scores: Mapping[str, Optional[float]] = field(default_factory=dict)
    num_psms: Mapping[str, Optional[int]] = field(default_factory=dict)
    num_peptides_distinct: Mapping[str, Optional[int]] = field(default_factory=dict)
    num_peptides_unique: Mapping[str, Optional[int]] = field(default_factory=dict)
    ambiguity_members: list[str] = field(default_factory=list)
    modifications: list[Modification] = field(default_factory=list)
    protein_coverage: Optional[float] = None
    protein_abundance_assay: Mapping[str, Optional[float]] = field(default_factory=dict)
    protein_abundance_study_variable: Mapping[str, Optional[float]] = field(default_factory=dict)
    protein_abundance_stdev_study_variable: Mapping[str, Optional[float]] = field(default_factory=dict)
    protein_abundance_std_error_study_variable: Mapping[str, Optional[float]] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# PsmRow
# ---------------------------------------------------------------------------

@dataclass
class PsmRow:
    """Одна строка секции PSM (peptide-spectrum match).

    Attributes:
        sequence:              Аминокислотная последовательность пептида
        psm_id:                Числовой идентификатор PSM (уникален в рамках файла)
        accession:             Идентификатор белка
        unique:                1 если пептид уникален для данного белка, иначе 0
        database:              Название базы данных
        database_version:      Версия базы данных
        search_engine:         CV-параметр поискового движка
        search_engine_score:   Скор поискового движка для score[1]
        modifications:         Список модификаций пептида
        spectra_ref:           Ссылка на спектр вида ms_run[N]:scan=X или ms_run[N]:spectrum=X
        retention_time:        Время удержания (в секундах)
        charge:                Заряд иона-предшественника
        exp_mass_to_charge:    Экспериментальное m/z
        calc_mass_to_charge:   Теоретическое m/z
        pre:                   Аминокислота перед пептидом ("-" для N-терминального)
        post:                  Аминокислота после пептида ("-" для C-терминального)
        start:                 Позиция первой аминокислоты в белке (1-based)
        end:                   Позиция последней аминокислоты в белке (1-based)
    """

    sequence: str
    psm_id: int
    accession: str
    unique: Optional[int] = None          # 1 или 0
    database: Optional[str] = None
    database_version: Optional[str] = None
    search_engine: Optional[CvParam] = None
    search_engine_score: Optional[float] = None
    modifications: list[Modification] = field(default_factory=list)
    spectra_ref: Optional[str] = None
    retention_time: Optional[float] = None
    charge: Optional[int] = None
    exp_mass_to_charge: Optional[float] = None
    calc_mass_to_charge: Optional[float] = None
    pre: Optional[str] = None
    post: Optional[str] = None
    start: Optional[int] = None
    end: Optional[int] = None
