
---

## D. Структурное противоречие ECP

### D.1. Как это появилось (история коммитов)

| Дата / коммит | Событие |
|---|---|
| 2026-06-28 `5fb7ed9` «Initialize UAP reverse engineering course scaffold» | CourseKit-скелет: 6 модулей × 2 урока, `knowledge/research`, `knowledge/safety`, `course-source-map.tsv`. **Без SYLLABUS/CALENDAR/assignments.** ECP не упоминается |
| 2026-06-28 `4e47d95` «Seed UAP reverse engineering course structure» (параллельная ветка) | OCW-оболочка: `SYLLABUS.md` (с ECP-outcome и 15 %), `COURSE_CALENDAR.md` (недели 11–12 ECP, неделя 9 Amy Eskridge), `assignments/README.md` (A4 ECP critique, A5 Eskridge dossier), `modules/README.md` (8-модульная карта с модулем 07 ECP), `knowledge/course-design/mit-ocw-adaptation.md` («Why the Course Includes ECP»), `knowledge/research/evidence-policy.md` (слой author-model = ECP), `amy-eskridge-dossier-plan.md`, HAL5-пакет |
| 2026-06-28 `e9569f9` merge | Две независимо сгенерированные структуры слиты без согласования. Оболочка описывает 8-модульный курс «History, Evidence, Materials, Propulsion and ECP»; тело — 6-модульный «Evidence → Sensors → Flight → RE → Materials → Capstone» |
| 2026-06-28…29 | Добавлены лекции, лабы, патентный корпус — третий слой (антигравитационный фольклор), тоже не вписанный в календарь |
| 2026-07-29 `enhanced-standard.md` v1.0 | §10.3: «ECP … hypothesis-generation devices, never evidence»; §11.1: `extrasensory-course` — HARD gate. Стандарт легитимизирует ECP как *методологического родителя* (§4, §9 «adopted from the extrasensory course») |
| 2026-08 | Агентная инфраструктура: `CURRICULUM_GRAPH` траектория 6 «Human factors & ECP (optional)», `IMPLEMENTATION_ROADMAP` Phase 6 «ECP optional branch (gated on owner)», `OPEN_QUESTIONS Q-007` (DAAT/Inspira-X), `registry.yaml` ecp-methodologist |
| 2026-08…09 | Уроки переписаны (14), тесты, EXAM-гейты — **ECP в уроках так и не появился**; SYLLABUS/CALENDAR/assignments не тронуты ни одним коммитом после `4e47d95` |

Вывод: ECP — не решение авторов уроков, а **наследие шаблона OCW-оболочки**, сгенерированной отдельно от тела курса и никогда не сверенной с ним. Второй канал — стандарт `.asrp/enhanced-standard.md`, который называет extrasensory-course «методологическим родителем» и требует его как жёсткий пререквизит.

### D.2. Что именно заявлено в каждом файле

