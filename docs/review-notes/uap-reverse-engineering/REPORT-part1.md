# Глубокое ревью курса `uap-reverse-engineering` (коммит `b117ffc`, 2026-09-06)

Рецензент: внешний, методология науки / анализ сенсорных данных / источниковедение. Репозиторий: `courses/uap-reverse-engineering` в хабе `asrp.courses-hub`. Все пути ниже — относительно корня курса; номера строк — по `cat -n`.

---

## 0. Манифест покрытия

| Файл / группа | Статус | Примечание |
|---|---|---|
| `modules/01-evidence-safety-frame/lessons/01…04/content.md` (4 урока) | прочитан полностью | 228 / 195 / 161 / 124 строк |
| `modules/02-observation-sensor-forensics/lessons/01,02/content.md` | прочитан полностью | 166 / 156 |
| `modules/03-flight-dynamics-constraints/lessons/01,02/content.md` | прочитан полностью | 183 / 162 |
| `modules/04-reverse-engineering-method/lessons/01,02/content.md` | прочитан полностью | 157 / 172 |
| `modules/05-materials-signatures/lessons/01,02/content.md` | прочитан полностью | 170 / 157 |
| `modules/06-research-program-capstone/lessons/01,02/content.md` | прочитан полностью | 181 / 150. Итого 14 уроков (ТЗ говорит «12» — в модуле 01 их четыре) |
| `lectures/README.md`, `lectures/01…08.md` (9 файлов) | прочитан полностью | 47–68 строк каждая |
| `labs/README.md`, `labs/article-patent-lab-matrix.md`, `labs/LAB-01…LAB-16.md` (18 файлов) | прочитан полностью | LAB-01 185, LAB-03 188, остальные 52–70 строк |
| `course.yaml`, `arcanum.yaml`, 6 × `module.yaml`, 14 × `lesson.yaml` | прочитан полностью | |
| `SYLLABUS.md`, `COURSE_CALENDAR.md`, `README.md`, `assignments/README.md`, `readings/README.md`, `projects/README.md`, `sources/README.md` | прочитан полностью | |
| `modules/README.md`, 6 × `modules/*/README.md`, 6 × `modules/*/content.md`, `SUMMARY.md`, `book.toml`, `.gitignore`, `.gitmodules` | прочитан полностью | не требовались ТЗ, но нужны для проверки согласованности |
| `knowledge/README.md`, `knowledge/research/README.md`, `evidence-policy.md`, `uap-reverse-engineering-references.md`, `uap-reverse-engineering-references.tsv` (101 строка), `prerequisite-ladder.md`, `archive-taxonomy-synthesis.md`, `amy-eskridge-dossier-plan.md`, `dossiers/amy-eskridge.md` | прочитан полностью | |
| `knowledge/engineering/classification-ladder.md`, `technology-matrix.md`, `patent-studio.md`, `patents/README.md`, `patents/patent-corpus.md` (434) | прочитан полностью | |
| `knowledge/deep-research/README.md`, `research-brief.md`, `school-context.md`, `open-questions.md`, `sources.yaml` (1149 строк) | прочитан полностью | |
| `knowledge/case-studies/*.md` (6 файлов) | прочитан полностью | |
| `knowledge/source-materials/README.md`, `course-source-map.tsv` | прочитан полностью | |
| `knowledge/safety/uap-reverse-engineering-safety.md`, `knowledge/course-design/mit-ocw-adaptation.md`, `knowledge/claims/chrono.yaml`, `gov.yaml` | прочитан полностью | |
| `.asrp/architecture.md`, `best-practices.md`, `context.md`, `start-agent.md`, `enhanced-standard.md` (1205), `commands/*.md` (6) | прочитан полностью | |
| `docs/reviews/2026-09-06-external-review.md`, `docs/reports/GAP_ANALYSIS.md`, `IMPLEMENTATION_ROADMAP.md`, `CONSILIUM_GAP_REPORT.md`, `docs/research/EVIDENCE_MODEL.md`, `OPEN_QUESTIONS.md`, `exams/EXAM_GATES.md`, `docs/curriculum/CURRICULUM_GRAPH.md`, `RESEARCH_TO_CURRICULUM_MATRIX.md` | прочитан полностью | нужны для раздела D (история ECP) |
| `sources/primary/HAL5-2018-anti-gravity-source-note.md` | прочитан полностью | |
| `sources/primary/HAL5-Dec2018-Talk-AntiGravity.txt` | просмотрен (первые 60 строк) | первичный текст слайдов; заметка `source-note.md` его корректно резюмирует |
| `sources/primary/HAL5-Dec2018-Talk-AntiGravity.pdf`, `hal5-program-2018-12.html` | пропущены | бинарный PDF и сырой HTML; метаданные сверены по `.txt` и `source-note.md` |
| `AGENTS.md`, `tools/ingest/README.md` | просмотрены (первые 30–40 строк) | не требовались ТЗ; нужны для понимания происхождения REF-0001…0084 |
| `agents/*`, `.opencode/*`, `docs/agents/*`, `docs/platform/*`, `docs/VISUAL_NAVIGATION_ATLAS_EN_RU.md`, `docs/REPOSITORY_STANDARD_AUDIT_EN_RU.md`, `docs/reports/CHERNOBROV_VERTICAL_SLICE.md`, `docs/curriculum/PREREQUISITE_MATRIX.md`, `tools/ingest/*.py` | пропущены | инфраструктура агентов и платформы, не учебный контент; `CONTENT_SCHEMA.md` проверен grep-ом на REF-ID |
| git-история (`git log`, `git show 4e47d95`, `git grep` по d0b90e7 и 63c0f6c) | выполнено | для раздела D и B |
| Проверки скриптами: битые ссылки, число слов, схема TSV, дубликаты URL, Clopper–Pearson (scipy) | выполнено | результаты в тексте |

