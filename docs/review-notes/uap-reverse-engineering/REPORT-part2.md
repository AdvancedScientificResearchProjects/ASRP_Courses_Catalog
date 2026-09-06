
---

## A. Полный аудит четырёх реестров источников

Реестры: (1) `sources/README.md` — 21 `SRC-*`; (2) `knowledge/research/uap-reverse-engineering-references.tsv` — REF-001…016 + REF-0001…0084; (3) `knowledge/deep-research/sources.yaml` — 38 строковых id + те же REF-0001…0084; (4) `knowledge/source-materials/course-source-map.tsv` — SRC-001…010. Ниже — сводная таблица по **документам и коллекциям** (порталы-агрегаторы REF-0001…0017, 0024…0082 — это не источники, а базы поиска; сведены одной строкой в конце). Уровень — по `evidence-policy.md` (L0–L4) и градация документа A–E из уроков. «Кем цитируется»: L = уроки, LAB = лабы, LEC = лекции, CS = case-studies, D = docs.

| ID во всех реестрах | Что это | Тип | Уровень | Доступен | Кем цитируется | Вердикт |
|---|---|---|---|---|---|---|
| REF-001 / gov-nasa-uap-report / REF-0022 / (уроки: `REF-NASA`) | NASA UAP Independent Study Team Final Report, 2023-09-14 | официальный документ | L3 / A | URL science.nasa.gov (200) | L: все 14 | **Канон.** Один ID |
| REF-002 / gov-nasa-uap-page | NASA UAP portal | официальная страница | L3 / A | 200 | L | Вторичен к REF-001 |
| REF-003 / gov-aaro-home / REF-0018 (титул «Vol. I», url = главная) | AARO portal | официальная страница | L3 / A | robots-disallow | L, CS | Разделить: портал ≠ отчёт |
| REF-004 / gov-aaro-historical-v1 / (уроки: `REF-AARO`) | AARO Historical Record Report Vol. I, 2024-03-08 | официальный документ | L3 / A | PDF aaro.mil / media.defense.gov (403 ботам) | L: 16×, CS, D | **Канон.** Уроки приписывают ему GoFast и Mg-Zn-Bi — вынести в отдельные REF |
| — (нет ни в одном реестре) | AARO GoFast case resolution (2025; требует сверки) | официальный документ | L3 / A | aaro.mil/UAP-Cases | L: M02-L01, M02-L02, M03-L02 | **Добавить** `REF-AARO-GOFAST` |
| — (нет) | AARO materials analysis of alleged UAP specimen (Mg-Zn-Bi, ORNL; 2024; требует сверки) | официальный документ | L3 / A | aaro.mil | L: M01-L01, M02-L01, M05-L01/L02 | **Добавить** `REF-AARO-MATERIALS` |
| REF-005 / gov-dni-2024-annual | ODNI 2024 Consolidated Annual Report on UAP | официальный документ | L3 / A | 200 | никем | Канон для «annual» |
| REF-0020 / gov-dni-2021-prelim / (уроки: `REF-ODNI`) | ODNI Preliminary Assessment 2021-06-25 | официальный документ | L3 / A | PDF (200) | L: 10×, gov.yaml (как «REF-0001» — неверно) | **Канон.** Несущий факт 144/1/143 |
| gov-dni-2022-annual, gov-dni-2023-annual, REF-0021 | ODNI 2022 / FY2023 annual | официальные документы | L3 / A | 200 | никем | Добавить в readings недели 3 |
| REF-0023 / (уроки: `REF-DOD`) | DoD statement on release of Navy videos, 2020-04-27 | официальный документ | L3 / A | robots-disallow | L: 8× | **Канон** |
| gov-aaro-imagery, gov-aaro-resolved-cases | AARO Official UAP Imagery / Resolved cases | официальные коллекции | L3 / A | 200 | research-brief | Основа контрольных кейсов (артефакт 6) |
| REF-006 / archive-nara-uap, archive-nara-bluebook, archive-airforce-bluebook, archive-cia-ufo, archive-fbi-ufo | NARA UAP collection, Blue Book, CIA/FBI vault | официальные архивы | L2–L3 / A | 200 | research-brief | Годятся для недели 2 «История» |
| REF-007 / method-nasa-se-handbook | NASA SE Handbook (SP-2016-6105 Rev2) | справочник | L3 / A | 200 | M04 (без REF) | Канон для MBSE |
| REF-008 / method-nist-materials, method-nist-uncertainty | NIST Materials Characterization; NIST TN 1900 | справочник / стандарт | L3 / A | 200 | M05 (без REF) | Канон |
| REF-009 / science-galileo-* (4 записи) | Galileo Project; arXiv 2310.09035 (Watters et al.), 2111.06090 | программа / препринты | L2 / B-preprint | 200 | никем | Добавить в M02 как модель проспективного сбора |
| science-physical-constraints | Knuth, Powell, Reali et al., «Physical Constraints on UAP», arXiv 2303.06155 (2023) | препринт | L2 / B-preprint | 200 | никем | Ровно тема M03-L01 — добавить |
| science-stahlman-scoping-review | Frontiers in Psychology 2025, DOI 10.3389/fpsyg.2025.1543103 | рецензируемое | B | 200 | никем | M06-L02 (стигма) |
| method-data-fusion-handbook, method-stonesoup | Hall & Llinas (Routledge 2008); Stone Soup docs | справочник / open-source | B / инструмент | book/200 | никем | M02 (ноутбуки) |
| aviation-asrs, aviation-narcap, aviation-aiaa-uap-safety | ASRS; NARCAP; AIAA UAP committee | база / НКО / комитет | A / C / C | 200 | никем | ASRS — открытые данные для ноутбука |
| congress-house-2023/2024, media-ap-2023, media-reuters-2023, media-scientificamerican-kirkpatrick | слушания и пресса | официальная запись / пресса C / комментарий D | A / C / D | 200 | никем | Только контекст, не механизм |
| debunk-metabunk-pentagon-videos | Metabunk forum | форум-анализ | C (метод) / E (авторство анонимно) | 200 | M02-L02 (как «independent analysts, grade C») | Допустимо как **метод** с явной пометкой; не как авторитет |
| REF-010 / hessdalen-papers.md (лок.) | Hessdalen corpus | локальный путь | — | **отсутствует** | CS hessdalen | Заменить: Teodorani M., J. Sci. Explor. 18(2):217–251 (2004) — grade C/D (JSE не топовый венью); Strand E. Project Hessdalen reports hessdalen.org; Hauge B.G. 2010 Acta Physica Polonica A 118(6) (требует сверки) |
| REF-011 / nimitz-flir-analyses.md (лок.) | SCU Nimitz analyses | локальный путь | — | **отсутствует** | CS hessdalen-nimitz | Заменить: SCU, «A Forensic Analysis of Navy Carrier Strike Group Eleven's Encounter with an AAV» (2019, explorescu.org) — grade D (самопубликация); Mick West/Metabunk разборы — C |
| REF-012 / SRC-HAL5-2018-PDF / SRC-HAL5-2018-PROGRAM / SRC-008 | HAL5 talk PDF + event page (Eskridge, 2018-12-06) | первичная презентация | L2–L3 / D (для содержания) | локально + hal5.org | LEC-02, LEC-08, TM | Допустимо как **исторический survey фольклора**; недопустимо как основание лабы или лекции по физике |
| REF-013 / SRC-009 / SRC-ASRP-UAP-STUDY | Lazar archive (лок.) | локальный архив testimony | L1 / D | **отсутствует** | CS lazar, LEC-08 | Заменить публичными: интервью KLAS-TV (G. Knapp, 1989); Lazar & Knapp, *Dreamland* (2019) — D |
| REF-014 / SRC-010 / SRC-ASRP-DUBNA-115 | asrp.media интервью «Дубна…» | собственное медиа ASRP | L1 / C-D | 200 (asrp.media) | LAB-11, CS 115 | Недопустимо как **основание** LAB-11; допустимо как иллюстрация. Замена: Oganessian et al. 2004; Rudolph et al. 2013; NUBASE2020; IUPAC 2016 |
| REF-015 / SRC-006 | EG&G patents inventory (лок.) | локальный OSINT | L2 | **отсутствует** | LAB-16, CS eg-g | Заменить: SEC EDGAR 10-K (Amentum), USPTO PatentsView query по assignee |
| REF-016 / SRC-007 | Theoretical foundations archive (лок.) | локальный корпус гетеродоксной теории | L0 | **отсутствует** | никем | Удалить из реестра |
| SRC-001, SRC-002 | Arcanum12th / asrp.media корпуса (submodules) | внутренние | L0–L1 | **не инициализированы** | никем | Внутренний бэклог, не источник |
| SRC-003, SRC-004, SRC-005 | UAP study repo, taxonomy, publications corpus (лок.) | внутренние | — | **отсутствуют** | school-context | Внутренний бэклог |
| SRC-MUSHA-2008-JBIS | Musha T., JBIS 61(9):379–384 (2008) | статья (JBIS — рецензирование слабое; ZPF — спекуляция) | L1–L2 / C-D | ResearchGate (robots-disallow) | LAB-03 | Допустимо как **объект аудита**, не как основание; нужен парный критический источник (Tajmar 2004; Canning 2004) |
| SRC-BAHDER-FAZI-ASYM-CAP | Bahder & Fazi, ARL-TR-3005 / arXiv physics/0211001 (2003) | техотчёт | L3 / A (agency report) | 200 | LAB-01 | **Годен** |
| SRC-NASA-ASYM-CAP-PROP | Canning, Melcher, Winet, NASA/CR-2004-213312 | contractor report | L3–L4 / A | NTRS 200 | LAB-01 | **Годен** (ключевой вакуумный нуль) |
| SRC-IANCONESCU-BB-ANALYSIS | Ianconescu, Sohar, Mudrik, J. Electrostatics 69(6):512–521 (2011), DOI 10.1016/j.elstat.2011.07.004 (требует сверки); arXiv 1011.1393 | рецензируемое | L4 / B | 200 | LAB-01 | **Годен** |
| SRC-MARTINS-PINHEIRO-EHD, -DIAMETER | Martins & Pinheiro, arXiv 1008.0552, 1102.4253 (J. Electrostatics 2011; требует сверки) | рецензируемое | B | 200 | LAB-01 | Годен |
| SRC-TAJMAR-EM-GRAVITY-2024 | Tajmar, Kößling, Neunzig, arXiv 2402.15640 (2024) | препринт | B-preprint | 200 | LAB-01 | Годен; проверить публикацию |
| — (в LAB-01 без SRC-ID) | Tajmar M., AIAA J. 42(2):315–318 (2004), DOI 10.2514/1.9095 | рецензируемое | B | paywall | LAB-01 | **Годен**; внести в реестр |
| — (в LAB-01 без SRC-ID) | Fylladitakis, Theodoridis, Moronis, IEEE Trans. Plasma Sci. 42(2):358–375 (2014), DOI 10.1109/TPS.2013.2297173 (требует сверки) | рецензируемое (обзор) | B | paywall | LAB-01 | Годен |
| SRC-LINKEDIN-TWO-GRAVITY | LinkedIn Pulse, «Два вида гравитации…» (Скворцов) | блог | L0 / E | требует архива | LAB-12 | **Недопустим** как основание лабы. Замена: Hořava P., PRD 79, 084008 (2009), DOI 10.1103/PhysRevD.79.084008; Will C.M., Living Rev. Relativ. 17:4 (2014), DOI 10.12942/lrr-2014-4 |
| SRC-ELEMENTY-HORZHAVY-GRAVITY | elementy.ru научпоп | вторичный пересказ | L1 / C | 200 | LAB-12 | Допустим только как «введение»; основание — Hořava 2009 + Blas, Pujolàs, Sibiryakov PRL 104, 181302 (2010), DOI 10.1103/PhysRevLett.104.181302 |
| SRC-ATOMIC-ENERGY-ALT-GRAVITY-DM | atomic-energy.ru новость 2026-02-09 | новость | L1 / C | 200 | LAB-12 | **Недопустим** как основание. Замена: Milgrom M., ApJ 270:365 (1983), DOI 10.1086/161130; Famaey & McGaugh, Living Rev. Relativ. 15:10 (2012), DOI 10.12942/lrr-2012-10 |
| SRC-KOZYREV-SELECTED-WORKS | timashev.ru архив | любительский архив | L1–L2 / E (архив) | 200 | LAB-09 | **Недопустим** как единственное основание. Замена: Козырев Н.А. «Причинная или несимметричная механика в линейном приближении» (Пулково, 1958); Kozyrev N.A. in *Time in Science and Philosophy* (Prague: Academia, 1971) 111–132; Козырев Н.А. *Избранные труды* (ЛГУ, 1991); критика — Кругляков Э.П. *Учёные с большой дороги* (М.: Наука, 2001); Гинзбург В.Л., Бюллетень «В защиту науки» |
| SRC-FACTUALLY-AMY, -IES-EVIDENCE, -IES-LEGIT | factually.co (автоматизированный фактчек) | вторичный, статус неясен | L1 / C-D | 200 | dossier | Удалить вместе с досье (K6) |
| SRC-PAKISTAN-TODAY-2026, SRC-LOCALNEWS-2026 | таблоидная журналистика о «смертях учёных» | вторичный | L1 / D-E | 200 | dossier | **Недопустимы** в учебном курсе |
| SRC-EXTRASENSORY-COURSE | `../extrasensory-course` | локальный курс | — | **отсутствует** | M01-L02/L03 | Не источник |
| REF-0001…0017, 0024…0082 (порталы) | WIPO, Espacenet, Google Patents, USPTO, EPO, национальные ведомства, EDGAR, USAspending, Crossref, arXiv, OpenAlex, IEEE, AIAA, NTRS, DTIC, OSTI, пресса | базы данных / порталы | — (не источники) | смешанно | никем | Вынести в `source-families.yaml`; удалить 20+ дубликатов |
| REF-0083 | GEIPAN (CNES) | официальная база | L3 / A | 200 | M06-L01:134 («~3368 cases, ~3.3 % D» — требует сверки), gov.yaml | Годен; дать ссылку на статистику |
| REF-0084 | MUFON CMS | свидетельские отчёты | L1 / D | robots-disallow | M01-L01 (practical) | Годен как **объект** упражнений |
| REF-0056 = REF-0063 | Frolov/Chernobrov RU2003110067A (Google Patents) | публичная заявка | L3 / A-for-claim | 200 | LAB-10, PAT-014 | Годен; убрать дубль |

