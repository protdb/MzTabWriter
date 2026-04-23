# mztabwriter

Минималистичная Python-библиотека для записи **mzTab 1.0** протеомных файлов.

[Спецификация mzTab 1.0 (Proteomics Release)](https://github.com/HUPO-PSI/mzTab/tree/master/specification_document-releases/1_0-Proteomics-Release) · [Примеры файлов](https://github.com/HUPO-PSI/mzTab/tree/master/examples/1_0-Proteomics-Release) · [English README](README.md)

---

## Возможности

- Генерация файлов mzTab 1.0 (протеомный режим)
- Нет обязательных зависимостей — только стандартная библиотека Python 3.10+
- Поддержка режимов `Complete` и `Summary`
- Поддержка типов `Quantification` и `Identification`
- Эксперименты label-free, iTRAQ и SILAC
- Полное покрытие метаданных: приборы, контакты, публикации, образцы, URI
- Опциональная интеграция с **pandas** для массовой загрузки из DataFrame
- Методы вывода `to_string()` и `to_file()`

---

## Установка

```bash
pip install mztabwriter
```

С поддержкой pandas:

```bash
pip install mztabwriter[pandas]
```

---

## Структура файла mzTab 1.0 (протеомика)

Файл mzTab состоит из строк с разделителями-табуляциями. Тип строки определяется первым полем:

| Префикс | Секция | Описание |
|---------|--------|----------|
| `MTD` | Метаданные | Описание эксперимента, приборы, ПО, ms_run, assay, модификации |
| `PRH` | Заголовок белков | Названия колонок таблицы белков |
| `PRT` | Белки | Одна строка на идентифицированный белок |
| `PSH` | Заголовок PSM | Названия колонок таблицы PSM |
| `PSM` | PSM | Одна строка на пептид-спектр матч |
| `COM` | Комментарий | Игнорируется парсерами, читаемые заметки |

### MTD — Метаданные (обязательны)

Ключевые поля:

| Ключ | Описание | Пример |
|------|----------|--------|
| `mzTab-version` | Версия формата | `1.0.0` |
| `mzTab-mode` | `Complete` или `Summary` | `Complete` |
| `mzTab-type` | `Quantification` или `Identification` | `Quantification` |
| `description` | Описание эксперимента | |
| `ms_run[N]-location` | URI файла с сырыми данными | `file:///data/run1.mzML` |
| `assay[N]-quantification_reagent` | CV-параметр метки/реагента | `[MS, MS:1002038, unlabeled sample, ]` |
| `assay[N]-ms_run_ref` | Какой ms_run использует assay | `ms_run[1]` |
| `study_variable[N]-assay_refs` | Ассеи, объединённые в условие | `assay[1],assay[2]` |
| `study_variable[N]-description` | Описание условия | `контроль тепловой шок` |
| `fixed_mod[N]` | Фиксированная модификация поиска (UNIMOD) | `[UNIMOD, UNIMOD:4, Carbamidomethyl, ]` |
| `variable_mod[N]` | Вариабельная модификация поиска | `[UNIMOD, UNIMOD:35, Oxidation, ]` |
| `protein_search_engine_score[N]` | Тип скора для белков | `[MS, MS:1001171, Mascot:score, ]` |
| `psm_search_engine_score[N]` | Тип скора для PSM | `[MS, MS:1001171, Mascot:score, ]` |
| `quantification_method` | Стратегия квантификации | `[MS, MS:1001835, SILAC, ]` |

Опциональные:

| Ключ | Описание |
|------|----------|
| `title` | Заголовок эксперимента |
| `mzTab-ID` | Идентификатор в репозитории |
| `instrument[N]-name/source/analyzer/detector` | Описание прибора |
| `software[N]` | ПО для анализа |
| `publication[N]` | `pubmed:XXXXXXX` или `doi:...` |
| `contact[N]-name/affiliation/email` | Контактное лицо |
| `uri[N]` | Ссылка на репозиторий данных |
| `sample[N]-species/cell_type/disease/tissue` | Описание образца |

### PRT — Строки белков

| Колонка | Тип | Описание |
|---------|-----|----------|
| `accession` | str | Идентификатор в БД (например `P63017`) |
| `description` | str\|null | Описание белка |
| `taxid` | int\|null | NCBI Taxonomy ID |
| `species` | str\|null | Название вида |
| `database` | str\|null | Название БД (например `UniProtKB`) |
| `database_version` | str\|null | Версия БД |
| `search_engine` | CvParam\|null | Поисковый движок |
| `best_search_engine_score[1]` | float\|null | Лучший скор по всем прогонам |
| `search_engine_score[1]_ms_run[N]` | float\|null | Скор по конкретному прогону |
| `num_psms_ms_run[N]` | int\|null | Число PSM в прогоне |
| `num_peptides_distinct_ms_run[N]` | int\|null | Различных пептидов в прогоне |
| `num_peptides_unique_ms_run[N]` | int\|null | Уникальных пептидов в прогоне |
| `ambiguity_members` | str\|null | Аккессионы группы неоднозначности через запятую |
| `modifications` | str\|null | Найденные модификации (например `12-UNIMOD:35`) |
| `protein_coverage` | float\|null | Доля покрытия последовательности (0.0–1.0) |
| `protein_abundance_assay[N]` | float\|null | Обилие на assay |
| `protein_abundance_study_variable[N]` | float\|null | Среднее обилие на условие |
| `protein_abundance_stdev_study_variable[N]` | float\|null | Стандартное отклонение |
| `protein_abundance_std_error_study_variable[N]` | float\|null | Стандартная ошибка |

### PSM — Пептид-спектр матчи

| Колонка | Тип | Описание |
|---------|-----|----------|
| `sequence` | str | Аминокислотная последовательность пептида |
| `PSM_ID` | int | Уникальный идентификатор PSM в файле |
| `accession` | str | Аккессион белка |
| `unique` | 0\|1\|null | 1 если пептид уникален для этого белка |
| `database` | str\|null | Название БД |
| `database_version` | str\|null | Версия БД |
| `search_engine` | CvParam\|null | Поисковый движок |
| `search_engine_score[1]` | float\|null | Скор |
| `modifications` | str\|null | Модификации (например `0-UNIMOD:214, 9-UNIMOD:4`) |
| `spectra_ref` | str\|null | Ссылка на спектр: `ms_run[1]:scan=1296` |
| `retention_time` | float\|null | Время удержания в секундах |
| `charge` | int\|null | Заряд иона-предшественника |
| `exp_mass_to_charge` | float\|null | Экспериментальное m/z |
| `calc_mass_to_charge` | float\|null | Теоретическое m/z |
| `pre` | str\|null | Аминокислота перед N-концом пептида (`-` = N-конец белка) |
| `post` | str\|null | Аминокислота после C-конца пептида |
| `start` | int\|null | Начало в белке (1-based) |
| `end` | int\|null | Конец в белке (1-based) |

---

## Справочник API

### `CvParam(cv_label, accession, name, value="")`

Параметр контролируемого словаря (CV parameter) — базовая единица аннотации в mzTab.

```python
from mztabwriter import CvParam

CvParam("MS", "MS:1001207", "Mascot")
# → [MS, MS:1001207, Mascot, ]

CvParam("UNIMOD", "UNIMOD:4", "Carbamidomethyl")
# → [UNIMOD, UNIMOD:4, Carbamidomethyl, ]

CvParam("PRIDE", "PRIDE:0000131", "Instrument model", "Micromass Q-TOF I")
# → [PRIDE, PRIDE:0000131, Instrument model, Micromass Q-TOF I]
```

### `Modification(position, cv_accession)`

Модификация пептида или белка в конкретной позиции.

```python
from mztabwriter import Modification

Modification(0, "UNIMOD:214")    # → 0-UNIMOD:214
Modification(12, "UNIMOD:35")   # → 12-UNIMOD:35
Modification(None, "UNIMOD:4")  # → -UNIMOD:4
```

### `MzTabDocument(mode, type_, version, title, description, mztab_id)`

Главный класс документа.

| Параметр | Тип | Умолч. | Описание |
|----------|-----|--------|----------|
| `mode` | `"Complete"` \| `"Summary"` | `"Complete"` | Режим файла |
| `type_` | `"Quantification"` \| `"Identification"` | `"Quantification"` | Тип данных |
| `version` | str | `"1.0.0"` | Версия формата mzTab |
| `title` | str \| None | `None` | Заголовок эксперимента |
| `description` | str \| None | `None` | Описание эксперимента |
| `mztab_id` | str \| None | `None` | ID в репозитории |

#### Методы добавления метаданных

| Метод | Возврат | Описание |
|-------|---------|----------|
| `add_ms_run(location, format=None, id_format=None)` | `MsRun` | Добавить ссылку на файл сырых данных |
| `add_sample(description, species, cell_type, disease, tissue, custom)` | `Sample` | Добавить описание образца |
| `add_assay(ms_run, quantification_reagent, sample=None, quantification_mods=None)` | `Assay` | Добавить assay (прогон + метка) |
| `add_study_variable(description, assays)` | `StudyVariable` | Объединить ассеи в условие |
| `set_quantification_method(cv)` | `None` | Метод квантификации всего эксперимента |
| `set_protein_quantification_unit(cv)` | `None` | Единица измерения обилия |
| `add_software(cv)` | `None` | Добавить ПО для анализа |
| `add_publication(ref)` | `None` | Добавить `pubmed:XXXXXXX` или `doi:...` |
| `add_contact(name, affiliation=None, email=None)` | `None` | Добавить контактное лицо |
| `add_uri(uri)` | `None` | Добавить URI репозитория данных |
| `add_instrument(name, source, analyzer, detector)` | `None` | Описание масс-спектрометра |
| `add_fixed_mod(cv, site=None, position=None)` | `SearchModification` | Фиксированная модификация поиска |
| `add_variable_mod(cv, site=None, position=None)` | `SearchModification` | Вариабельная модификация поиска |
| `add_protein_search_engine_score(cv)` | `SearchEngineScore` | Зарегистрировать тип скора белков |
| `add_psm_search_engine_score(cv)` | `SearchEngineScore` | Зарегистрировать тип скора PSM |

#### Методы добавления данных

| Метод | Возврат | Описание |
|-------|---------|----------|
| `add_protein(accession, ...)` | `ProteinRow` | Добавить строку белка |
| `add_psm(sequence, psm_id, accession, ...)` | `PsmRow` | Добавить строку PSM |
| `add_proteins_from_dataframe(df)` | `None` | Массовая загрузка белков из pandas DataFrame |
| `add_psms_from_dataframe(df)` | `None` | Массовая загрузка PSM из pandas DataFrame |

#### Методы вывода

| Метод | Возврат | Описание |
|-------|---------|----------|
| `to_string()` | `str` | Вернуть полный mzTab-документ строкой |
| `to_file(path)` | `None` | Записать документ в файл (кодировка UTF-8) |

---

## Примеры

### Label-free квантификация (2 условия × 3 репликата)

```python
from mztabwriter import MzTabDocument, CvParam, Modification

doc = MzTabDocument(
    mode="Complete",
    type_="Quantification",
    title="LFQ эксперимент тепловой шок",
    description="Label-free квантификация белков теплового шока, 2 условия",
)

# Файлы сырых данных
r1 = doc.add_ms_run("file:///data/ctrl_rep1.mzML")
r2 = doc.add_ms_run("file:///data/ctrl_rep2.mzML")
r3 = doc.add_ms_run("file:///data/ctrl_rep3.mzML")
r4 = doc.add_ms_run("file:///data/treat_rep1.mzML")
r5 = doc.add_ms_run("file:///data/treat_rep2.mzML")
r6 = doc.add_ms_run("file:///data/treat_rep3.mzML")

reagent = CvParam("MS", "MS:1002038", "unlabeled sample")
a1 = doc.add_assay(r1, reagent)
a2 = doc.add_assay(r2, reagent)
a3 = doc.add_assay(r3, reagent)
a4 = doc.add_assay(r4, reagent)
a5 = doc.add_assay(r5, reagent)
a6 = doc.add_assay(r6, reagent)

doc.add_study_variable("control", [a1, a2, a3])
doc.add_study_variable("heat shock treatment", [a4, a5, a6])

# Скоры и модификации
doc.add_protein_search_engine_score(CvParam("MS", "MS:1001171", "Mascot:score"))
doc.add_psm_search_engine_score(CvParam("MS", "MS:1001171", "Mascot:score"))
doc.add_fixed_mod(CvParam("UNIMOD", "UNIMOD:4", "Carbamidomethyl"), site="C", position="Anywhere")
doc.add_variable_mod(CvParam("UNIMOD", "UNIMOD:35", "Oxidation"), site="M", position="Anywhere")
doc.set_quantification_method(CvParam("MS", "MS:1002038", "unlabeled sample"))
doc.set_protein_quantification_unit(CvParam("PRIDE", "PRIDE:0000393", "Relative quantification unit"))

# Белки
doc.add_protein(
    accession="P63017",
    description="Heat shock cognate 71 kDa protein",
    taxid=10090,
    species="Mus musculus",
    database="UniProtKB",
    database_version="2013_08",
    search_engine=CvParam("MS", "MS:1001207", "Mascot"),
    best_search_engine_score=46.0,
    search_engine_scores={"ms_run[1]": 46, "ms_run[2]": 26, "ms_run[3]": 36,
                          "ms_run[4]": -3, "ms_run[5]": -1, "ms_run[6]": None},
    num_psms={"ms_run[1]": 1, "ms_run[2]": 1, "ms_run[3]": 1,
              "ms_run[4]": 1, "ms_run[5]": 1, "ms_run[6]": 0},
    num_peptides_distinct={"ms_run[1]": 1, "ms_run[2]": 1, "ms_run[3]": 1,
                           "ms_run[4]": 1, "ms_run[5]": 1, "ms_run[6]": 0},
    num_peptides_unique={"ms_run[1]": 1, "ms_run[2]": 1, "ms_run[3]": 1,
                         "ms_run[4]": 1, "ms_run[5]": 1, "ms_run[6]": 0},
    protein_coverage=0.34,
    protein_abundance_assay={
        "assay[1]": 34.3, "assay[2]": 40.4, "assay[3]": 41.1,
        "assay[4]": 267.0, "assay[5]": 234.4, "assay[6]": 271.0,
    },
    protein_abundance_study_variable={"study_variable[1]": 38.6, "study_variable[2]": 257.5},
    protein_abundance_stdev_study_variable={"study_variable[1]": 3.8, "study_variable[2]": 20.1},
    protein_abundance_std_error_study_variable={"study_variable[1]": 2.2, "study_variable[2]": 11.6},
)

# PSM
doc.add_psm(
    sequence="QTQTFTTYSDNQPGVL",
    psm_id=1,
    accession="P63017",
    unique=1,
    database="UniProtKB",
    database_version="2013_08",
    search_engine=CvParam("MS", "MS:1001207", "Mascot"),
    search_engine_score=46.0,
    modifications=[Modification(0, "UNIMOD:214")],
    spectra_ref="ms_run[1]:scan=1296",
    retention_time=1336.62,
    charge=3,
    exp_mass_to_charge=600.6218923,
    calc_mass_to_charge=600.6197,
    pre="K",
    post="I",
    start=424,
    end=439,
)

print(doc.to_string())
doc.to_file("lfq_experiment.mzTab")
```

### iTRAQ квантификация

```python
from mztabwriter import MzTabDocument, CvParam

doc = MzTabDocument(mode="Complete", type_="Quantification")

run = doc.add_ms_run("file:///data/itraq_run1.mzML")

a1 = doc.add_assay(run, CvParam("PRIDE", "PRIDE:0000114", "iTRAQ reagent 114"))
a2 = doc.add_assay(run, CvParam("PRIDE", "PRIDE:0000115", "iTRAQ reagent 115"))
a3 = doc.add_assay(run, CvParam("PRIDE", "PRIDE:0000116", "iTRAQ reagent 116"))
a4 = doc.add_assay(run, CvParam("PRIDE", "PRIDE:0000117", "iTRAQ reagent 117"))

doc.add_study_variable("t=0", [a1])
doc.add_study_variable("t=1", [a2])
doc.add_study_variable("t=2", [a3])
doc.add_study_variable("t=3", [a4])

doc.set_quantification_method(CvParam("PRIDE", "PRIDE:0000313", "iTRAQ"))
doc.add_fixed_mod(CvParam("UNIMOD", "UNIMOD:214", "iTRAQ4plex"), site="K", position="Anywhere")
doc.add_fixed_mod(CvParam("UNIMOD", "UNIMOD:214", "iTRAQ4plex"), site="N-term", position="Any N-term")
```

### SILAC квантификация

```python
from mztabwriter import MzTabDocument, CvParam

doc = MzTabDocument(mode="Complete", type_="Quantification")

run = doc.add_ms_run("file:///data/silac.mzML")
light = CvParam("PRIDE", "PRIDE:0000326", "SILAC light")
heavy = CvParam("PRIDE", "PRIDE:0000325", "SILAC heavy")

heavy_mods = [
    CvParam("UNIMOD", "UNIMOD:267", "Label:13C(6)15N(4)"),
    CvParam("UNIMOD", "UNIMOD:259", "Label:13C(6)15N(2)"),
]
a_light = doc.add_assay(run, light)
a_heavy = doc.add_assay(run, heavy, quantification_mods=heavy_mods)

doc.add_study_variable("control", [a_light])
doc.add_study_variable("treatment", [a_heavy])
doc.set_quantification_method(CvParam("MS", "MS:1001835", "SILAC"))
```

### Загрузка из pandas DataFrame

```python
import pandas as pd
from mztabwriter import MzTabDocument, CvParam

doc = MzTabDocument(mode="Complete", type_="Quantification")
# ... (сначала добавьте ms_run, assay, study_variable, скоры) ...

df_proteins = pd.DataFrame([
    {
        "accession": "P63017",
        "description": "Heat shock cognate 71 kDa protein",
        "taxid": 10090,
        "species": "Mus musculus",
        "database": "UniProtKB",
        "database_version": "2013_08",
        "search_engine": CvParam("MS", "MS:1001207", "Mascot"),
        "best_search_engine_score": 46.0,
        "protein_coverage": 0.34,
        "protein_abundance_assay[1]": 34.3,
        "protein_abundance_assay[2]": 266.9,
        "protein_abundance_study_variable[1]": 34.3,
        "protein_abundance_study_variable[2]": 266.9,
        "protein_abundance_stdev_study_variable[1]": 3.8,
        "protein_abundance_stdev_study_variable[2]": 20.1,
        "protein_abundance_std_error_study_variable[1]": 2.2,
        "protein_abundance_std_error_study_variable[2]": 11.6,
    },
])

doc.add_proteins_from_dataframe(df_proteins)
doc.to_file("output.mzTab")
```

---

## Лицензия

MIT