---

## 1. Резюме

С момента предыдущего ревью (против `bca034d`) курс существенно вырос: 14 уроков переписаны по единому стандарту (2 500–4 950 слов, тесты, Contested-блоки, capstone-лабы, EXAM-гейты). **Ядро (`modules/`) — добротный курс по эпистемике, сенсорной форензике и критическому разбору технических claims.** Но три структурные проблемы предыдущего ревью не закрыты, а две — усугубились:

1. **Оболочка (SYLLABUS / CALENDAR / assignments / modules README / mit-ocw-adaptation) по-прежнему описывает другой курс** — с ECP (15 % оценки, 2 недели, задание A4, модуль 07), с досье на персону (Amy Eskridge, неделя 9, A5), с 28 лекциями, которых нет. Ни один из этих файлов не менялся с 2026-06-28 (коммит `4e47d95`).
2. **Реестры источников разошлись ещё сильнее.** В TSV дозаписаны 84 строки другой схемы (7 колонок вместо 10) с 20+ дубликатами; в `sources.yaml` дозаписан список на верхнем уровне, делающий файл невалидным YAML; уроки цитируют четыре символических ID (`REF-ODNI/NASA/DOD/AARO`), которых **нет ни в одном реестре**; `claims/gov.yaml` ссылается на REF-0001 и REF-0003, которые в TSV — WIPO PatentScope и Google Patents.
3. **Навигация сломана регрессионно:** 64 битые относительные ссылки в NAV-блоках всех 14 уроков (`[Module NN](../README.md)` ведёт в несуществующий `lessons/README.md`; `[← Course](../../README.md)` ведёт в `modules/README.md`, а не в корень). Предыдущее ревью насчитало 0 битых.

Плюс новые фактические ошибки, внесённые «раундами расширения объёма» (коммиты `volume expansion round 1–31`): конфляция Talley ↔ Canning et al. (NASA CR-2004-213312), «отозванный» результат Eagleworks, физически неверный «радиатор 1 км²» как kill condition, три разных числа для разрыва Лазар/Дубна (10²², 10²³, 10³¹).

