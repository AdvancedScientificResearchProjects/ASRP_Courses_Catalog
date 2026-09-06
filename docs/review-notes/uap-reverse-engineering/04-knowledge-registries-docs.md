# Заметки: knowledge/, четыре реестра, docs/, .asrp/

## Четыре реестра
1. sources/README.md — 21 SRC-* (строковые ID). Нет ни одного официального документа (AARO/ODNI/NASA). Есть LinkedIn, atomic-energy.ru, elementy, timashev.ru, factually x3, pakistantoday, localnews, asrp.media, 2 локальных пути (../UAP_Reverse_Engineering_Study, ../extrasensory-course) — не существуют.
2. knowledge/research/uap-reverse-engineering-references.tsv — ДВЕ СХЕМЫ В ОДНОМ ФАЙЛЕ: строки 2–17 (REF-001…REF-016, 10 колонок: id/author/title_en/title_ru/type/url/use/caution) + строки 18–101 (REF-0001…REF-0084, 7 колонок: id/grade/family/title/url/fetched/status) — дозаписаны harvest-скриптом 2026-08-05. Заголовок соответствует только первой схеме. Дубликаты: REF-0050…0056 == REF-0057…0063 (7 записей повторены дословно); REF-0001/0035 (PatentScope), 0002/0036 (Espacenet), 0003/0038/0047 (Google Patents), 0009/0040 (USPTO), 0030/0079 (OpenAlex), 0031/0074, 0032/0072, 0033/0044/0070 (Crossref), 0048/0069/0071 (arXiv). REF-004 vs REF-0018 (AARO Vol I) дубль. REF-001 (NASA report) vs REF-0022. REF-005 = ODNI **2024 annual**, REF-0020 = ODNI **2021 preliminary** — разные документы. REF-010,011,013–016 — локальные пути в неинициализированный submodule. REF-001 URL science.nasa.gov (исправлен; enhanced-standard §8.1 ещё пишет про 404 на nasa.gov — устаревшая заметка).
3. knowledge/deep-research/sources.yaml — 38 записей со строковыми id (gov-aaro-home … local-war-pursue-context) в правильном YAML под ключом sources:, ПЛЮС дозаписанные REF-0001…REF-0084 на верхнем уровне (не под sources:) — файл синтаксически: список верхнего уровня после словаря → невалидный YAML для стандартного парсера (mapping followed by sequence at root). source_count: 38 не обновлён. Summary-поля содержат мусор (JS/CSS/PDF-байты). Лучший по качеству блок (38 записей): ODNI 2021/2022/2023/2024, AARO, NASA, NARA, CIA/FBI vault, Galileo arXiv 2310.09035 / 2111.06090, Knuth et al. 2303.06155 "Physical constraints on UAP", Stahlman 2025 Frontiers, NIST TN 1900, Hall & Llinas, Stone Soup, ASRS, NARCAP, AIAA UAP committee, hearings 2023/2024, AP/Reuters, Metabunk, SciAm Kirkpatrick. local-war-pursue-context — url war.gov (?) — треб. сверки.
4. knowledge/source-materials/course-source-map.tsv — SRC-001…SRC-010 (конфликт префикса SRC- с sources/README.md, где SRC-HAL5-…). 8 из 10 — локальные пути в submodules.
Итого: 4 реестра, 3 разных семантики ID (SRC-строка, SRC-NNN, REF-NNN/REF-NNNN, строковые gov-*), пересечения только по HAL5 (SRC-HAL5-2018-PDF = REF-012 = SRC-008) и AARO/ODNI/NASA (REF-001..005 = gov-*, = REF-0018..0023).