**Недопустимые как основание учебной лабы** (сводно): SRC-LINKEDIN-TWO-GRAVITY, SRC-ATOMIC-ENERGY-ALT-GRAVITY-DM (LAB-12); SRC-KOZYREV-SELECTED-WORKS как единственный (LAB-09); SRC-ASRP-DUBNA-115 как основание (LAB-11); SRC-MUSHA-2008-JBIS без парной критики (LAB-03); «ASRP Chernobrov archive» (LAB-10) и «EG&G inventory» (LAB-16) — локальные недоступные; HAL5-доклад как источник по электрогравитике (LEC-02). Замены — в колонке «Вердикт» и в разделе C.

**Правило для единого реестра:** канон — `knowledge/deep-research/sources.yaml`, поле `id` — неизменяемая строка вида `REF-<ORG>-<DOC>-<YEAR>` (`REF-ODNI-PRELIM-2021`, `REF-AARO-HRR-V1-2024`, `REF-NASA-UAPIST-2023`, `REF-DOD-NAVYVIDEOS-2020`, `REF-CANNING-NASA-CR-2004`, `REF-TAJMAR-AIAA-2004`…); поля: `type`, `grade`, `claim_level`, `url`, `doi`, `accessed`, `archive`, `does_not_establish`, `cited_by`. TSV и `sources/README.md` — генерируются из YAML скриптом (артефакт 8). Порядковые номера (`REF-001`, `REF-0001`) в новых текстах запрещены; старые — сохраняются как `aliases:` для обратной совместимости.