**Вердикт:** ядро публикуемо после исправления навигации, REF и семи фактических ошибок (см. § 2, «критично»); оболочку нужно регенерировать из одной сводной таблицы (артефакт 2); лабораторный трек — 2 готовых лабы из 16, остальные помечать `roadmap` до появления библиографии; ECP убрать из академического контракта (раздел D, вариант 1 или 2).

---

## 2. Находки по severity

### 2.1. Критично

| # | Файл : строка | Суть | Рекомендация |
|---|---|---|---|
| K1 | `SYLLABUS.md:5–8, 43, 57, 68`; `COURSE_CALENDAR.md:34–35`; `assignments/README.md:19`; `modules/README.md:37`; `knowledge/course-design/mit-ocw-adaptation.md:33, 37–52` | ECP занимает 15 % оценки, недели 11–12, задание A4, модуль 07 и learning outcome, но отсутствует во всех 14 `content.md` (grep по `ECP|percipient|перципиент` даёт 0 совпадений в `modules/**/lessons`). Единственное упоминание в `modules/` — `05-materials-signatures/content.md:17,22` («instrument gaps may justify ECP as hypothesis routing») | Раздел D. Минимум: удалить из SYLLABUS/CALENDAR/assignments/modules README; перенести `mit-ocw-adaptation.md` § «Why the Course Includes ECP» в `knowledge/research/` с пометкой author-model |
| K2 | все 14 `modules/*/lessons/*/content.md`, строки NAV-TOP (2) и NAV-BOT (предпоследняя), «See also» | 64 битые относительные ссылки: `../README.md` → `modules/NN/lessons/README.md` (нет); `../../README.md` → `modules/README.md` вместо корня; межмодульные `../../0N-…` должны быть `../../../0N-…`; `M05-L01:2,156,169` — опечатка `vosproizodimost`; `M06-L02:136` — `../../../docs/…` не разрешается | Исправить глубину на один уровень во всех NAV; добавить проверку ссылок в CI (артефакт 8) |
| K3 | `modules/**/content.md` (Sources + Provenance), `knowledge/research/uap-reverse-engineering-references.tsv`, `knowledge/deep-research/sources.yaml`, `knowledge/claims/gov.yaml:11,28` | Уроки цитируют `REF-ODNI` (10×), `REF-NASA` (14×), `REF-DOD` (8×), `REF-AARO` (16×) — ни один ID не существует в реестрах. `gov.yaml` ссылается на `REF-0001 (ODNI 2021)` и `REF-0003 (AARO Vol. I)`, но в TSV REF-0001 = WIPO PatentScope, REF-0003 = Google Patents | Раздел B: ввести неизменяемые строковые ID (`REF-ODNI-2021-PRELIM` и т. д.), сделать `sources.yaml` каноном, регенерировать TSV |
| K4 | `knowledge/research/uap-reverse-engineering-references.tsv:18–101` | В файл с 10-колоночной схемой дозаписаны 84 строки 7-колоночной схемы (harvest 2026-08-05). Заголовок не соответствует. 7 записей продублированы дословно (REF-0050…0056 = REF-0057…0063), ещё ~12 URL повторяются под разными ID | Разделить на `references.tsv` (документы) и `source-families.tsv` (порталы/базы); удалить дубликаты; ID неизменяемы |
| K5 | `knowledge/deep-research/sources.yaml:310–1149` | После словаря верхнего уровня (`version/generated/scope/source_count/sources:`) дозаписан список `- id: REF-0001 …` на нулевом отступе → файл не парсится как YAML (mapping + sequence на корне). `source_count: 38` устарел; поля `summary` содержат JS/CSS/PDF-мусор | Перенести записи под `sources:` или в отдельный `source-families.yaml`; очистить `summary`; валидировать `yaml.safe_load` в CI |
| K6 | `knowledge/research/dossiers/amy-eskridge.md` (весь файл), `amy-eskridge-dossier-plan.md`, `COURSE_CALENDAR.md:32` (неделя 9), `assignments/README.md:20` (A5), `sources/README.md:38–42, 50–51` | Учебный репозиторий содержит досье на реальное частное лицо: дата рождения, обстоятельства смерти («self-inflicted gunshot»), семья, «хроническая боль», «предсмертные сообщения», источники `grokipedia`, `uapmurders.com`, Substack. Это прямо нарушает README «People are not dossiers», `enhanced-standard.md §10.2 п. 6–7`, `M06-L02` «named-individual rule». Неделя 9 и задание A5 требуют от студентов писать «Amy Eskridge dossier section» | Удалить `dossiers/amy-eskridge.md` и `dossier-plan` из курса (в `knowledge/` можно оставить только запись о HAL5-докладе как публичном источнике по электрогравитике). Из календаря и заданий убрать. Патентный поиск по фамилиям (`sources/README.md:50–51`) заменить на поиск по assignee/CPC-классам |
| K7 | `modules/04-…/lessons/02-…/content.md:27, 37, 127, 166`; `docs/curriculum/RESEARCH_TO_CURRICULUM_MATRIX.md:14` | «Talley (NASA CR-2004-213312)» — конфляция двух работ. NASA/CR-2004-213312 — это Canning, Melcher, Winet, *Asymmetrical Capacitors for Propulsion* (NASA GRC, 2004; NTRS 20040171929) — как верно указано в `labs/LAB-01:38,52`. Talley — R. L. Talley, *Twenty First Century Propulsion Concept*, PL-TR-91-3009 (Veritay Technology / USAF Phillips Lab, 1991; вакуумные тесты Brown-типа; номер DTIC требует сверки). Урок приписывает NASA-отчёту авторство Talley и наоборот | Исправить атрибуцию; в «one-number» таблице ссылаться на Canning et al. 2004 (вакуумный нуль NASA) и отдельно на Talley 1991 |
| K8 | `M04-L02:28, 99, 115` | «the 2014 positive was withdrawn» — неверно. Brady et al. 2014 (AIAA 2014-4029) не отзывался; White et al. 2016/2017 (J. Propulsion & Power 33(4):830–841, DOI 10.2514/1.B36120) — рецензируемая публикация 1.2 ± 0.1 мН/кВт, тоже не отозвана. Нуль установлен независимыми измерениями группы Tajmar (Kößling et al. 2019, Acta Astronautica 161:139; Tajmar, Neunzig, Weikert 2021, Space Propulsion Conf.), объяснившими сигнал тепловым/магнитным артефактом | Заменить «withdrawn» на «не воспроизведено; при устранении артефактов (Tajmar et al. 2021) тяга ≤ систематического пола». Это ровно тот случай, когда курс сам нарушает своё правило «hedge with facts» |
| K9 | `M03-L01:68, 70–75`; `M04-L01:55, 63, 104` | «Радиатор ~1 км² при 300 K» как kill condition: ΔKE = ½mΔv² рассматривается как тепло, которое должно быть излучено. Кинетическая энергия передаётся объекту, а не рассеивается; тепловая сигнатура определяется КПД преобразования (P_heat = P·(1−η)/η), а не полезной мощностью. В текущей формулировке студент «убивает» любой манёвр неверной логикой — и это самая цитируемая цифра курса | Переписать как «при КПД η тепловые потери составляют …; при η → 1 радиатор не нужен, но тогда требуется механизм передачи импульса (efflux) — сигнатура смещается с тепла на реактивную струю». Kill condition: отсутствие **и** тепла **и** efflux |
| K10 | `labs/README.md:89–94` | Safety-гейты не покрывают LAB-09 и LAB-10 (в таблице их нет); LAB-10 предполагает «biological confound controls» и «EM exposure» — запрет испытаний на людях есть только внутри LAB-10:56, но не на уровне гейта. Три несовместимые шкалы безопасности: H0–H4 (`M01-L04`, стандарт §10.1), home/supervised/certified (`labs/README.md`), Home A/B–Supervised C–Research D (`LAB-01:78–83`) | Одна шкала H0–H4 везде; таблица гейтов на все 16 лаб; «no human-subject exposure» — на уровень гейта (артефакт 8 проверяет) |