## REF в уроках (раздел B)
- Текущие уроки (после переписывания 63c0f6c) используют 4 символических ID: REF-ODNI (10), REF-NASA (14), REF-DOD (8), REF-AARO (16). Ни один не существует ни в одном реестре. Провенанс-строки уроков ссылаются "REF-ODNI, REF-NASA…" — линтер их не найдёт.
- Старая версия уроков (d0b90e7) использовала REF-001,003–012 — TSV тогда был перенумерован (см. предыдущее ревью). Сейчас проблема сменилась: с "неверного соответствия" на "отсутствие соответствия".
- claims/gov.yaml: "REF-0001 (ODNI 2021)" — REF-0001 = WIPO PatentScope; ODNI 2021 = REF-0020. "REF-0003 (AARO Historical Record Vol. I)" — REF-0003 = Google Patents; AARO Vol I = REF-004 / REF-0018. Оба claim-ID ссылаются НЕ ТУДА.
- CONTENT_SCHEMA.md пример provenance "REF-005" (ODNI 2024 annual) — ок как пример.
- enhanced-standard §8.1: "REF-001 → 404 nasa.gov" — устарело (TSV уже science.nasa.gov).

## knowledge/research
- evidence-policy.md (34 строки): L0–L4 + три слоя (mainstream / contested / author-model ECP). Стр. 27–33: ECP как "author-model… may guide hypothesis generation". Это единственное место политики, где ECP легитимизирован.
- classification-ladder.md: 0–5 (уроки называют C0–C5; файл не переименован, как требует стандарт §4.3).
- prerequisite-ladder.md: 14 курсов; extrasensory-course "Evidence & Protocol Discipline" — переименованный гейт; "Breathing · Lucid Dreams · Bodybuilding · Tarot" как ступени — для инженерного курса это дискредитирует ladder перед внешним рецензентом.
- archive-taxonomy-synthesis.md — честно фиксирует дефекты ECP-сессии (контаминация, не слепой, нет контроля, референс после ответов). Хороший материал для «ECP как объект критики».
- amy-eskridge-dossier-plan.md + dossiers/amy-eskridge.md (119): досье на реальное частное лицо: дата рождения, обстоятельства смерти (suicide, gunshot), семья, хроническая боль, «предсмертные сообщения». Нарушает README "People are not dossiers", enhanced-standard §10.2 п.6–7 (no medical/family detail about named living/deceased private person), M06-L02 "named-individual rule". Оставлять в учебном репозитории нельзя. Источники: grokipedia, uapmurders.com, substack — помечены unreliable, но присутствуют.
- uap-reverse-engineering-references.md — нарратив, семейства источников: "HAL5 / Amy Eskridge — Historical anti-gravity technology survey" как семейство.

## knowledge/engineering
- technology-matrix.md: mindmap root "UAP engineering hypotheses" — категориальная ошибка (это антигравитационный фольклор); строка "Scalar/vortex heterodox systems | Frolov/Chernobrov, Morgan/NRGscapes" — Morgan/NRGscapes ни в одном реестре нет.
- patent-studio.md, patents/README.md, patent-corpus.md (434): 14 карточек, единая структура, аккуратно; все fringe кроме PAT-004 Campbell/NASA; нет контрольной группы (ион-двигатели, MEMS-гиро). PAT-014: локальный путь. Negative/pending searches — честно.

## knowledge/case-studies (6)
- Все "Источники" — пути в submodule uap-reverse-engineering-study (не инициализирован) → непроверяемы. Содержательно сильные (Лазар — дрейф показаний; Чернобров — дрейф цифр, патент не выдан; EG&G — корреляция≠причинность; 115 — "22 порядка"; Герштейн — Петрозаводск-1977=Космос-955, acies-827; Hessdalen/Nimitz).
- element-115: "разрыв ~22 порядка" vs M04-L02 "~23" vs GAP_ANALYSIS "~10³¹" — три разных числа в трёх файлах.
- eg-g: "HSP-сканы ролевого класса руководителей" — перцептивные "сканы" реальных людей; сам файл признаёт диффамационный риск.
- Даты синтеза: bob-lazar "2004", element-115 "2003" — эксперимент 2003, публикация 2004.