---

## B. Сквозная проверка ссылок REF в уроках

Факт: в текущей версии 14 уроков **нет ни одного `REF-NNN`**. Уроки после переписывания (`63c0f6c`) используют четыре символических идентификатора. История: в `d0b90e7` (2026-06-28) уроки цитировали `REF-001…012` по одной нумерации, TSV был перенумерован (прошлое ревью), затем уроки переписаны с символами — проблема сменилась с «ведёт не туда» на «не ведёт никуда».

| REF в уроке | Контекст употребления (примеры) | Что реально лежит под этим ID | Ведёт ли студента не туда |
|---|---|---|---|
| `REF-ODNI` (M01-L01:26,219; M01-L02:188; M03-L01:172; M04-L01:150; M06-L01:174) | ODNI 2021: 144/1/143 | **Отсутствует в реестрах.** Ближайшие: TSV REF-005 = ODNI **2024 annual** (другой документ); REF-0020 = ODNI 2021 preliminary (верный); sources.yaml `gov-dni-2021-prelim` | Линтер/студент по TSV найдёт REF-005 (2024) — не тот документ; числа 144/1/143 там нет |
| `REF-NASA` (M01-L01:151,220; M01-L03:155; M02-L01:157; M03-L01:173; M06-L02:142 и др.) | «deficit = data quality & calibration»; «stigma reduction» | Отсутствует. TSV REF-001 (верный документ), REF-0022 (url = портал, не PDF) | Ведёт в правильную сторону, но без ID |
| `REF-DOD` (M01-L01:159,221; M02-L01:158; M02-L02:148; M06-L01:72) | релиз видео 2020-04-27 | Отсутствует. TSV REF-0023 (url `defense.gov/…/2165713/`) | Верный документ, нет ID |
| `REF-AARO` (M01-L01:222; M02-L01:159 «GoFast parallax resolution»; M02-L02:147; M05-L01:162 «materials null»; M04-L01:150; M06-L01:174) | три разных утверждения: 80-летний нуль; разбор GoFast; Mg-Zn-Bi | Отсутствует. TSV REF-003 (портал), REF-004 (Vol. I), REF-0018 (титул Vol. I, url портал) | **Да, не туда:** GoFast и Mg-Zn-Bi не содержатся в Vol. I; студент, открыв Vol. I, не найдёт ни разбора параллакса, ни состава сплава |
| `REF-0001 (ODNI 2021)` — `knowledge/claims/gov.yaml:11` | CLAIM-GOV-0001, «несущий факт курса» | TSV REF-0001 = **WIPO PatentScope** | **Да** |
| `REF-0003 (AARO Historical Record Vol. I)` — `gov.yaml:28` | CLAIM-GOV-0003 | TSV REF-0003 = **Google Patents**; REF-003 = портал AARO | **Да** |
| `REF-005` — `docs/platform/CONTENT_SCHEMA.md:53` (пример provenance) | пример | ODNI 2024 annual | нейтрально |
| `REF-001…016` — `.asrp/enhanced-standard.md:164, 1173, 1181–1186` (примеры) | шаблон Sources | совпадает с TSV | ок |