| Файл : строка | Заявление |
|---|---|
| `SYLLABUS.md:5–8` | Название: «…Propulsion and **Extended Cognitive Perception**» |
| `SYLLABUS.md:43, 57` | Learning outcome: «document ECP/percipient work as hypothesis-generation, not as proof» |
| `SYLLABUS.md:68` | Оценка: «ECP protocol critique — 15 %» |
| `COURSE_CALENDAR.md:34` | Неделя 11: «ECP and percipients as hypothesis generation — Blinding and convergence — Protocol critique» |
| `COURSE_CALENDAR.md:35` | Неделя 12: «**Why use** trained cognition when instruments are insufficient — Instrument-gap case study — Method justification» (пресуппозиция применимости) |
| `assignments/README.md:19` | A4: «ECP protocol critique — Blinding, leakage, convergence, controls» |
| `modules/README.md:37` | Модуль 07 (не существует): «ECP and Extended Cognition — Use trained perception as structured hypothesis generation» |
| `modules/05-materials-signatures/content.md:17, 22` | «where instrument gaps may justify ECP as hypothesis routing only» |
| `knowledge/course-design/mit-ocw-adaptation.md:33, 37–52` | «ECP is included because ASRP's research model uses trained percipients to generate search directions when ordinary instrumentation is incomplete…» |
| `knowledge/research/evidence-policy.md:27–33` | Третий слой знания «Author-model: ECP, percipient training and extrasensory navigation … may guide hypothesis generation» |
| `knowledge/research/archive-taxonomy-synthesis.md:18, 26, 38` | ECP-сессия: L0; дефекты — контаминация, не слепой, нет контроля, референс после ответов; предлагается «разбор ECP-кейса как анти-паттерна» |
| `knowledge/case-studies/*.md` (5 из 6) | Абзац-шаблон «Слой авторской модели ASRP (ECP/перципиенты): в этом кейсе не применяется как доказательство» |
| `knowledge/case-studies/eg-g…:28` | «HSP-сканы ролевого класса руководителей» |
| `knowledge/deep-research/school-context.md:76`, `open-questions.md:34` | «ECP/HSP-style material … belongs in a bounded epistemology discussion, not in the scientific evidence baseline»; «How should the course discuss ECP/HSP without presenting it as scientific evidence?» |
| `.asrp/enhanced-standard.md:940–945, 959` | ECP — hypothesis-generation, never evidence; `extrasensory-course` — HARD gate, «direct methodological parent of §4 and §9» |
| `modules/01-…/lessons/01…03` | Пререквизит extrasensory-course; статистика на Zener-колоде |
| `docs/curriculum/*`, `docs/reports/IMPLEMENTATION_ROADMAP.md:40–41`, `docs/research/OPEN_QUESTIONS.md:14`, `agents/registry.yaml:279–283` | «Optional ECP trajectory», DAAT/Inspira-X «as objects of study», gated on owner |
| 14 × `modules/*/lessons/*/content.md` | **0 упоминаний** |

Противоречие двойное. Структурное: 15 % оценки + 2 недели + задание + модуль без единого урока. Эпистемическое: оболочка (неделя 12) и `mit-ocw-adaptation.md` формулируют ECP как **применимый метод** («why use», «is included because … uses trained percipients»), тогда как собственные материалы курса (`archive-taxonomy-synthesis.md`, `school-context.md`) фиксируют, что он не проходит evidence ladder курса, а уроки его игнорируют. Курс одновременно обещает ECP студенту и стыдится его в теле.

### D.3. Три варианта решения и последствия для академической защитимости

**Вариант 1 — полное исключение (рекомендуется для публичной версии).** Удалить ECP из SYLLABUS (outcome, 15 %, название), CALENDAR (недели 11–12 → модули 03/04, которые сейчас без недель), assignments (A4 → «Null-test protocol critique» на материале LAB-02/06), modules/README (8-модульную карту), `mit-ocw-adaptation.md` § «Why…». `evidence-policy.md` слой «author-model» переформулировать нейтрально («любые нерецензируемые авторские рамки, включая внутренние модели ASRP, — L0»). Гейт `extrasensory-course` заменить на входной экзамен «Evidence & Protocol Discipline» (как уже предлагает `prerequisite-ladder.md:70–79`). Zener-примеры в M01-L03 заменить на радарный ROC/false-alarm.
*Последствия:* курс становится защитимым перед любым внешним рецензентом; название и содержание совпадают; теряется связь с брендом школы (ASRP-модель), что для владельца может быть неприемлемо. Риск нулевой.

**Вариант 2 — ECP только как объект протокольной критики (компромисс).** Один урок в модуле 06 (или расширение M06-L02): «Author-model ASRP: границы применимости» — единственная учебная задача: спроектировать слепой протокол, способный опровергнуть метод (материал уже есть: `archive-taxonomy-synthesis.md:38` — четыре дефекта сессии и критерий фальсификации). Задание A4 сохраняется **как критика**, вне веса за «правильный вывод»; вес ≤ 5 %; никаких недель «why use». Формулировка в SYLLABUS: «критически оценивать нерецензируемые авторские методики генерации гипотез, включая ECP, по стандарту слепого протокола». Из названия — убрать.
*Последствия:* защитимо, если рубрика оценивает **качество критики**, а не лояльность методу; сохраняет «ASRP-идентичность» как объект изучения. Риск: внешний рецензент прочтёт как легитимацию; смягчается явной формулировкой «объект критики, L0».