## knowledge/course-design/mit-ocw-adaptation.md (53) — "Why the Course Includes ECP": "ASRP's research model uses trained percipients to generate search directions when ordinary instrumentation is incomplete…" — ИСТОЧНИК ECP в оболочке (commit 4e47d95 2026-06-28). Обещает "exams or self-tests" — есть только exams/EXAM_GATES.md (появился позже).
## knowledge/claims: chrono.yaml (опечатки: alternative_explanions, PLANNIBLE; CLAIM-CHRONO-0010 grade B за "absence of positive repro" — сомнительная градация: отсутствие публикаций ≠ рецензируемый источник), gov.yaml (неверные REF-ссылки).
## knowledge/safety: 24 строки, правила редакционные; нет H0–H4 (они в уроке M01-L04 и в стандарте §10.1).

## docs/ и .asrp/
- docs/reviews/2026-09-06-external-review.md — предыдущее ревью против bca034d; многое исправлено (уроки переписаны, тесты, Contested), многое нет (ECP, реестры, лабы, названия).
- docs/reports/GAP_ANALYSIS: "EmDrive closed by 1/c" (урок отказался от этой формулировки), "10³¹ short" (в уроке 10²³), "12 lessons are 752-word stubs" (устарело: сейчас 2500–4950 слов).
- docs/curriculum/RESEARCH_TO_CURRICULUM_MATRIX: ссылки на несуществующие уроки M3-L09, M4-L13…L18, M5-L21, M6-L22…L24, M5b — план "24 урока", не реализованный; "11-scientist cluster (FBI 2026-04-19) CLAIM-HISTORY-0010 grade A (record)" — материал о смертях учёных запланирован в M6-L24.
- docs/curriculum/CURRICULUM_GRAPH: траектория 6 "Human factors & ECP (optional)" — "DAAT/Inspira-X as objects of study".
- exams/EXAM_GATES.md — сильный документ: bidirectional forbidden wording, "null dossier full marks", EXAM-M01…M06. Его надо связать с SYLLABUS (там его нет).
- .asrp/enhanced-standard.md (1205 строк, v1.0 ratified 2026-07-29): требования 11–15k слов/урок (уроки 2.5–5k → 20–40% нормы), §11 hard gate extrasensory-course; §10.3 ECP как hypothesis-generation only; §12.1 metric table; §13.1 CI (kb_lint.py) — ни один инструмент не существует (knowledge/tools/ отсутствует). §8.1 упоминает ASRP-слаги "does-magic-exist", "psychokinesis-psionics-are-myths…", "time-as-medicine…" как "our works" для цитирования — для внешней академической защитимости это проблема.
- .asrp/context.md стр.88: обрезанная цитата (артефакт); таблица "Lessons: 2" для модуля 1 (реально 4).
- .asrp/architecture.md: то же "2 урока" в модуле 1.
- Все .asrp/commands/* ссылаются на kb_lint.py и arcanum12th CLI (submodule пуст).

## Технические проверки
- Битые относительные ссылки: 64 (все в NAV-TOP/NAV-BOT/See-also 14 уроков): "[Module NN](../README.md)" ведёт в modules/NN/lessons/README.md (нет); "[← Course](../../README.md)" ведёт в modules/README.md, а не в корень; межмодульные "../../03-…" должны быть "../../../03-…"; M05-L01 опечатка "vosproizodimost"; M06-L02 "../../../docs/research/OPEN_QUESTIONS.md" не разрешается. Предыдущее ревью насчитало 0 битых — регрессия после переписывания.
- Объём уроков: 2522–4952 слов (среднее ~3000); стандарт требует минимум 9000 (Lecture) — ни один урок не проходит §12.1; практикум 3500–5500 — проходят 3.
- modules/01/README.md: 2 урока из 4.
- "Horzhavy" (Hořava) — не исправлено с прошлого ревью.
