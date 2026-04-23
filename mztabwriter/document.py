"""
Главный модуль библиотеки mztabwriter.

Содержит класс MzTabDocument — точку входа для формирования mzTab 1.0 файлов
протеомного типа (mzTab-type: Quantification или Identification).
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from typing import TYPE_CHECKING, Literal, Optional

from .rows import PsmRow, ProteinRow, _fmt
from .types import (
    Assay,
    CvParam,
    MsRun,
    Sample,
    SearchEngineScore,
    SearchModification,
    StudyVariable,
)

if TYPE_CHECKING:
    import pandas as pd

_TAB = "\t"
_NULL = "null"


# ---------------------------------------------------------------------------
# Вспомогательные функции форматирования
# ---------------------------------------------------------------------------

def _mods_str(mods: list) -> str:
    """Список модификаций → строка для файла.

    Пустой список означает «модификации не найдены» и кодируется как "0"
    согласно спецификации mzTab 1.0 (раздел 5.4). Значение "null" означает
    «информация не предоставлена» и недопустима в Complete mode.
    """
    if not mods:
        return "0"
    return ", ".join(str(m) for m in mods)


def _cv_or_null(cv: Optional[CvParam]) -> str:
    return str(cv) if cv is not None else _NULL


# ---------------------------------------------------------------------------
# MzTabDocument
# ---------------------------------------------------------------------------

class MzTabDocument:
    """Документ mzTab 1.0 протеомного типа.

    Порядок работы:
    1. Создать документ: ``doc = MzTabDocument(mode="Complete", type_="Quantification")``
    2. Заполнить метаданные: добавить ms_run, assay, study_variable, модификации и т.д.
    3. Добавить строки белков: ``doc.add_protein(...)``
    4. Добавить строки PSM: ``doc.add_psm(...)``
    5. Получить результат: ``doc.to_string()`` или ``doc.to_file("output.mzTab")``

    Attributes:
        mode:  Режим файла — "Complete" или "Summary"
        type_: Тип файла — "Quantification" или "Identification"
    """

    def __init__(
        self,
        mode: Literal["Complete", "Summary"] = "Complete",
        type_: Literal["Quantification", "Identification"] = "Quantification",
        version: str = "1.0.0",
        title: Optional[str] = None,
        description: Optional[str] = None,
        mztab_id: Optional[str] = None,
    ) -> None:
        """Создать новый пустой mzTab-документ.

        Args:
            mode:        Режим файла. "Complete" — все данные присутствуют,
                         "Summary" — агрегированные данные без per-run колонок.
            type_:       Тип данных. "Quantification" — количественный анализ,
                         "Identification" — только идентификация.
            version:     Версия формата mzTab (по умолчанию "1.0.0").
            title:       Опциональный заголовок эксперимента.
            description: Опциональное описание эксперимента.
            mztab_id:    Опциональный уникальный идентификатор файла (например ID в репозитории).
        """
        self.version = version
        self.mode = mode
        self.type_ = type_
        self.title = title
        self.description = description
        self.mztab_id = mztab_id

        # Метаданные
        self._ms_runs: list[MsRun] = []
        self._samples: list[Sample] = []
        self._assays: list[Assay] = []
        self._study_variables: list[StudyVariable] = []
        self._software: list[CvParam] = []          # software[N]
        self._publications: list[str] = []           # pubmed:XXXXX или doi:XXX
        self._contacts: list[dict] = []              # [{name, affiliation, email}]
        self._uris: list[str] = []                   # uri[N]
        self._fixed_mods: list[SearchModification] = []
        self._variable_mods: list[SearchModification] = []
        self._quantification_method: Optional[CvParam] = None
        self._protein_search_engine_scores: list[SearchEngineScore] = []
        self._psm_search_engine_scores: list[SearchEngineScore] = []
        self._protein_quantification_unit: Optional[CvParam] = None
        self._instruments: list[dict] = []           # [{name, source, analyzer, detector}]

        # Данные
        self._proteins: list[ProteinRow] = []
        self._psms: list[PsmRow] = []

    # ------------------------------------------------------------------
    # Методы добавления метаданных
    # ------------------------------------------------------------------

    def add_ms_run(
        self,
        location: str,
        format: Optional[CvParam] = None,
        id_format: Optional[CvParam] = None,
    ) -> MsRun:
        """Добавить источник MS-данных (ms_run).

        Args:
            location:  URI файла с данными (file:// или ftp://).
                       Например: ``"file:///data/experiment1.mzML"``
            format:    CV-параметр формата файла. Например:
                       ``CvParam("MS", "MS:1000564", "PSI mzData file")``
            id_format: CV-параметр формата идентификатора спектра. Например:
                       ``CvParam("MS", "MS:1001530", "mzML unique identifier")``

        Returns:
            Созданный объект MsRun с автоматически присвоенным индексом.
        """
        idx = len(self._ms_runs) + 1
        run = MsRun(index=idx, location=location, format=format, id_format=id_format)
        self._ms_runs.append(run)
        return run

    def add_sample(
        self,
        description: Optional[str] = None,
        species: Optional[list[CvParam]] = None,
        cell_type: Optional[list[CvParam]] = None,
        disease: Optional[list[CvParam]] = None,
        tissue: Optional[list[CvParam]] = None,
        custom: Optional[list[CvParam]] = None,
    ) -> Sample:
        """Добавить описание образца (sample).

        Args:
            description: Свободное описание образца.
                         Например: ``"Unstimulated human blood platelets"``
            species:     Список CV-параметров таксономии (онтология NEWT).
                         Например: ``[CvParam("NEWT", "9606", "Homo sapiens (Human)")]``
            cell_type:   Список CV-параметров типа клеток (онтология CL).
                         Например: ``[CvParam("CL", "CL:0000233", "platelet")]``
            disease:     Список CV-параметров заболеваний (например DOID).
            tissue:      Список CV-параметров тканей (например BTO).
            custom:      Список произвольных CV-параметров (любая онтология).

        Returns:
            Созданный объект Sample.
        """
        idx = len(self._samples) + 1
        s = Sample(
            index=idx,
            description=description,
            species=species or [],
            cell_type=cell_type or [],
            disease=disease or [],
            tissue=tissue or [],
            custom=custom or [],
        )
        self._samples.append(s)
        return s

    def add_assay(
        self,
        ms_run: MsRun,
        quantification_reagent: CvParam,
        sample: Optional[Sample] = None,
        quantification_mods: Optional[list[CvParam]] = None,
    ) -> Assay:
        """Добавить assay — связку MsRun с методом квантификации.

        Args:
            ms_run:                  Ранее созданный объект MsRun.
            quantification_reagent:  CV-параметр реагента/метки квантификации.
                                     Для label-free: ``CvParam("MS", "MS:1002038", "unlabeled sample")``
                                     Для iTRAQ 114: ``CvParam("PRIDE", "PRIDE:0000114", "iTRAQ reagent 114")``
                                     Для SILAC light: ``CvParam("PRIDE", "PRIDE:0000326", "SILAC light")``
            sample:                  Ссылка на Sample (необязательно).
            quantification_mods:     Список CV-параметров меток (для SILAC, нужны модификации).
                                     Каждый параметр описывает изотопную метку.

        Returns:
            Созданный объект Assay.
        """
        idx = len(self._assays) + 1
        a = Assay(
            index=idx,
            ms_run=ms_run,
            quantification_reagent=quantification_reagent,
            sample=sample,
            quantification_mods=quantification_mods or [],
        )
        self._assays.append(a)
        return a

    def add_study_variable(
        self,
        description: str,
        assays: list[Assay],
    ) -> StudyVariable:
        """Добавить study_variable — группу ассеев с одинаковым условием.

        Args:
            description: Описание условия эксперимента.
                         Например: ``"heat shock response of control"``
            assays:      Список объектов Assay, относящихся к данному условию.
                         Порядок не важен — будет записан в исходном порядке.

        Returns:
            Созданный объект StudyVariable.
        """
        idx = len(self._study_variables) + 1
        sv = StudyVariable(index=idx, description=description, assays=assays)
        self._study_variables.append(sv)
        return sv

    def set_quantification_method(self, cv: CvParam) -> None:
        """Установить метод квантификации для всего эксперимента.

        Args:
            cv: CV-параметр метода квантификации. Например:
                ``CvParam("MS", "MS:1002038", "unlabeled sample")`` для label-free,
                ``CvParam("PRIDE", "PRIDE:0000313", "iTRAQ")`` для iTRAQ,
                ``CvParam("MS", "MS:1001835", "SILAC")`` для SILAC.
        """
        self._quantification_method = cv

    def set_protein_quantification_unit(self, cv: CvParam) -> None:
        """Установить единицы квантификации белков.

        Args:
            cv: CV-параметр единицы измерения. Например:
                ``CvParam("PRIDE", "PRIDE:0000393", "Relative quantification unit")``
        """
        self._protein_quantification_unit = cv

    def add_software(self, cv: CvParam) -> None:
        """Добавить программное обеспечение, использованное в эксперименте.

        Args:
            cv: CV-параметр ПО. Например:
                ``CvParam("MS", "MS:1001583", "MaxQuant")``
                ``CvParam("MS", "MS:1000752", "TOPP software")``
        """
        self._software.append(cv)

    def add_publication(self, ref: str) -> None:
        """Добавить публикацию, связанную с экспериментом.

        Args:
            ref: Ссылка на публикацию в формате ``pubmed:XXXXXXX`` или ``doi:XX.XXXX/...``
        """
        self._publications.append(ref)

    def add_contact(
        self,
        name: str,
        affiliation: Optional[str] = None,
        email: Optional[str] = None,
    ) -> None:
        """Добавить контактное лицо.

        Args:
            name:        Полное имя контакта.
            affiliation: Аффилиация (организация/институт).
            email:       Адрес электронной почты.
        """
        self._contacts.append({"name": name, "affiliation": affiliation, "email": email})

    def add_uri(self, uri: str) -> None:
        """Добавить URI ресурса, связанного с экспериментом.

        Args:
            uri: URI, например ссылка на репозиторий PRIDE.
        """
        self._uris.append(uri)

    def add_instrument(
        self,
        name: Optional[CvParam] = None,
        source: Optional[CvParam] = None,
        analyzer: Optional[CvParam] = None,
        detector: Optional[CvParam] = None,
    ) -> None:
        """Добавить описание масс-спектрометрического прибора.

        Args:
            name:     CV-параметр модели прибора.
                      Например: ``CvParam("PRIDE", "PRIDE:0000131", "Instrument model", "Micromass Q-TOF I")``
            source:   CV-параметр источника ионизации.
                      Например: ``CvParam("PSI", "PSI:1000008", "Ionization Type", "ESI")``
            analyzer: CV-параметр анализатора.
                      Например: ``CvParam("PSI", "PSI:1000010", "Analyzer Type", "Quadrupole-TOF")``
            detector: CV-параметр детектора.
                      Например: ``CvParam("PSI", "PSI:1000026", "Detector Type", "MultiChannelPlate")``
        """
        self._instruments.append({
            "name": name,
            "source": source,
            "analyzer": analyzer,
            "detector": detector,
        })

    def add_fixed_mod(
        self,
        cv: CvParam,
        site: Optional[str] = None,
        position: Optional[str] = None,
    ) -> SearchModification:
        """Добавить фиксированную модификацию, применённую при поиске.

        Args:
            cv:       CV-параметр модификации (онтология UNIMOD).
                      Например: ``CvParam("UNIMOD", "UNIMOD:4", "Carbamidomethyl")``
            site:     Аминокислотный остаток или позиционный ключ.
                      Например: ``"C"``, ``"K"``, ``"N-term"``
            position: Позиционное ограничение. Одно из:
                      ``"Anywhere"``, ``"Any N-term"``, ``"Any C-term"``,
                      ``"Protein N-term"``, ``"Protein C-term"``

        Returns:
            Созданный объект SearchModification.
        """
        idx = len(self._fixed_mods) + 1
        mod = SearchModification(index=idx, cv=cv, site=site, position=position)
        self._fixed_mods.append(mod)
        return mod

    def add_variable_mod(
        self,
        cv: CvParam,
        site: Optional[str] = None,
        position: Optional[str] = None,
    ) -> SearchModification:
        """Добавить вариабельную модификацию, применённую при поиске.

        Args:
            cv:       CV-параметр модификации (онтология UNIMOD).
                      Например: ``CvParam("UNIMOD", "UNIMOD:35", "Oxidation")``
            site:     Аминокислотный остаток. Например: ``"M"``
            position: Позиционное ограничение. Например: ``"Anywhere"``

        Returns:
            Созданный объект SearchModification.
        """
        idx = len(self._variable_mods) + 1
        mod = SearchModification(index=idx, cv=cv, site=site, position=position)
        self._variable_mods.append(mod)
        return mod

    def add_protein_search_engine_score(self, cv: CvParam) -> SearchEngineScore:
        """Добавить метрику скора поискового движка для белков.

        Args:
            cv: CV-параметр скора. Например:
                ``CvParam("MS", "MS:1001171", "Mascot:score")``

        Returns:
            Созданный объект SearchEngineScore с автоприсвоенным индексом.
        """
        idx = len(self._protein_search_engine_scores) + 1
        s = SearchEngineScore(index=idx, cv=cv)
        self._protein_search_engine_scores.append(s)
        return s

    def add_psm_search_engine_score(self, cv: CvParam) -> SearchEngineScore:
        """Добавить метрику скора поискового движка для PSM.

        Args:
            cv: CV-параметр скора. Например:
                ``CvParam("MS", "MS:1001171", "Mascot:score")``

        Returns:
            Созданный объект SearchEngineScore с автоприсвоенным индексом.
        """
        idx = len(self._psm_search_engine_scores) + 1
        s = SearchEngineScore(index=idx, cv=cv)
        self._psm_search_engine_scores.append(s)
        return s

    # ------------------------------------------------------------------
    # Методы добавления строк данных
    # ------------------------------------------------------------------

    def add_protein(
        self,
        accession: str,
        description: Optional[str] = None,
        taxid: Optional[int] = None,
        species: Optional[str] = None,
        database: Optional[str] = None,
        database_version: Optional[str] = None,
        search_engine: Optional[CvParam] = None,
        best_search_engine_score: Optional[float] = None,
        search_engine_scores: Optional[Mapping[str, Optional[float]]] = None,
        num_psms: Optional[Mapping[str, Optional[int]]] = None,
        num_peptides_distinct: Optional[Mapping[str, Optional[int]]] = None,
        num_peptides_unique: Optional[Mapping[str, Optional[int]]] = None,
        ambiguity_members: Optional[list[str]] = None,
        modifications: Optional[list] = None,
        protein_coverage: Optional[float] = None,
        protein_abundance_assay: Optional[Mapping[str, Optional[float]]] = None,
        protein_abundance_study_variable: Optional[Mapping[str, Optional[float]]] = None,
        protein_abundance_stdev_study_variable: Optional[Mapping[str, Optional[float]]] = None,
        protein_abundance_std_error_study_variable: Optional[Mapping[str, Optional[float]]] = None,
    ) -> ProteinRow:
        """Добавить строку белка (PRT).

        Args:
            accession:           Идентификатор белка в базе данных.
                                 Например: ``"P63017"`` или ``"IPI00025512"``
            description:         Описание белка. Например: ``"Heat shock cognate 71 kDa protein"``
            taxid:               NCBI Taxonomy ID. Например: ``10090`` (мышь), ``9606`` (человек)
            species:             Название вида. Например: ``"Mus musculus"``
            database:            Название БД. Например: ``"UniProtKB"``, ``"IPI human"``
            database_version:    Версия БД. Например: ``"2013_08"``
            search_engine:       CV-параметр поискового движка.
                                 Например: ``CvParam("MS", "MS:1001207", "Mascot")``
            best_search_engine_score: Лучший скор для score[1] среди всех прогонов.
            search_engine_scores:    Dict вида ``{"ms_run[1]": 46.0, "ms_run[2]": 26.0}``
                                     для колонок ``search_engine_score[1]_ms_run[N]``.
            num_psms:            Dict вида ``{"ms_run[1]": 3, "ms_run[2]": 1}``
                                 для колонок ``num_psms_ms_run[N]``.
            num_peptides_distinct: Dict вида ``{"ms_run[1]": 2}`` для ``num_peptides_distinct_ms_run[N]``.
            num_peptides_unique:   Dict вида ``{"ms_run[1]": 2}`` для ``num_peptides_unique_ms_run[N]``.
            ambiguity_members:   Список аккессионов белков одной группы неоднозначности.
                                 Например: ``["Q340U4", "Q5K0U2"]``
            modifications:       Список объектов Modification найденных для белка.
                                 Например: ``[Modification(12, "UNIMOD:35")]``
            protein_coverage:    Доля покрытия последовательности (0.0–1.0).
            protein_abundance_assay: Dict ``{"assay[1]": 17.3, "assay[2]": 45.4, ...}``
            protein_abundance_study_variable: Dict ``{"study_variable[1]": 17.5, ...}``
            protein_abundance_stdev_study_variable: Dict ``{"study_variable[1]": 1.9, ...}``
            protein_abundance_std_error_study_variable: Dict ``{"study_variable[1]": 1.1, ...}``

        Returns:
            Добавленный объект ProteinRow.
        """
        row = ProteinRow(
            accession=accession,
            description=description,
            taxid=taxid,
            species=species,
            database=database,
            database_version=database_version,
            search_engine=search_engine,
            best_search_engine_score=best_search_engine_score,
            search_engine_scores=search_engine_scores or {},
            num_psms=num_psms or {},
            num_peptides_distinct=num_peptides_distinct or {},
            num_peptides_unique=num_peptides_unique or {},
            ambiguity_members=ambiguity_members or [],
            modifications=modifications or [],
            protein_coverage=protein_coverage,
            protein_abundance_assay=protein_abundance_assay or {},
            protein_abundance_study_variable=protein_abundance_study_variable or {},
            protein_abundance_stdev_study_variable=protein_abundance_stdev_study_variable or {},
            protein_abundance_std_error_study_variable=protein_abundance_std_error_study_variable or {},
        )
        self._proteins.append(row)
        return row

    def add_psm(
        self,
        sequence: str,
        psm_id: int,
        accession: str,
        unique: Optional[int] = None,
        database: Optional[str] = None,
        database_version: Optional[str] = None,
        search_engine: Optional[CvParam] = None,
        search_engine_score: Optional[float] = None,
        modifications: Optional[list] = None,
        spectra_ref: Optional[str] = None,
        retention_time: Optional[float] = None,
        charge: Optional[int] = None,
        exp_mass_to_charge: Optional[float] = None,
        calc_mass_to_charge: Optional[float] = None,
        pre: Optional[str] = None,
        post: Optional[str] = None,
        start: Optional[int] = None,
        end: Optional[int] = None,
    ) -> PsmRow:
        """Добавить строку PSM (Peptide-Spectrum Match).

        Args:
            sequence:           Аминокислотная последовательность пептида.
                                Например: ``"QTQTFTTYSDNQPGVL"``
            psm_id:             Числовой идентификатор PSM, уникальный в файле.
            accession:          Идентификатор белка, которому принадлежит пептид.
            unique:             1 если пептид уникален для этого белка, 0 если нет.
            database:           Название базы данных. Например: ``"UniProtKB"``
            database_version:   Версия БД. Например: ``"2013_08"``
            search_engine:      CV-параметр поискового движка.
            search_engine_score: Скор search_engine_score[1] для данного PSM.
            modifications:      Список объектов Modification.
                                Например: ``[Modification(0, "UNIMOD:214"), Modification(12, "UNIMOD:35")]``
            spectra_ref:        Ссылка на спектр.
                                Формат: ``"ms_run[N]:scan=X"`` или ``"ms_run[N]:spectrum=X"``
                                Например: ``"ms_run[1]:scan=1296"``
            retention_time:     Время удержания в секундах. Например: ``1336.62``
            charge:             Заряд иона-предшественника. Например: ``3``
            exp_mass_to_charge: Экспериментальное значение m/z. Например: ``600.6218923``
            calc_mass_to_charge: Теоретическое значение m/z. Например: ``600.6197``
            pre:                Аминокислота перед N-концом пептида (``"-"`` для N-терминальных).
            post:               Аминокислота после C-конца пептида (``"-"`` для C-терминальных).
            start:              Позиция первого остатка в белке (1-based).
            end:                Позиция последнего остатка в белке (1-based).

        Returns:
            Добавленный объект PsmRow.
        """
        row = PsmRow(
            sequence=sequence,
            psm_id=psm_id,
            accession=accession,
            unique=unique,
            database=database,
            database_version=database_version,
            search_engine=search_engine,
            search_engine_score=search_engine_score,
            modifications=modifications or [],
            spectra_ref=spectra_ref,
            retention_time=retention_time,
            charge=charge,
            exp_mass_to_charge=exp_mass_to_charge,
            calc_mass_to_charge=calc_mass_to_charge,
            pre=pre,
            post=post,
            start=start,
            end=end,
        )
        self._psms.append(row)
        return row

    # ------------------------------------------------------------------
    # Загрузка из pandas DataFrame
    # ------------------------------------------------------------------

    def add_proteins_from_dataframe(self, df: "pd.DataFrame") -> None:
        """Добавить строки белков из pandas DataFrame.

        Требует установленного pandas (``pip install pandas``).
        Если pandas не установлен, выбрасывает ImportError.

        Ожидаемые колонки DataFrame (все необязательны, кроме ``accession``):

        Обязательные:
            accession (str):           Идентификатор белка.

        Необязательные строковые:
            description (str):         Описание белка.
            species (str):             Название вида.
            database (str):            Название БД.
            database_version (str):    Версия БД.

        Необязательные числовые:
            taxid (int):               NCBI Taxonomy ID.
            best_search_engine_score (float): Лучший скор.
            protein_coverage (float):  Покрытие белка (0.0–1.0).

        Динамические колонки квантификации (значения float или NaN):
            protein_abundance_assay[N]:                    Обилие для assay[N].
            protein_abundance_study_variable[N]:           Обилие для study_variable[N].
            protein_abundance_stdev_study_variable[N]:     Стандартное отклонение.
            protein_abundance_std_error_study_variable[N]: Стандартная ошибка.

        Динамические колонки скоров (значения float или NaN):
            search_engine_score[1]_ms_run[N]: Скор для прогона N.
            num_psms_ms_run[N]:               Число PSM в прогоне N.
            num_peptides_distinct_ms_run[N]:  Уникальных пептидов в прогоне N.
            num_peptides_unique_ms_run[N]:    Уникальных (не разделённых) пептидов.

        Колонки объектов (передаются как есть, если тип не str/float/int):
            search_engine (CvParam или str):    Поисковый движок.
            modifications (list[Modification]): Список модификаций.
            ambiguity_members (list[str]):       Группа неоднозначности.

        Значения NaN и None преобразуются в Python None (→ "null" в файле).

        Args:
            df: pandas DataFrame с данными белков. Одна строка = один белок.

        Raises:
            ImportError: Если pandas не установлен.
            KeyError:    Если колонка ``accession`` отсутствует.
        """
        try:
            import pandas as _pd
        except ImportError as e:
            raise ImportError(
                "pandas не установлен. Установите его: pip install pandas"
            ) from e

        import math

        def _val(v: object) -> object:
            """Преобразовать NaN/None → None."""
            if v is None:
                return None
            try:
                if math.isnan(float(v)):  # type: ignore[arg-type]
                    return None
            except (TypeError, ValueError):
                pass
            return v

        _abund_assay_prefix = "protein_abundance_assay["
        _abund_sv_prefix = "protein_abundance_study_variable["
        _stdev_sv_prefix = "protein_abundance_stdev_study_variable["
        _stderr_sv_prefix = "protein_abundance_std_error_study_variable["
        _score_prefix = "search_engine_score[1]_ms_run["
        _npsm_prefix = "num_psms_ms_run["
        _ndist_prefix = "num_peptides_distinct_ms_run["
        _nuniq_prefix = "num_peptides_unique_ms_run["

        for _, row in df.iterrows():

            def _get(col: str, default: object = None) -> object:
                v = row.get(col, default)
                return _val(v)

            # Собираем динамические словари
            def _collect(prefix: str) -> dict:
                result = {}
                for col in df.columns:
                    if col.startswith(prefix) and col.endswith("]"):
                        key = col[len(prefix) - len("["):].rstrip("]")
                        # восстановим полный ключ: prefix без последней скобки + [N]
                        # например "assay[1]" или "ms_run[1]"
                        full_key = col[len(prefix):].rstrip("]")
                        # Формируем ключ-ссылку
                        if prefix == _abund_assay_prefix:
                            ref_key = f"assay[{full_key}]"
                        elif prefix in (_abund_sv_prefix, _stdev_sv_prefix, _stderr_sv_prefix):
                            ref_key = f"study_variable[{full_key}]"
                        elif prefix == _score_prefix:
                            ref_key = f"ms_run[{full_key}]"
                        elif prefix in (_npsm_prefix, _ndist_prefix, _nuniq_prefix):
                            ref_key = f"ms_run[{full_key}]"
                        else:
                            ref_key = full_key
                        result[ref_key] = _val(row[col])
                return result

            # search_engine
            se_raw = _get("search_engine")
            search_engine = se_raw if isinstance(se_raw, CvParam) else None

            # modifications
            mods_raw = _get("modifications")
            mods = mods_raw if isinstance(mods_raw, list) else []

            # ambiguity_members
            amb_raw = _get("ambiguity_members")
            if isinstance(amb_raw, list):
                amb = amb_raw
            elif amb_raw is not None:
                amb = [str(amb_raw)]
            else:
                amb = []

            self.add_protein(
                accession=str(row["accession"]),
                description=_get("description"),  # type: ignore[arg-type]
                taxid=int(_get("taxid")) if _get("taxid") is not None else None,  # type: ignore[arg-type]
                species=_get("species"),  # type: ignore[arg-type]
                database=_get("database"),  # type: ignore[arg-type]
                database_version=_get("database_version"),  # type: ignore[arg-type]
                search_engine=search_engine,
                best_search_engine_score=_get("best_search_engine_score"),  # type: ignore[arg-type]
                search_engine_scores=_collect(_score_prefix),
                num_psms=_collect(_npsm_prefix),
                num_peptides_distinct=_collect(_ndist_prefix),
                num_peptides_unique=_collect(_nuniq_prefix),
                ambiguity_members=amb,
                modifications=mods,
                protein_coverage=_get("protein_coverage"),  # type: ignore[arg-type]
                protein_abundance_assay=_collect(_abund_assay_prefix),
                protein_abundance_study_variable=_collect(_abund_sv_prefix),
                protein_abundance_stdev_study_variable=_collect(_stdev_sv_prefix),
                protein_abundance_std_error_study_variable=_collect(_stderr_sv_prefix),
            )

    def add_psms_from_dataframe(self, df: "pd.DataFrame") -> None:
        """Добавить строки PSM из pandas DataFrame.

        Требует установленного pandas (``pip install pandas``).

        Ожидаемые колонки DataFrame:

        Обязательные:
            sequence (str):   Аминокислотная последовательность пептида.
            psm_id (int):     Уникальный идентификатор PSM.
            accession (str):  Идентификатор белка.

        Необязательные:
            unique (int):               1 или 0.
            database (str):             Название БД.
            database_version (str):     Версия БД.
            search_engine_score (float): Скор.
            spectra_ref (str):          Ссылка на спектр.
            retention_time (float):     Время удержания.
            charge (int):               Заряд.
            exp_mass_to_charge (float): Экспериментальное m/z.
            calc_mass_to_charge (float): Теоретическое m/z.
            pre (str):                  Аминокислота до N-конца.
            post (str):                 Аминокислота после C-конца.
            start (int):                Начало в белке (1-based).
            end (int):                  Конец в белке (1-based).

        Колонки объектов:
            search_engine (CvParam):       Поисковый движок.
            modifications (list[Modification]): Список модификаций.

        Значения NaN/None → None → "null" в файле.

        Args:
            df: pandas DataFrame с данными PSM. Одна строка = один PSM.

        Raises:
            ImportError: Если pandas не установлен.
            KeyError:    Если отсутствует ``sequence``, ``psm_id`` или ``accession``.
        """
        try:
            import pandas as _pd
        except ImportError as e:
            raise ImportError(
                "pandas не установлен. Установите его: pip install pandas"
            ) from e

        import math

        def _val(v: object) -> object:
            if v is None:
                return None
            try:
                if math.isnan(float(v)):  # type: ignore[arg-type]
                    return None
            except (TypeError, ValueError):
                pass
            return v

        for _, row in df.iterrows():

            def _get(col: str, default: object = None) -> object:
                v = row.get(col, default)
                return _val(v)

            se_raw = _get("search_engine")
            search_engine = se_raw if isinstance(se_raw, CvParam) else None

            mods_raw = _get("modifications")
            mods = mods_raw if isinstance(mods_raw, list) else []

            self.add_psm(
                sequence=str(row["sequence"]),
                psm_id=int(row["psm_id"]),
                accession=str(row["accession"]),
                unique=int(_get("unique")) if _get("unique") is not None else None,  # type: ignore[arg-type]
                database=_get("database"),  # type: ignore[arg-type]
                database_version=_get("database_version"),  # type: ignore[arg-type]
                search_engine=search_engine,
                search_engine_score=_get("search_engine_score"),  # type: ignore[arg-type]
                modifications=mods,
                spectra_ref=_get("spectra_ref"),  # type: ignore[arg-type]
                retention_time=_get("retention_time"),  # type: ignore[arg-type]
                charge=int(_get("charge")) if _get("charge") is not None else None,  # type: ignore[arg-type]
                exp_mass_to_charge=_get("exp_mass_to_charge"),  # type: ignore[arg-type]
                calc_mass_to_charge=_get("calc_mass_to_charge"),  # type: ignore[arg-type]
                pre=_get("pre"),  # type: ignore[arg-type]
                post=_get("post"),  # type: ignore[arg-type]
                start=int(_get("start")) if _get("start") is not None else None,  # type: ignore[arg-type]
                end=int(_get("end")) if _get("end") is not None else None,  # type: ignore[arg-type]
            )

    # ------------------------------------------------------------------
    # Рендеринг
    # ------------------------------------------------------------------

    def _render_metadata(self) -> list[str]:
        """Сформировать блок MTD."""
        lines: list[str] = []

        def mtd(key: str, value: str) -> None:
            lines.append(_TAB.join(["MTD", key, value]))

        mtd("mzTab-version", self.version)
        mtd("mzTab-mode", self.mode)
        mtd("mzTab-type", self.type_)

        if self.mztab_id is not None:
            mtd("mzTab-ID", self.mztab_id)
        if self.title is not None:
            mtd("title", self.title)
        if self.description is not None:
            mtd("description", self.description)

        for i, instr in enumerate(self._instruments, 1):
            if instr["name"]:
                mtd(f"instrument[{i}]-name", str(instr["name"]))
            if instr["source"]:
                mtd(f"instrument[{i}]-source", str(instr["source"]))
            if instr["analyzer"]:
                mtd(f"instrument[{i}]-analyzer[1]", str(instr["analyzer"]))
            if instr["detector"]:
                mtd(f"instrument[{i}]-detector", str(instr["detector"]))

        for s in self._protein_search_engine_scores:
            mtd(f"protein_search_engine_score[{s.index}]", str(s.cv))

        for s in self._psm_search_engine_scores:
            mtd(f"psm_search_engine_score[{s.index}]", str(s.cv))

        for i, sw in enumerate(self._software, 1):
            mtd(f"software[{i}]", str(sw))

        for i, pub in enumerate(self._publications, 1):
            mtd(f"publication[{i}]", pub)

        for i, c in enumerate(self._contacts, 1):
            if c["name"]:
                mtd(f"contact[{i}]-name", c["name"])
            if c["affiliation"]:
                mtd(f"contact[{i}]-affiliation", c["affiliation"])
            if c["email"]:
                mtd(f"contact[{i}]-email", c["email"])

        for i, uri in enumerate(self._uris, 1):
            mtd(f"uri[{i}]", uri)

        for m in self._fixed_mods:
            mtd(f"fixed_mod[{m.index}]", str(m.cv))
            if m.site:
                mtd(f"fixed_mod[{m.index}]-site", m.site)
            if m.position:
                mtd(f"fixed_mod[{m.index}]-position", m.position)

        for m in self._variable_mods:
            mtd(f"variable_mod[{m.index}]", str(m.cv))
            if m.site:
                mtd(f"variable_mod[{m.index}]-site", m.site)
            if m.position:
                mtd(f"variable_mod[{m.index}]-position", m.position)

        if self._quantification_method:
            mtd("quantification_method", str(self._quantification_method))

        if self._protein_quantification_unit:
            mtd("protein-quantification_unit", str(self._protein_quantification_unit))

        for run in self._ms_runs:
            if run.format:
                mtd(f"ms_run[{run.index}]-format", str(run.format))
            mtd(f"ms_run[{run.index}]-location", run.location)
            if run.id_format:
                mtd(f"ms_run[{run.index}]-id_format", str(run.id_format))

        for sample in self._samples:
            for j, sp in enumerate(sample.species, 1):
                mtd(f"sample[{sample.index}]-species[{j}]", str(sp))
            for j, ct in enumerate(sample.cell_type, 1):
                mtd(f"sample[{sample.index}]-cell_type[{j}]", str(ct))
            for j, d in enumerate(sample.disease, 1):
                mtd(f"sample[{sample.index}]-disease[{j}]", str(d))
            for j, t in enumerate(sample.tissue, 1):
                mtd(f"sample[{sample.index}]-tissue[{j}]", str(t))
            if sample.description:
                mtd(f"sample[{sample.index}]-description", sample.description)
            for j, cu in enumerate(sample.custom, 1):
                mtd(f"sample[{sample.index}]-custom[{j}]", str(cu))

        for assay in self._assays:
            if assay.sample:
                mtd(f"assay[{assay.index}]-sample_ref", assay.sample.ref)
            mtd(f"assay[{assay.index}]-quantification_reagent", str(assay.quantification_reagent))
            for j, qm in enumerate(assay.quantification_mods, 1):
                mtd(f"assay[{assay.index}]-quantification_mod[{j}]", str(qm))
            mtd(f"assay[{assay.index}]-ms_run_ref", assay.ms_run.ref)

        for sv in self._study_variables:
            assay_refs = ",".join(a.ref for a in sv.assays)
            mtd(f"study_variable[{sv.index}]-assay_refs", assay_refs)
            mtd(f"study_variable[{sv.index}]-description", sv.description)

        return lines

    def _build_prt_header(self) -> list[str]:
        """Собрать заголовок PRH."""
        cols = [
            "accession", "description", "taxid", "species",
            "database", "database_version", "search_engine",
        ]
        for s in self._protein_search_engine_scores:
            cols.append(f"best_search_engine_score[{s.index}]")
        for s in self._protein_search_engine_scores:
            for run in self._ms_runs:
                cols.append(f"search_engine_score[{s.index}]_ms_run[{run.index}]")
        for run in self._ms_runs:
            cols.append(f"num_psms_ms_run[{run.index}]")
        for run in self._ms_runs:
            cols.append(f"num_peptides_distinct_ms_run[{run.index}]")
        for run in self._ms_runs:
            cols.append(f"num_peptides_unique_ms_run[{run.index}]")
        cols += ["ambiguity_members", "modifications", "protein_coverage"]
        for assay in self._assays:
            cols.append(f"protein_abundance_assay[{assay.index}]")
        for sv in self._study_variables:
            cols.append(f"protein_abundance_study_variable[{sv.index}]")
            cols.append(f"protein_abundance_stdev_study_variable[{sv.index}]")
            cols.append(f"protein_abundance_std_error_study_variable[{sv.index}]")
        return cols

    def _render_prt_row(self, row: ProteinRow, cols: list[str]) -> str:
        """Сформировать строку PRT."""
        cells: list[str] = []
        for col in cols:
            if col == "accession":
                cells.append(row.accession)
            elif col == "description":
                cells.append(_fmt(row.description))
            elif col == "taxid":
                cells.append(_fmt(row.taxid))
            elif col == "species":
                cells.append(_fmt(row.species))
            elif col == "database":
                cells.append(_fmt(row.database))
            elif col == "database_version":
                cells.append(_fmt(row.database_version))
            elif col == "search_engine":
                cells.append(_cv_or_null(row.search_engine))
            elif col.startswith("best_search_engine_score["):
                cells.append(_fmt(row.best_search_engine_score))
            elif col.startswith("search_engine_score[") and "_ms_run[" in col:
                run_ref = "ms_run[" + col.split("_ms_run[")[1]
                cells.append(_fmt(row.search_engine_scores.get(run_ref)))
            elif col.startswith("num_psms_ms_run["):
                run_ref = "ms_run[" + col.split("num_psms_ms_run[")[1]
                cells.append(_fmt(row.num_psms.get(run_ref)))
            elif col.startswith("num_peptides_distinct_ms_run["):
                run_ref = "ms_run[" + col.split("num_peptides_distinct_ms_run[")[1]
                cells.append(_fmt(row.num_peptides_distinct.get(run_ref)))
            elif col.startswith("num_peptides_unique_ms_run["):
                run_ref = "ms_run[" + col.split("num_peptides_unique_ms_run[")[1]
                cells.append(_fmt(row.num_peptides_unique.get(run_ref)))
            elif col == "ambiguity_members":
                # Пустой список → accession самого белка (self-reference).
                # Значение "null" формально допустимо по спецификации, но
                # валидатор LIFS его отвергает. Self-reference — общепринятая
                # практика: белок является единственным членом своей группы.
                cells.append(",".join(row.ambiguity_members) if row.ambiguity_members else row.accession)
            elif col == "modifications":
                cells.append(_mods_str(row.modifications))
            elif col == "protein_coverage":
                cells.append(_fmt(row.protein_coverage))
            elif col.startswith("protein_abundance_assay["):
                key = "assay[" + col.split("protein_abundance_assay[")[1]
                cells.append(_fmt(row.protein_abundance_assay.get(key)))
            elif col.startswith("protein_abundance_stdev_study_variable["):
                key = "study_variable[" + col.split("protein_abundance_stdev_study_variable[")[1]
                cells.append(_fmt(row.protein_abundance_stdev_study_variable.get(key)))
            elif col.startswith("protein_abundance_std_error_study_variable["):
                key = "study_variable[" + col.split("protein_abundance_std_error_study_variable[")[1]
                cells.append(_fmt(row.protein_abundance_std_error_study_variable.get(key)))
            elif col.startswith("protein_abundance_study_variable["):
                key = "study_variable[" + col.split("protein_abundance_study_variable[")[1]
                cells.append(_fmt(row.protein_abundance_study_variable.get(key)))
            else:
                cells.append(_NULL)
        return _TAB.join(["PRT"] + cells)

    def _build_psm_header(self) -> list[str]:
        """Собрать заголовок PSH."""
        cols = [
            "sequence", "PSM_ID", "accession", "unique",
            "database", "database_version", "search_engine",
        ]
        for s in self._psm_search_engine_scores:
            cols.append(f"search_engine_score[{s.index}]")
        cols += [
            "modifications", "spectra_ref", "retention_time",
            "charge", "exp_mass_to_charge", "calc_mass_to_charge",
            "pre", "post", "start", "end",
        ]
        return cols

    def _render_psm_row(self, row: PsmRow, cols: list[str]) -> str:
        """Сформировать строку PSM."""
        cells: list[str] = []
        for col in cols:
            if col == "sequence":
                cells.append(row.sequence)
            elif col == "PSM_ID":
                cells.append(str(row.psm_id))
            elif col == "accession":
                cells.append(row.accession)
            elif col == "unique":
                cells.append(_fmt(row.unique))
            elif col == "database":
                cells.append(_fmt(row.database))
            elif col == "database_version":
                cells.append(_fmt(row.database_version))
            elif col == "search_engine":
                cells.append(_cv_or_null(row.search_engine))
            elif col.startswith("search_engine_score["):
                cells.append(_fmt(row.search_engine_score))
            elif col == "modifications":
                cells.append(_mods_str(row.modifications))
            elif col == "spectra_ref":
                cells.append(_fmt(row.spectra_ref))
            elif col == "retention_time":
                cells.append(_fmt(row.retention_time))
            elif col == "charge":
                cells.append(_fmt(row.charge))
            elif col == "exp_mass_to_charge":
                cells.append(_fmt(row.exp_mass_to_charge))
            elif col == "calc_mass_to_charge":
                cells.append(_fmt(row.calc_mass_to_charge))
            elif col == "pre":
                cells.append(_fmt(row.pre))
            elif col == "post":
                cells.append(_fmt(row.post))
            elif col == "start":
                cells.append(_fmt(row.start))
            elif col == "end":
                cells.append(_fmt(row.end))
            else:
                cells.append(_NULL)
        return _TAB.join(["PSM"] + cells)

    def to_string(self) -> str:
        """Сформировать полный mzTab-документ в виде строки.

        Секции выводятся в стандартном порядке:
        1. MTD (метаданные)
        2. PRH + PRT (белки), если есть данные
        3. PSH + PSM (пептид-спектр матчи), если есть данные

        Returns:
            Строка в формате mzTab 1.0 с разделителями табуляции.
        """
        parts: list[str] = []

        # Метаданные
        for line in self._render_metadata():
            parts.append(line)

        # Секция белков
        if self._proteins:
            parts.append("")
            prt_cols = self._build_prt_header()
            parts.append(_TAB.join(["PRH"] + prt_cols))
            for row in self._proteins:
                parts.append(self._render_prt_row(row, prt_cols))

        # Секция PSM
        if self._psms:
            parts.append("")
            psm_cols = self._build_psm_header()
            parts.append(_TAB.join(["PSH"] + psm_cols))
            for row in self._psms:
                parts.append(self._render_psm_row(row, psm_cols))

        return "\n".join(parts) + "\n"

    def to_file(self, path: str | os.PathLike) -> None:
        """Записать mzTab-документ в файл.

        Args:
            path: Путь к выходному файлу. Файл будет создан или перезаписан.
                  Кодировка: UTF-8.

        Raises:
            OSError: При ошибке записи файла (нет прав, недостаточно места и т.п.).
        """
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.to_string())