**Восстановленная нумерация (правило «ID неизменяемы»):**

```
REF-ODNI-PRELIM-2021        ← уроки REF-ODNI; TSV REF-0020; yaml gov-dni-2021-prelim; alias REF-0001@gov.yaml (ошибка → исправить)
REF-ODNI-ANNUAL-2022        ← gov-dni-2022-annual
REF-ODNI-ANNUAL-FY2023      ← gov-dni-2023-annual
REF-ODNI-ANNUAL-2024        ← TSV REF-005; gov-dni-2024-annual
REF-NASA-UAPIST-2023        ← уроки REF-NASA; TSV REF-001, REF-0022; gov-nasa-uap-report
REF-DOD-NAVYVIDEOS-2020     ← уроки REF-DOD; TSV REF-0023
REF-AARO-HRR-V1-2024        ← уроки REF-AARO (только «80-летний нуль»); TSV REF-004, REF-0018; gov-aaro-historical-v1
REF-AARO-GOFAST-RES         ← НОВЫЙ; уроки M02-L01/L02, M03-L02 (параллакс GoFast)
REF-AARO-MATERIALS-MGZNBI   ← НОВЫЙ; уроки M01-L01, M02-L01, M05-L01/L02
REF-AARO-PORTAL             ← TSV REF-003; gov-aaro-home
REF-GEIPAN-DB               ← TSV REF-0083; M06-L01:134; gov.yaml CLAIM-GOV-0005
REF-HAL5-ESKRIDGE-2018      ← TSV REF-012; SRC-HAL5-*; SRC-008
REF-CANNING-NASA-CR-2004    ← SRC-NASA-ASYM-CAP-PROP; M04-L02 (вместо «Talley»)
REF-TALLEY-PLTR-1991        ← НОВЫЙ (M04-L02)
REF-TAJMAR-AIAA-2004        ← LAB-01 (без ID)
...
```
Старые номера сохраняются в поле `aliases`; линтер (артефакт 8) отвергает новые `REF-\d+` и любые ID, отсутствующие в `sources.yaml`.