### 2.2. Важно

| # | Файл : строка | Суть | Рекомендация |
|---|---|---|---|
| V1 | `course.yaml:5`, `SYLLABUS.md:5–8`, `.asrp/context.md:9`, `README.md:1` | Четыре разных названия курса; SYLLABUS — единственное с «Extended Cognitive Perception» | Артефакт 9 |
| V2 | `SYLLABUS.md:12` («2 lectures + 1 lab per week» = 28 лекций), `lectures/` (8 файлов по ~50 строк без источников, чисел, REF) | Лекционный трек — оглавления, не лекции. `docs/reports/GAP_ANALYSIS.md:14` сам это фиксирует («zero equations, zero numbers, zero URLs») | Либо убрать лекции из SYLLABUS (уроки и есть лекции), либо довести каждую до уровня урока |
| V3 | `assignments/README.md:6–11` vs `:14–20` | Mermaid-диаграмма (A1 Source map … A6 Capstone) и таблица (1 Provenance map … 5 Amy Eskridge dossier) — разные наборы заданий; нет весов, сроков, рубрик | Артефакты 2 и 3 |
| V4 | `COURSE_CALENDAR.md:24–37` | Недели 2, 9, 11, 12 не имеют уроков; модули 03 и 04 не имеют недель; нет привязки к LAB-NN и REF; Gantt стартует 2026-01-05 (в прошлом относительно даты ратификации стандарта 2026-07-29) | Артефакт 2 |
| V5 | `readings/README.md:27` | «Required readings are assigned in COURSE_CALENDAR.md» — в календаре ни одного reading | Артефакт 2 |
| V6 | `modules/README.md:27–38` | «OCW Expansion Map» из 8 несуществующих модулей рядом с реальными 6 | Удалить |
| V7 | `modules/01-evidence-safety-frame/README.md:18–19`; `.asrp/context.md:56`; `.asrp/architecture.md:41` | Модуль 01 содержит 4 урока; README модуля перечисляет 2; `.asrp/*` говорит «2» | Обновить; проверка count-consistency в CI (стандарт §13.1 п. 4) |
| V8 | `labs/LAB-02, 04–16` | 14 лаб — шаблоны 52–70 строк с плейсхолдерами («Inertial-drive literature», «EMDrive reports», «Nuclear data tables»). README обещает «16 source-anchored labs with plots and controls» (`README.md:59`) | Раздел C; артефакт 4 |
| V9 | `sources/README.md` (весь) | В «реестре источников» нет ни одного официального документа (AARO/ODNI/NASA); зато LinkedIn-заметка, новость atomic-energy.ru, научпоп elementy.ru, любительский архив timashev.ru, таблоиды pakistantoday/localnews, factually.co ×3, два несуществующих локальных пути (`../UAP_Reverse_Engineering_Study`, `../extrasensory-course`) | Раздел A |
| V10 | `M04-L02:34, 102, 124`; `M05-L01:129`; `knowledge/case-studies/element-115-moscovium-science.md:43`; `docs/reports/GAP_ANALYSIS.md:7` | «Разрыв Лазар/Дубна» — три числа: ~10²³ (урок), ~22 порядка (case-study), ~10³¹ (GAP_ANALYSIS). Корректно для 223 г при ~100 зарегистрированных атомах: ≈ 4.6·10²³ / 10² ≈ 10²¹–10²³ в зависимости от того, что считать «всего синтезировано». Уроки пишут то «a few atoms (≈10⁰)» (M04-L02:34), то «a few dozen» (M05-L01:129) | Одна цифра с явным знаменателем; сослаться на NUBASE2020 и Oganessian 2004 / Rudolph 2013 / Gates 2015 |
| V11 | `M04-L02:101, 106`; `docs/reports/GAP_ANALYSIS.md:10` | «5 Navy Pais filings dead (maintenance unpaid)» — из пяти записей две (US20190295733A1, US20190348597A1) — заявки, которые не выдавались и не требуют maintenance; статус выданных патентов (US10144532B2 и др.) требует сверки по USPTO PAIR | Уточнить формулировку и дать ссылку на статус |
| V12 | `M02-L01:89, 159`; `M02-L02:34, 47, 56, 147` | «AARO Historical Record Vol. I (2024) — GoFast parallax resolution». Vol. I — исторический обзор госпрограмм 1945–2023; разбор GoFast опубликован AARO отдельно (case-resolution, 2025 — требует сверки). Аналогично материаловедческий нуль Mg-Zn-Bi (`M05-L01:34, 79`) — отдельная публикация AARO/ORNL, не Vol. I | Раздельные REF: `REF-AARO-HRR-V1-2024`, `REF-AARO-GOFAST-RESOLUTION`, `REF-AARO-MATERIALS-MGZNBI` |
| V13 | `M01-L03:57, 69, 94` | Числовые расхождения: Clopper–Pearson одностор. 95 % UB при k=7/25 = 0.462 (стр. 40 верно), но стр. 57 и 69 — «0.41»; k=9 → 0.544 (стр. 40 верно), стр. 94 — «≈0.50» | Исправить; вынести расчёт в ноутбук (артефакт 7) |
| V14 | `M01-L01:17`, `M01-L03:15, 156`, `.asrp/enhanced-standard.md:959`, `knowledge/research/prerequisite-ladder.md:22–23` | Жёсткий пререквизит инженерного курса — `extrasensory-course`; статистика M01-L03 построена на Zener-колоде; в ladder как «ступени» перечислены Breathing, Lucid Dreams, Bodybuilding, Tarot. Для внешней академической защитимости это дискредитирует курс сильнее, чем любая отдельная ошибка | Переименовать гейт в «Evidence & Protocol Discipline» и проверять его входным экзаменом (как уже предлагает `prerequisite-ladder.md:70–79`), а не курсом; заменить Zener-пример на ROC/false-alarm radar detection (та же математика, инженерный контекст) |
| V15 | `.asrp/enhanced-standard.md §12.1` vs факт | Стандарт требует 9 000–15 000 слов на урок; фактически 2 522–4 952. Ни один урок не проходит собственный стандарт; «Practicum» (3 500–5 500) проходят три | Либо снизить норму (3 000–5 000 реалистично и педагогически лучше), либо честно пометить статус |
| V16 | `M02-L02:149`; `M04-L01:151`; `M05-L01:164`; `M05-L02:151` | Источники «grade B» без библиографии: «gimbal-turret mechanism literature», «INCOSE handbook», «ICP-MS/SEM handbooks», «reproducibility literature» — нарушение правила «no claim without a cited paper» | Дать конкретные работы (INCOSE SE Handbook 4th ed. 2015, ISBN 978-1-118-99940-0; и т. д.) |
| V17 | `M01-L03:143`, `M02-L01:49`, `M03-L02:37, 155` | «10 000–20 000 aircraft aloft (ICAO/Flightradar24), grade A» — без REF и URL; статистика присвоена grade A по названию организации | REF на Flightradar24 statistics page / ICAO Annual Report с датой доступа |
| V18 | `knowledge/engineering/technology-matrix.md:17, 44` | Корень mindmap «UAP engineering hypotheses» — категориальная ошибка (это семейства антигравитационного фольклора); «Morgan/NRGscapes» отсутствует во всех реестрах | Переименовать в «Propulsion-claim families under audit»; убрать неопознанную ссылку |
| V19 | `knowledge/case-studies/*.md` (все разделы «Источники»), `patent-corpus.md:399`, TSV REF-010,011,013–016, `course-source-map.tsv` SRC-001…007, 009, 010 | Пути в submodule `knowledge/uap-reverse-engineering-study` (не инициализирован, ssh к приватной организации). Для студента и внешнего рецензента 6 кейсов и 6 REF непроверяемы | Для каждого — публичный эквивалент (раздел A) |
| V20 | `M03-L02:121` | «Atmospheric entry filter»: фрагмент, «упавший с неба», не обязан пройти гиперзвуковой вход (обломок самолёта, шара, спутника на терминальной скорости) — фильтр логически неверен | Переформулировать как «если утверждается вход из космоса — должны быть абляционные признаки» |