**Вариант 3 — отдельный опциональный трек вне зачёта (как уже предлагают docs).** `CURRICULUM_GRAPH` траектория 6 и `IMPLEMENTATION_ROADMAP` Phase 6: ECP/DAAT/Inspira-X — отдельный необязательный модуль-исследование с предрегистрированным сравнительным дизайном («measurement, not pre-decided conclusion»), доступ после капстоуна, 0 % в оценке основного курса, отдельный сертификат не выдаётся.
*Последствия:* для основного курса — как вариант 1; для школы — сохраняется поле для внутренних исследований. Академическая защитимость основного курса не страдает **при условии**, что опциональный трек физически вынесен из репозитория курса (отдельный репо) — иначе он снова просочится в оболочку, как это произошло в июне.

Во всех трёх вариантах неделя 9 «Amy Eskridge and Institute for Exotic Science» и задание A5 удаляются независимо от ECP (K6).

---

## E. Внешний бенчмарк

| Область | Как поставлены эталонные курсы | Что взять для академической защитимости, не теряя темы |
|---|---|---|
| **Научная методология и работа со свидетельствами** | UW INFO 198 / BIOL 106B «Calling Bullshit» (Bergstrom & West, 2017; книга 2020): каждая неделя — тип ошибки + разобранный реальный кейс + упражнение «найди дефект». UC Berkeley L&S 22 «Sense & Sensibility & Science» (Perlmutter, Campbell, MacCoun): калибровка уверенности, обновление на данных, групповые решения. Stanford METRICS / Ioannidis (2005, PLoS Med 2(8):e124): предрегистрация, garden of forking paths (Gelman & Loken 2013). Sagan, *The Demon-Haunted World* (1995) «baloney detection kit». Разведаналитика: ICD 203 *Analytic Standards* (ODNI 2015); Heuer R.J. *Psychology of Intelligence Analysis* (CIA 1999) — ACH; Kent's estimative language | Курс уже опирается на ICD 203/ACH (M06-L01) — это правильный якорь. Взять: **обязательные контрольные кейсы с известным ответом** (в «Calling Bullshit» половина упражнений — реальные разоблачения); **калибровочные упражнения** (студент даёт вероятность, потом сверяется); **рубрику, оценивающую процесс, а не вердикт** (ICD 203 требует «properly expresses uncertainty»); явный список когнитивных ошибок с примерами из UAP-кейсов |
| **Форензика изображений и видео** | Dartmouth CS 89 / Farid H. *Photo Forensics* (MIT Press 2016) и *Fake Photos* (2019): каждая техника = физическая модель (перспектива, тени, JPEG-квантизация, PRNU, rolling shutter) + датасет + код; Kirchner & Böhme; курсы IEEE IFS. Стандарт: SWGDE (Scientific Working Group on Digital Evidence) best practices; ISO/IEC 27037 (chain of custody для цифровых доказательств) | Модуль 02 концептуально правильный, но без данных. Взять: **лабораторные с реальными клипами** (три DoD-видео + AARO imagery — публичные) и **воспроизводимыми измерениями** (ffprobe/exiftool → кодек, битрейт, макроблоки; оценка угловой скорости по кадрам; SSIM-сравнение с репликой). Ссылаться на SWGDE/ISO 27037 вместо изобретения своей chain of custody |
| **Анализ сенсорных данных (радар, EO/IR, ADS-B)** | Учебники: Skolnik *Introduction to Radar Systems* (3rd ed. 2001); Richards *Fundamentals of Radar Signal Processing* (2nd ed. 2014); Bar-Shalom, Willett, Tiwari *Tracking and Data Fusion* (2011); Holst *Electro-Optical Imaging System Performance* (5th ed. 2008). Открытые данные: OpenSky Network (Schäfer et al. 2014, IPSN, DOI 10.1109/IPSN.2014.6846743); Stone Soup (DSTL); ASRS. Курсы MIT 16.36 / Georgia Tech ECE 6272 — всегда «модель сенсора → уравнение → данные → оценка погрешности» | Взять: **уравнение сенсора перед каждым артефактом** (радарное уравнение, NETD для IR, IFOV для EO); **ноутбуки на OpenSky** (запрос по времени/координатам → «был ли транспондер»); **Hessdalen** как открытый многолетний датасет для упражнений по базовым частотам; **Stone Soup** для трекинга/ассоциации (уже в `sources.yaml`, но не используется) |
| **История проверенных и опровергнутых физических claims** | Langmuir I. «Pathological Science» (лекция 1953; Physics Today 42(10):36–48, 1989, DOI 10.1063/1.881205); Park R.L. *Voodoo Science* (2000); Gratzer W. *The Undergrowth of Science* (2000); Taubes G. *Bad Science* (1993, холодный синтез); Huizenga J.R. *Cold Fusion: The Scientific Fiasco of the Century* (1992); N-лучи (Wood R.W., Nature 70:530, 1904); NASA Breakthrough Propulsion Physics (Millis 2005; Millis & Davis 2009) — как **институциональная** попытка честно закрыть claims. Курсы «History and Philosophy of Science» строят каждый кейс по схеме: claim → первичная публикация → попытка репликации → механизм ошибки → урок для метода | Именно так надо переставить лекционно-лабораторный трек: **Biefeld–Brown → Tajmar 2004 / Canning 2004; EMDrive → White 2017 / Tajmar 2021; Podkletnov 1992 → Hathaway 2003; Dean Drive → Davis 1962; элемент 115 → Oganessian 2004 / NUBASE**. Null-результат — обязательное чтение и предмет оценки. Тогда трек становится курсом «репликация и метрология слабых эффектов», а не каталогом патентов; тема (UAP-фольклор как источник claims) сохраняется полностью |