---

## C. Аудит лабораторного трека

| Лаба | Первичный источник claim | Независимая критика / null-репликация | Достаточно для выполнения | Safety-гейт назначен | Вердикт |
|---|---|---|---|---|---|
| LAB-01 HV asymmetric capacitor | да: Brown US2949550A/US3187206A; Campbell US6317310B1 | да: Tajmar 2004; Canning et al. 2004; Bahder & Fazi 2003; Ianconescu 2011; Martins & Pinheiro; Tajmar 2024 | да (уровни стенда, контроли, графики, правила интерпретации, отчёт) | да (supervised; свои A–D) | **готова**; добавить DOI, унифицировать шкалу H0–H4 |
| LAB-02 torsion balance null | частично: Shawyer GB2399601A | нет («Eagleworks/EMDrive literature», «metrology papers» — плейсхолдеры) | нет (5 пунктов work package, нет протокола/критериев) | да (supervised) | **доработать** → артефакт 4 |
| LAB-03 Musha/Honda | да: Musha 2008 JBIS (Honda 1996 — только через Musha) | нет в лабе (Tajmar 2004 и Canning 2004 есть в LAB-01, но не привязаны) | да (параметры, пакеты A/B/C, pass/fail) | частично («home calc» — только расчётная часть) | **доработать**: добавить парную критику, пометить Honda как second-hand |
| LAB-04 Dean drive | да: Dean US2886976A | нет (плейсхолдеры) | нет | да (supervised) | **roadmap** |
| LAB-05 Wallace rotor | да: US3626605A/US3626606A | нет | нет | да | **roadmap** |
| LAB-06 cavity loss audit | да: Shawyer GB2399601A | нет («EMDrive reports») | нет | да | **доработать** (вместе с LAB-02) |
| LAB-07 Pais energy density | да: 3 патента | нет («GW detector literature») | частично (расчёт выполним) | да (home) | **доработать** (ноутбук) |
| LAB-08 Pais plasma/SC | да: 2 заявки | нет («fusion triple product references») | частично | да (home) | **доработать** |
| LAB-09 Kozyrev | нет (любительский архив timashev.ru) | нет («critical reviews») | нет | **нет** | **roadmap** |
| LAB-10 Frolov/Chernobrov | да: RU2003110067A; «ASRP archive» недоступен | нет | нет | **нет** (запрет human-subject только внутри лабы) | **roadmap** |
| LAB-11 Element 115 | нет первичного (asrp.media интервью; «JINR records», «Nuclear data tables» без ссылок) | n/a (научный консенсус и есть критика) | частично (таблица изотопов выполнима) | да (home) | **доработать** (ноутбук) |
| LAB-12 gravity theories | нет (LinkedIn, elementy, новость) | нет | нет | да (home) | **roadmap / переформулировать** |
| LAB-13 SC gravity | нет (имена без работ) | нет (Hathaway 2003 отсутствует) | нет | да (certified) | **roadmap** |
| LAB-14 metamaterial coupon | нет («textbooks») | n/a | частично (VNA-протокол выполним) | да (supervised) | **доработать** (реальная H1/H2 лаба) |
| LAB-15 material-analysis plan | нет (общие «workflows») | n/a | нет (дублирует M05-L01) | да (certified) | **roadmap / слить с M05-L01** |
| LAB-16 patent OSINT | нет (лок. EG&G inventory) | n/a | частично | да (home) | **доработать**: убрать поиск по персонам |

