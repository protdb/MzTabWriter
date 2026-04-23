"""
Вспомогательные типы данных для mzTab 1.0 (Proteomics).

Основные концепции формата:
- CV-параметр (CvParam): четырёхэлементный кортеж [CV-label, accession, name, value]
  Записывается как: [MS, MS:1001207, Mascot, ]
- null: отсутствующее значение, записывается строкой "null"
- Индексированные сущности: ms_run[1], assay[1], study_variable[1] и т.д.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


# ---------------------------------------------------------------------------
# CvParam
# ---------------------------------------------------------------------------

@dataclass
class CvParam:
    """Контролируемый словарный параметр (CV parameter).

    Записывается в файл как: [cv_label, accession, name, value]
    Например: [MS, MS:1001207, Mascot, ] или [UNIMOD, UNIMOD:4, Carbamidomethyl, ]

    Attributes:
        cv_label:   Сокращённое имя онтологии (MS, UNIMOD, PRIDE, PSI и т.д.)
        accession:  Идентификатор термина в онтологии (например, MS:1001207)
        name:       Человекочитаемое название термина
        value:      Необязательное значение параметра (по умолчанию пустая строка)
    """

    cv_label: str
    accession: str
    name: str
    value: str = ""

    def __str__(self) -> str:
        return f"[{self.cv_label}, {self.accession}, {self.name}, {self.value}]"


# ---------------------------------------------------------------------------
# Модификация
# ---------------------------------------------------------------------------

@dataclass
class Modification:
    """Модификация аминокислоты/белка.

    Используется в колонках modifications у PRT, PEP, PSM секций.
    Формат записи: <position>-<cv_accession>, например: 0-UNIMOD:214 или 12-UNIMOD:35

    Attributes:
        position:    Позиция модификации (0-based) или None (не указана)
        cv_accession: Полный аккессион модификации в формате DB:ID (например UNIMOD:4)
    """

    position: Optional[int]
    cv_accession: str  # например "UNIMOD:4" или "UNIMOD:214"

    def __str__(self) -> str:
        pos = str(self.position) if self.position is not None else ""
        return f"{pos}-{self.cv_accession}"


# ---------------------------------------------------------------------------
# MsRun
# ---------------------------------------------------------------------------

@dataclass
class MsRun:
    """Описание одного МС-прогона (ms_run).

    Attributes:
        index:      Порядковый номер (1-based), используется как ms_run[index]
        location:   URI файла с данными (file:// или ftp://)
        format:     CV-параметр формата файла (необязательно)
        id_format:  CV-параметр формата идентификатора спектра (необязательно)
    """

    index: int
    location: str
    format: Optional[CvParam] = None
    id_format: Optional[CvParam] = None

    @property
    def ref(self) -> str:
        """Строковая ссылка вида ms_run[N]."""
        return f"ms_run[{self.index}]"


# ---------------------------------------------------------------------------
# Sample
# ---------------------------------------------------------------------------

@dataclass
class Sample:
    """Описание образца (sample).

    Attributes:
        index:       Порядковый номер (1-based)
        description: Свободное описание образца (необязательно)
        species:     Список CV-параметров таксономии (NEWT)
        cell_type:   Список CV-параметров типов клеток (CL)
        disease:     Список CV-параметров болезней
        tissue:      Список CV-параметров тканей
        custom:      Список произвольных CV-параметров
    """

    index: int
    description: Optional[str] = None
    species: list[CvParam] = field(default_factory=list)
    cell_type: list[CvParam] = field(default_factory=list)
    disease: list[CvParam] = field(default_factory=list)
    tissue: list[CvParam] = field(default_factory=list)
    custom: list[CvParam] = field(default_factory=list)

    @property
    def ref(self) -> str:
        return f"sample[{self.index}]"


# ---------------------------------------------------------------------------
# Assay
# ---------------------------------------------------------------------------

@dataclass
class Assay:
    """Описание одного эксперимента/прогона (assay).

    В протеомике assay объединяет один MsRun с методом квантификации
    и, опционально, привязкой к образцу.

    Attributes:
        index:                   Порядковый номер (1-based)
        ms_run:                  Ссылка на объект MsRun
        quantification_reagent:  CV-параметр реагента квантификации
        sample:                  Ссылка на Sample (необязательно)
        quantification_mods:     Список CV-параметров меток квантификации (SILAC и т.п.)
    """

    index: int
    ms_run: MsRun
    quantification_reagent: CvParam
    sample: Optional[Sample] = None
    quantification_mods: list[CvParam] = field(default_factory=list)

    @property
    def ref(self) -> str:
        return f"assay[{self.index}]"


# ---------------------------------------------------------------------------
# StudyVariable
# ---------------------------------------------------------------------------

@dataclass
class StudyVariable:
    """Группа ассеев, объединённых в одну условие/переменную эксперимента.

    Attributes:
        index:       Порядковый номер (1-based)
        description: Текстовое описание (например "heat shock response of control")
        assays:      Список ссылок на Assay, входящих в данную study_variable
    """

    index: int
    description: str
    assays: list[Assay] = field(default_factory=list)

    @property
    def ref(self) -> str:
        return f"study_variable[{self.index}]"


# ---------------------------------------------------------------------------
# SearchEngineScore
# ---------------------------------------------------------------------------

@dataclass
class SearchEngineScore:
    """Описание скора поискового движка.

    Attributes:
        index:   Порядковый номер (1-based)
        cv:      CV-параметр, описывающий тип скора
    """

    index: int
    cv: CvParam


# ---------------------------------------------------------------------------
# Modification for search
# ---------------------------------------------------------------------------

@dataclass
class SearchModification:
    """Модификация, использованная при поиске (fixed_mod / variable_mod).

    Attributes:
        index:    Порядковый номер (1-based)
        cv:       CV-параметр модификации (UNIMOD)
        site:     Модифицируемый аминокислотный остаток или N-term/C-term (необязательно)
        position: Позиционное ограничение: Anywhere / Any N-term / Protein N-term и т.п. (необязательно)
    """

    index: int
    cv: CvParam
    site: Optional[str] = None
    position: Optional[str] = None