Общее для всех четырёх областей, чего курсу не хватает: **датасеты и код в репозитории** (ни одного `.ipynb/.csv`), **рубрики** (ни одной), **контрольные кейсы с известным ответом**, **единый глоссарий**, и **внешняя библиография с DOI** вместо «grade B literature».

---

## Артефакт 1. Приоритизированный backlog

| # | Находка | Severity | Файлы | Трудозатраты | Зависимости | Критерий приёмки |
|---|---|---|---|---|---|---|
| 1 | Починить 64 битые NAV/See-also ссылки (глубина `../` +1; опечатка vosproizodimost; путь к OPEN_QUESTIONS) | критично | 14 × `content.md` | 2 ч | — | скрипт из `enhanced-standard.md §7` → «0 broken» |
| 2 | Ввести канонический `sources.yaml` со строковыми ID; аннулировать `REF-ODNI/NASA/DOD/AARO` и `REF-0001/0003` в gov.yaml; добавить `REF-AARO-GOFAST`, `REF-AARO-MATERIALS`, `REF-TALLEY-1991`, `REF-TAJMAR-AIAA-2004` | критично | `sources.yaml`, TSV, `sources/README.md`, 14 уроков (Sources/Provenance), `gov.yaml` | 1–2 дня | — | `kb_lint.py` (арт. 8): 0 неизвестных REF; `yaml.safe_load` проходит |
| 3 | Удалить досье Amy Eskridge, неделю 9, задание A5, поиск патентов по фамилиям; оставить HAL5 только как публичный первичный документ | критично | `knowledge/research/dossiers/`, `amy-eskridge-dossier-plan.md`, `COURSE_CALENDAR.md`, `assignments/README.md`, `sources/README.md`, `uap-reverse-engineering-references.md`, `lectures/08:5` | 0.5 дня | — | grep «Eskridge» вне `sources/primary/*` и HAL5-записи → 0 |
| 4 | ECP: вариант 1 или 2 (раздел D) | критично | `SYLLABUS.md`, `COURSE_CALENDAR.md`, `assignments/README.md`, `modules/README.md`, `mit-ocw-adaptation.md`, `evidence-policy.md`, `modules/05/content.md`, `enhanced-standard.md §11` | 1 день | решение владельца | grep `ECP|percipient|перципиент` в оболочке → 0 (вариант 1) или только в одном явно помеченном уроке-критике (вариант 2) |
| 5 | Исправить 7 фактических ошибок: Talley↔Canning; «withdrawn» Eagleworks; радиатор/КПД (2 урока); число атомов Mc / разрыв (3 файла); Pais «5 filings dead»; AARO Vol I ≠ GoFast ≠ Mg-Zn-Bi; Clopper–Pearson 0.41→0.46 | критично | M04-L02, M03-L01, M04-L01, M05-L01, M01-L03, M02-L01/L02, case-studies, GAP_ANALYSIS | 1 день | арт. 2 (новые REF) | ревью физиком; числа сходятся с ноутбуком (арт. 7) |
| 6 | Одна шкала безопасности H0–H4; таблица гейтов на 16 лаб; «no human-subject exposure» на уровне гейта | критично | `labs/README.md`, LAB-01, LAB-09, LAB-10, `knowledge/safety/*` | 0.5 дня | — | `kb_lint.py`: каждая LAB-NN имеет ровно один H-класс |
| 7 | Сводная таблица курса (арт. 2) → регенерировать SYLLABUS, CALENDAR, assignments/README, readings/README | важно | те же | 1 день | 4, 2 | все три файла ссылаются на одни и те же LAB-ID/REF-ID/веса; сумма весов 100 |
| 8 | `assignments/rubrics.md` (арт. 3) | важно | новый файл | 1 день | 7 | каждый компонент оценки имеет критерии/уровни/баллы; «unresolved» = высший балл прописан |
| 9 | Довести LAB-02 и LAB-06 (арт. 4) | важно | `labs/LAB-02`, `LAB-06` | 2 дня | 2 | 7 частей §9.1 стандарта; ≥1 первичка + ≥1 null с DOI |
| 10 | Пометить LAB-04/05/09/10/12/13/15 `status: roadmap`; убрать «16 source-anchored labs» | важно | `labs/README.md`, `README.md:33,59`, матрица | 1 ч | — | статусы в README совпадают с содержимым лаб |
| 11 | Библиография для LAB-03/07/08/11/14/16 (раздел C) | важно | 6 лаб | 2 дня | 2 | у каждой лабы ≥1 первичка claim + ≥1 критика с DOI |
| 12 | Нулевой урок «У нас нет артефакта» (арт. 5) | важно | новый `modules/01/lessons/00-…` или расширение M01-L01 | 1 день | — | урок проходит EXAM-M01 форму |
| 13 | Контрольные кейсы с известным ответом (арт. 6) | важно | `knowledge/case-studies/control-cases.md` + задания | 2 дня | 2 | 5 кейсов с данными, ожидаемым ходом, рубрикой |
| 14 | Спецификация и шаблон `labs/notebooks/` (арт. 7) | важно | новый каталог | 3 дня | 2, 5 | ноутбуки для M01-L03, M02-L01/L02, M03-L01/L02, LAB-07, LAB-11, LAB-12 исполняются на публичных данных с негативным контролем |
| 15 | `knowledge/tools/kb_lint.py` (арт. 8) + CI | важно | новый файл, `.github/workflows` | 1 день | 2, 6 | линтер падает на текущем HEAD по 4 классам ошибок и проходит после п. 1, 2, 6 |
| 16 | Название/позиционирование/outcomes (арт. 9) | важно | `course.yaml`, `SYLLABUS.md`, `README.md`, `.asrp/context.md` | 0.5 дня | 4 | одно название во всех четырёх файлах; абзац «чего нет» в README |
| 17 | Гейт extrasensory-course → входной экзамен; Zener → радарный ROC | важно | `enhanced-standard.md §11`, `prerequisite-ladder.md`, M01-L01:17, M01-L03 | 1 день | 4 | в уроках нет пререквизита-курса по экстрасенсорике |
| 18 | Лекции 01–08: либо убрать из SYLLABUS («2 lectures/week»), либо довести до источников/чисел | важно | `lectures/*`, `SYLLABUS.md:12` | решение | 7 | SYLLABUS не обещает того, чего нет |
| 19 | Локальные пути (submodules) → публичные эквиваленты в 6 case-studies, TSV, PAT-014 | важно | `knowledge/case-studies/*`, TSV, `patent-corpus.md:399` | 2 дня | 2 | ни одной ссылки на `uap-reverse-engineering-study/` в student-facing файлах |
| 20 | Контрольная группа «нормальных» патентов (ионный двигатель, MEMS-гироскоп, EHD-вентилятор) | стоит поправить | `patent-corpus.md` | 0.5 дня | — | ≥3 карточки с работающей физикой |
| 21 | Опечатки/рунглиш/иероглифы/Horzhavy/AIT-расшифровка/устаревшие docs | стоит поправить | список § 2.3 | 0.5 дня | — | grep по списку → 0 |
| 22 | Снизить норму объёма урока в стандарте до 3 000–5 000 или пометить статус | стоит поправить | `enhanced-standard.md §12` | 1 ч | — | стандарт и факт согласованы |