### 2.3. Стоит поправить

- `labs/LAB-12…`, `labs/README.md:81`, `article-patent-lab-matrix.md:72` — «Horzhavy» → Hořava (не исправлено с прошлого ревью).
- `M02-L01:55` — «Дальнодействие — главная переменная» (range = дальность); `M02-L02:102` «три клика ВМФ» → «клипа»; `M02-L02:71` «statellites»; `M03-L01:127` «contaminated» в русской фразе; `M06-L02:91` — иероглифы «证据» в русском тексте (артефакт генерации); `M04-L02:117` заголовок «six ceilings / Пять потолков».
- `M01-L02:116` — путь `sources/archive/gimbal-clip.mp4` в шаблоне выглядит как реальный, но не существует; пометить как шаблон.
- `M03-L01:88` — расшифровка AIT «Aerospace Identity Threshold (course term)» vs `module.yaml` «advanced aerospace transport» vs `classification-ladder.md` «AIT candidate» — единый глоссарий.
- `M03-L01:50–51` — функция `a_perp = ω·R/dt` семантически «v/dt», а не производная угловой скорости; прокомментировать допущение Δω ≈ ω.
- `M03-L02:103` — «~800–1000 radiosondes/day» (≈900 станций × 2 запуска ≈ 1 800; требует сверки).
- `M01-L04:52` vs `:107` — порог рентгена «10–20 кВ» vs «~15 кВ».
- `knowledge/claims/chrono.yaml:21, 61` — опечатки `alternative_explanions`, `PLANNIBLE`; `CLAIM-CHRONO-0010` grade B за «absence of positive reproduction» — отсутствие публикаций не является рецензируемым источником; корректно: «null by default, grade n/a».
- `knowledge/case-studies/bob-lazar…:13` «синтез 2004» vs `element-115…:11` «2003» — эксперимент 2003, публикация 2004.
- `knowledge/case-studies/eg-g-corporate-lineage-patents.md:28` — «HSP-сканы ролевого класса руководителей»: перцептивные «сканы» реальных людей; сам файл фиксирует диффамационный риск — удалить упоминание.
- `.asrp/enhanced-standard.md:723–727` — заметка про 404 на `nasa.gov` устарела (TSV уже `science.nasa.gov`).
- `.asrp/context.md:88` — обрезанная цитата README (артефакт генерации).
- `docs/reports/GAP_ANALYSIS.md:9, 15` — «EmDrive closed by 1/c» (урок M04-L02 сознательно отказался от этой формулировки), «12 lessons are 752-word stubs» (устарело).
- `docs/curriculum/RESEARCH_TO_CURRICULUM_MATRIX.md` — ссылки на несуществующие уроки M3-L09, M4-L13…L18, M5-L21, M6-L22…L24, M5b (план «24 урока»). Пометить как план или удалить.
- `sources.yaml:302–309` — `local-war-pursue-context` с url `https://www.war.gov/News/Releases/` — требует сверки (домен).
- `labs/article-patent-lab-matrix.md:65–66` — Tajmar 2004 и Bahder/Fazi «reference-needed», хотя LAB-01 их уже цитирует.
- `labs/LAB-03:84` — `i = 2πfCV` для прямоугольных импульсов — синусоидальная аппроксимация; пиковый ток задаётся фронтом C·dV/dt.
- `knowledge/engineering/patents/patent-corpus.md` — нет контрольной группы «нормальных» патентов (ионные двигатели, MEMS-гироскопы, EHD-вентиляторы), чтобы студент видел, как выглядит патент с работающей физикой.