**Итог:** готова 1 (LAB-01), доработать 8, roadmap 7. `labs/README.md:59` («16 source-anchored labs with plots and controls») и `README.md:33` — оверклейм; исправить на «1 готовая, 8 в доработке, 7 roadmap».

**Литература, которая должна быть в лабах** (полные данные; где не уверен — «требует сверки»):

- **LAB-01/03 (Biefeld–Brown / EHD).** Tajmar M. (2004) *Biefeld–Brown Effect: Misinterpretation of Corona Wind Phenomena*, AIAA Journal 42(2):315–318, DOI 10.2514/1.9095. Canning F.X., Melcher C., Winet E. (2004) *Asymmetrical Capacitors for Propulsion*, NASA/CR-2004-213312. Talley R.L. (1991) *Twenty First Century Propulsion Concept*, PL-TR-91-3009, Veritay Technology Inc. for USAF Phillips Laboratory (номер DTIC — требует сверки). Bahder T.B., Fazi C. (2003) *Force on an Asymmetric Capacitor*, ARL-TR-3005, arXiv:physics/0211001. Ianconescu R., Sohar D., Mudrik M. (2011) J. Electrostatics 69(6):512–521, DOI 10.1016/j.elstat.2011.07.004 (требует сверки). Musha T. (2008) JBIS 61(9):379–384 — как объект аудита.
- **LAB-02/06 (EMDrive).** Shawyer R. GB2399601A (2004). Brady D., White H., March P., Lawrence J., Davies F. (2014) *Anomalous Thrust Production from an RF Test Device Measured on a Low-Thrust Torsion Pendulum*, AIAA 2014-4029, DOI 10.2514/6.2014-4029. White H., March P., Lawrence J., Vera J., Sylvester A., Brady D., Bailey P. (2017) *Measurement of Impulsive Thrust from a Closed Radio-Frequency Cavity in Vacuum*, J. Propulsion and Power 33(4):830–841, DOI 10.2514/1.B36120 (online 2016). Kößling M., Monette M., Weikert M., Tajmar M. (2019) *The SpaceDrive project — Thrust balance development and new measurements of the Mach-Effect and EMDrive thrusters*, Acta Astronautica 161:139–152, DOI 10.1016/j.actaastro.2019.05.020 (требует сверки). Tajmar M., Neunzig O., Weikert M. (2021) *High-Accuracy Thrust Measurements of the EMDrive and Elimination of False-Positive Effects*, Space Propulsion Conference 2020+1, SP2020_00456 (Estoril; требует сверки). Также метрология: Soni J., Roy S. (2013) *Design and characterization of a nano-Newton resolution thrust stand*, Rev. Sci. Instrum. 84:095103, DOI 10.1063/1.4819252 (требует сверки).
- **LAB-04 (Dean drive).** Dean N.L. US2886976A (1959). Davis W.O. (1962) *The Fourth Law of Motion*, Analog Science Fact–Science Fiction, May 1962. Stine G.H. (1976) *Detesters, Phasers and Dean Drives*, Analog, June 1976. Millis M.G. (2005) *Assessing potential propulsion breakthroughs*, Ann. N.Y. Acad. Sci. 1065:441–461, DOI 10.1196/annals.1370.023 (требует сверки). Millis M.G., Davis E.W. (eds) (2009) *Frontiers of Propulsion Science*, AIAA Progress in Astronautics and Aeronautics vol. 227 — глава о «reactionless» claims.
- **LAB-05 (Wallace / Laithwaite).** Wallace H.W. US3626605A, US3626606A (1971). Laithwaite E.R. (1974) Royal Institution Christmas Lectures «The Engineer Through the Looking Glass»; Laithwaite E.R., Dawson W.R.C. US5860317A (1999) *Propulsion system*. Критика: стандартная механика гироскопа — Goldstein H., Poole C., Safko J. *Classical Mechanics*, 3rd ed. (2002), гл. 5; разбор демонстраций Лейтуэйта — требует подбора (например, Wayte? — не уверен; лучше вывод из уравнений Эйлера в самой лабе).
- **LAB-07/08 (Pais).** Pais S.C. US10144532B2, US10135366B2, US10322827B2, US20190295733A1, US20190348597A1. Пределы: Abbott B.P. et al. (LIGO/Virgo) (2016) PRL 116:061102, DOI 10.1103/PhysRevLett.116.061102 (чувствительность к strain); Lawson J.D. (1957) *Some Criteria for a Power Producing Thermonuclear Reactor*, Proc. Phys. Soc. B 70:6–10, DOI 10.1088/0370-1301/70/1/303; Jackson J.D. *Classical Electrodynamics* 3rd ed. (1999) §6.7 (тензор напряжений Максвелла); критерии сверхпроводимости — Tinkham M. *Introduction to Superconductivity* 2nd ed. (1996).
- **LAB-09 (Козырев).** Козырев Н.А. (1958) *Причинная или несимметричная механика в линейном приближении*, Пулково: ГАО АН СССР. Kozyrev N.A. (1971) *On the possibility of experimental investigation of the properties of time*, in: *Time in Science and Philosophy*, Prague: Academia, 111–132. Козырев Н.А. (1991) *Избранные труды*, Л.: ЛГУ. Критика: Кругляков Э.П. (2001) *«Учёные» с большой дороги*, М.: Наука; Бюллетень РАН «В защиту науки» (2006–). Аналог по методу: тесты «торсионных полей» — Комиссия РАН по борьбе с лженаукой.
- **LAB-10 (Чернобров/Фролов).** RU2003110067A (заявка 2003, делопроизводство прекращено — подтвердить по ФИПС). Чернобров В.А. публикации 1990-х–2000-х (список — из архива, но с публичными выходными данными). Критика: Кругляков 2001; для метрологии времени — ГОСТ 8.567 / рекомендации BIPM по сравнению часов (Allan variance: Allan D.W. (1966) Proc. IEEE 54(2):221–230, DOI 10.1109/PROC.1966.4634).
- **LAB-11 (элемент 115).** Oganessian Yu.Ts. et al. (2004) *Experiments on the synthesis of element 115 in the reaction 243Am(48Ca,xn)291−x115*, Phys. Rev. C 69:021601(R), DOI 10.1103/PhysRevC.69.021601. Rudolph D. et al. (2013) *Spectroscopy of Element 115 Decay Chains*, Phys. Rev. Lett. 111:112502, DOI 10.1103/PhysRevLett.111.112502. Gates J.M. et al. (2015) Phys. Rev. C 92:021301(R), DOI 10.1103/PhysRevC.92.021301 (требует сверки). Kondev F.G., Wang M., Huang W.J., Naimi S., Audi G. (2021) *The NUBASE2020 evaluation of nuclear physics properties*, Chinese Physics C 45:030001, DOI 10.1088/1674-1137/abddae. Karol P.J. et al. (2016) *Discovery of the elements with atomic numbers Z = 113, 115 and 117 (IUPAC Technical Report)*, Pure Appl. Chem. 88(1–2):139–153, DOI 10.1515/pac-2015-0502. Oganessian Yu.Ts., Utyonkov V.K. (2015) *Super-heavy element research*, Rep. Prog. Phys. 78:036301, DOI 10.1088/0034-4885/78/3/036301.
- **LAB-12 (теории гравитации).** Hořava P. (2009) *Quantum gravity at a Lifshitz point*, Phys. Rev. D 79:084008, DOI 10.1103/PhysRevD.79.084008. Blas D., Pujolàs O., Sibiryakov S. (2010) PRL 104:181302, DOI 10.1103/PhysRevLett.104.181302. Will C.M. (2014) *The Confrontation between General Relativity and Experiment*, Living Rev. Relativ. 17:4, DOI 10.12942/lrr-2014-4. Milgrom M. (1983) ApJ 270:365–370, DOI 10.1086/161130. Famaey B., McGaugh S. (2012) *Modified Newtonian Dynamics (MOND)*, Living Rev. Relativ. 15:10, DOI 10.12942/lrr-2012-10. LinkedIn/новости — убрать.
- **LAB-13 (сверхпроводники и гравитация).** Podkletnov E., Nieminen R. (1992) *A possibility of gravitational force shielding by bulk YBa2Cu3O7−x superconductor*, Physica C 203(3–4):441–444, DOI 10.1016/0921-4534(92)90055-H. Li N., Torr D.G. (1991) Phys. Rev. D 43:457, DOI 10.1103/PhysRevD.43.457; (1992) Phys. Rev. B 46:5489, DOI 10.1103/PhysRevB.46.5489. Null: Hathaway G., Cleveland B., Bao Y. (2003) *Gravity modification experiment using a rotating superconducting disk and radio frequency fields*, Physica C 385(4):488–500, DOI 10.1016/S0921-4534(02)02284-0. Woods R.C., Cooke S.G., Helme J., Caldwell C.H. (2001) *Gravity Modification by High-Temperature Superconductors*, AIAA 2001-3363. Tajmar M., de Matos C.J. и последующие null-работы группы Tajmar (2006–2011) — требует подбора.
- **LAB-14 (метаматериалы, S-параметры).** Smith D.R., Pendry J.B., Wiltshire M.C.K. (2004) *Metamaterials and Negative Refractive Index*, Science 305:788–792, DOI 10.1126/science.1096796. Nicolson A.M., Ross G.F. (1970) IEEE Trans. Instrum. Meas. 19(4):377–382, DOI 10.1109/TIM.1970.4313932; Weir W.B. (1974) Proc. IEEE 62(1):33–36, DOI 10.1109/PROC.1974.9382. Baker-Jarvis J. et al. (1993) NIST Technical Note 1355-R. Smith D.R., Schultz S., Markoš P., Soukoulis C.M. (2002) Phys. Rev. B 65:195104, DOI 10.1103/PhysRevB.65.195104.
- **LAB-15 (анализ материалов).** ASTM E1508 (EDS quantitative analysis), ASTM E1621 (XRF), ISO/IEC 17025:2017, NIST SRM каталог, Goldstein J.I. et al. *Scanning Electron Microscopy and X-Ray Microanalysis*, 4th ed. (Springer 2018), DOI 10.1007/978-1-4939-6676-9; Thomas R. *Practical Guide to ICP-MS*, 3rd ed. (CRC 2013). Chain of custody: NIST/OSAC forensic guidance; ASTM E1492.
- **LAB-16 (patent OSINT).** USPTO PatentsView API docs; SEC EDGAR 10-K Amentum Holdings (FY2024); Google Patents advanced search (assignee/CPC); методология — WIPO *Patent Landscape Reports Guidelines* (2015).