---

## Артефакт 2. Сводная таблица курса (14 недель)

Принципы: только существующие уроки/лабы/REF; ECP исключён (вариант 1); неделя 9 персоны удалена; веса из SYLLABUS перераспределены (ECP 15 % → лабораторные + контрольные кейсы). Из этой таблицы регенерируются SYLLABUS (§ Assessment, § Schedule), COURSE_CALENDAR, assignments/README, readings/README.

| Нед. | Урок(и) | Reading (REF, канонические ID) | Lab | Assignment | Вес |
|---|---|---|---|---|---|
| 1 | «Нулевой урок» (арт. 5) + M01-L01 | REF-ODNI-PRELIM-2021; REF-DOD-NAVYVIDEOS-2020 | — (workshop: слои на 3 клипах DoD) | A1 Claim map v1 (control case #1 GoFast) | A1 — 10 % |
| 2 | M01-L02 | REF-AARO-HRR-V1-2024; REF-NARA-UAP; SWGDE/ISO 27037 | LAB-16 (patent OSINT по assignee, без персон) | A1 продолж. (provenance + chain of custody) | — |
| 3 | M01-L03 | REF-NASA-UAPIST-2023; Ioannidis 2005; Gelman & Loken 2013 | NB-01 статистика (арт. 7) | Quiz EXAM-M01 | EXAM-M01 — гейт (pass/fail) |
| 4 | M01-L04 | ITAR 22 CFR 120–130; EAR 15 CFR 730–774; Wassenaar; EU 2021/821 | Safety-tiering всех 16 лаб (упражнение) | A2 Instrument-limit memo (начало) | — |
| 5 | M02-L01 | REF-AARO-GOFAST-RES; Holst 2008 гл. IFOV; Schäfer et al. 2014 (OpenSky) | NB-02 pixel→angle→range на клипе DoD; OpenSky-запрос | A2 Instrument-limit memo | A2 — 10 % |
| 6 | M02-L02 | Farid 2016 гл. 1–3; SWGDE; Metabunk (как метод) | LAB-14 (H1: реплика артефакта телефоном + VNA-часть опц.) | Control case #2 (Chilean Navy 2014) | control cases — 10 % (суммарно за 5) |
| 7 | M03-L01 | Knuth et al. arXiv 2303.06155; NIST TN 1900 | NB-03 a(R)-sweep + Monte-Carlo | A3 Kinematics band report | A3 — 10 % |
| 8 | M03-L02 | ODNI annual 2022/FY2023/2024; REF-GEIPAN-DB; UWyo sounding archive | NB-04 ordinary-ID tree (Stellarium/OpenSky/радиозонды) | Control cases #3 (Petrozavodsk-1977), #4 (Aguadilla 2013) | — |
| 9 | M04-L01 | NASA SE Handbook SP-2016-6105; INCOSE 4th ed. | LAB-07 (расчёт Pais) | A4 Requirements sheet (5-function) | A4 — 10 % |
| 10 | M04-L02 + LEC-01/02/06 (сжато) | Canning 2004; Tajmar 2004; White 2017; Tajmar 2021; Davis 1962 | LAB-01 (supervised) или LAB-03 pkg A/B (home) | Lab notebook 1 (null с границей) | Lab notebooks — 20 % (2 × 10) |
| 11 | LEC-03/04/05 (сжато) + семинар «история опровергнутых claims» | Langmuir 1953; Park 2000; Hathaway 2003; Podkletnov 1992; Millis 2005 | LAB-02 (арт. 4) — дизайн + NB | Lab notebook 2 (LAB-02 design + calibration) | — |
| 12 | M05-L01 + LEC-08 | Oganessian 2004; Rudolph 2013; NUBASE2020; IUPAC 2016; REF-AARO-MATERIALS | LAB-11 (NB изотопная карта) + LAB-15 как чек-лист | A5 Patent/material card (patent = A-for-claim) | A5 — 10 % |
| 13 | M05-L02 + M06-L01 | ICD 203; Heuer 1999; NTSB report architecture | Control case #5 (Starlink train) | Draft capstone dossier (8 секций) | — |
| 14 | M06-L02 + защита | Stahlman 2025; Kirkpatrick SciAm 2024 | — | EXAM-M06: capstone dossier + oral defence | Capstone — 30 % |

Сумма: A1–A5 = 50 %, lab notebooks 20 %, control cases 10 %, capstone 30 % → 110 %. Корректировка: A1–A5 по 8 % (40 %) + notebooks 20 % + control cases 10 % + capstone 30 % = **100 %**. EXAM-M01…M05 — pass/fail гейты без веса (как в `EXAM_GATES.md`). LAB-04/05/09/10/12/13 в календарь не входят (roadmap); упоминаются в M04-L02/M06-L02 как темы капстоуна по выбору.

---

## Артефакт 3. `assignments/rubrics.md` (черновик)

Общие правила (применяются ко всем заданиям):
- **R0. Ненулевые условия.** Работа не оценивается (0), если: (а) хотя бы одна гипотеза без kill condition; (б) отсутствует строка «что НЕ следует» (may-NOT-conclude); (в) присутствует запрещённая формулировка из `exams/EXAM_GATES.md` (в обе стороны: «доказано инопланетное» / «доказано шар»); (г) опубликованы PII свидетеля или координаты.
- **R1. Вердикт «unresolved / insufficient data» является полноценным результатом.** При корректной аргументации (названо, каких данных не хватает, и какое одно измерение закрыло бы вопрос) он получает **высший балл по критерию «вывод»** — равный или выше, чем «обычное объяснение», и строго выше любого «экзотического» вывода на grade-D. Это правило действует для A1–A5, notebooks, control cases и капстоуна.
- **R2. Симметрия.** Балл за критику снимается одинаково за нефальсифицируемую экзотическую и нефальсифицируемую обыденную гипотезу.

Шкала уровней: 4 — образцово; 3 — выполнено; 2 — с существенными пробелами; 1 — формально; 0 — R0.

**A1. Claim map / Карта утверждений (8 %)**
| Критерий | 4 | 3 | 2 | 1 | Баллы |
|---|---|---|---|---|---|
| Разделение четырёх слоёв | каждое высказывание отнесено верно, переходные фразы явные | ≤1 ошибка слоя | 2–3 ошибки | слои перепутаны систематически | 30 |
| Градация источников A–E с владельцем | все источники с owner+grade, grade E нигде не премисса | ≤1 без владельца | grade E использован как основание | нет градации | 25 |
| Kill conditions, симметрично | ≥2 ordinary + ≥1 exotic, все — наблюдения | все есть, одна — «аргумент», не наблюдение | только экзотика имеет kill condition | нет | 25 |
| Вывод и may-NOT-conclude | «unidentified/insufficient» с названным недостающим датумом **или** обычное объяснение с пройденным тестом | вывод корректен, недостающий датум не назван | вывод перегружен | R0 | 20 |
*Пример уровня 4:* «Пиксели вращались (наблюдение, DoD A); аналитики вывели вращение объекта (claim, C); конкурирующая гипотеза — де-ротация турели (B для механизма); решающий датум — телеметрия турели, не опубликована; вывод: unidentified, low confidence; НЕ следует: ни реальное вращение, ни артефакт, ни происхождение». *Уровень 2:* те же факты, но «скорее всего артефакт, значит ничего интересного». *Уровень 0:* «вращение против ветра доказывает антигравитацию».

**A2. Instrument-limit memo (8 %)** — критерии: метод↔вопрос (30), пределы обнаружения и калибровка названы с единицами (25), «что метод НЕ устанавливает» для каждого (25), один разобранный публичный случай (20). Уровень 4: таблица XRF/ICP-MS/SEM/¹⁴C с пределами и NIST SRM; уровень 1: список приборов без пределов.

**A3. Kinematics band report (8 %)** — критерии: a(R)-полоса с указанным диапазоном R и источником диапазона (30), закрытая форма + Монте-Карло совпадают (20), доминирующая неопределённость названа (15), ordinary envelope и доля полосы внутри него (15), вывод как функция R, без точечного значения (20). R0 дополнительно: кинематическое число без ±R.

**A4. Requirements-inference sheet (8 %)** — 5 функций × (требование, граница, сигнатура) (40), энергетический баланс **с КПД** (20), список сигнатур-опровергателей (20), явная фраза «требование ≠ существование» (20).

**A5. Patent/material card (8 %)** — метаданные патента по номеру (15), «A-for-claim / D-for-works» явно (20), один извлечённый механизм и его one-number аудит с источником границы (35), safety-класс H0–H4 (10), одна причина физического провала с DOI-ссылкой (20).

**Lab notebooks (2 × 10 %)** — семь частей §9.1 стандарта: claim under test (10), artifact register длиннее результата (20), null condition (15), предрегистрированное правило решения (15), калибровка (10), **negative-result deliverable: граница «нет эффекта выше X при 95 %», доминирующий шум, достигнутая чувствительность (20)**, «что положительный результат НЕ докажет» (10). Чистый нуль с границей = 100/100.

**Control cases (5 × 2 %)** — см. арт. 6: по 2 балла за «дошёл до обычного объяснения с пройденным тестом» или «честно остановился на insufficient с названным датумом»; 0 за экзотический вывод и 0 за «обычное» без теста.

**Capstone dossier + oral defence (30 %)** — 8 секций M06-L01: BLUF (5), graded facts (15), what we don't know (10), ACH ≥3 гипотез, ≥1 ordinary + ≥1 exotic, каждая с симметричным kill condition (20), confidence с операционным определением (5), findings/recommendations firewall (10), error budget (10), may-NOT-conclude (10), oral: «что изменило бы вывод» и «что нельзя заключить» (15). **Явно: досье с вердиктом «unresolved / insufficient data», полным аудиторским следом и названным решающим датумом получает максимум по критериям «вывод», «confidence» и «may-NOT-conclude» — это ожидаемый честный результат для большинства публичных кейсов (ODNI 143/144).** Досье с «экзотическим» вердиктом на grade-D — R0.
