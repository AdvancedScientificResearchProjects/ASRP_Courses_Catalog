# Заметки по урокам M01–M03 (8 из 12 уроков прочитаны полностью)

## Общее
- Формат уроков единый и сильный: Learning job, Frame, prerequisites, outcomes, Contested-блоки, Capstone-lab (7 пунктов), Test с overclaim-дистрактором, Safety, Sources, Provenance-footer "consilium-loop R3, critic-pending".
- REF в уроках — СИМВОЛИЧЕСКИЕ (REF-ODNI, REF-NASA, REF-DOD, REF-AARO), а не REF-NNN. Нужно сверить с TSV (там, вероятно, REF-001...). => раздел B.
- Пререквизиты (M01-L01 стр.17): "hard-gate prerequisites (standard §11): extrasensory-course, embedded-systems, microelectronics, communication-protocols, security-ssh-debugging". Extrasensory-course как ЖЁСТКИЙ пререквизит инженерного курса — точка входа ECP-наследия. M01-L03 строится на Zener-протоколе extrasensory-course.
- Сильно: "Ordinary explanations first", симметричные kill conditions, "Inconclusive is a result", "insufficient — легитимный исход" (M03-L01 стр.130). Это ядро, которое нельзя потерять.
- Русская часть часто — сжатый пересказ EN (не полноценный билингв), местами рунглиш ("contaminated" в русской фразе M03-L01 стр.127; "Дальнодействие — главная переменная" M02-L01 стр.55 — неверный перевод "range"; "три клика ВМФ" M02-L02 стр.102 = опечатка «клипа»; "statellites" стр.71).

## M01-L01 (228 стр.)
- стр.26: ODNI 2021: 144/1/143 — верно (1 = крупный сдувающийся шар).
- стр.55: GIMBAL «2015», "rotate against the wind" — ок (Jan 2015). 
- стр.159: Contested GIMBAL: позиции с grade — ок. Хорошо.
- стр.219-223 Sources: REF-ODNI URL правильный (Prelimary — так и в оригинале URL). REF-DOD "2020-04-27" верно. REF-AARO Vol I 2024 — верно (март 2024).
- стр.121 Case D: "Mg-Zn-Bi-type alloy (cf. AARO null)" — AARO действительно опубликовал (2024?) анализ Mg-Zn-Bi образца (To The Stars 'Art's Parts') — материал был идентифицирован как террестриальный. Треб. сверки даты.
- Нет ни одного упоминания ECP. Нет упоминания лаб LAB-NN.

## M01-L02 (195)
- Таблица A–E хорошая. Правило "патент — A для заявления, D для работоспособности" — сильная сторона.
- стр.116: archive_copy: sources/archive/gimbal-clip.mp4 — путь не существует в репо (пример-шаблон, но выглядит как реальный).
- стр.139: L0–L4 — определения даны в уроке; надо сверить с evidence-policy.md.
- стр.151: "equivalent of ICD 203" — хорошая аналогия (ICD 203 Analytic Standards). Можно использовать в бенчмарке.
- стр.189: источник "ASRP extrasensory-course evidence-ladder ... impostor taxonomy".

## M01-L03 (161) — статистика
- Проверка чисел (scipy): Clopper-Pearson one-sided 95% UB: k=7 → 0.462; k=9 → 0.544; k=10 → 0.583. В уроке: стр.40 "k=7 -> ~0.46 | k=9 -> ~0.54" ВЕРНО; стр.57 комментарий "k=7 -> ~0.41" НЕВЕРНО; стр.69 "at k=7 the upper bound 0.41" НЕВЕРНО; стр.94 "k=9 → ≈0.50" неточно (0.54). Внутреннее противоречие 0.46 vs 0.41.
- P(X>=9)=0.047 (стр.26 "one-sided p ≈ 0.047" верно), P(X>=10)=0.017 верно.
- стр.67 MDE-код: brentq по функции норм. аппроксимации — работает, но использует binom.ppf(0.95) как критическое значение — приближение; результат ~0.45–0.50 правдоподобен. "Bonferroni 0.05/11≈0.0045" верно; 1-0.95^11=0.43 верно.
- стр.143: "10 000–20 000 commercial aircraft aloft (ICAO/Flightradar24) grade-A statistic" — без REF, без URL; помечено grade A без источника — нарушение собственного правила.
- Содержательный вопрос: весь урок построен на Zener-колоде (парапсихологический протокол) как модели для UAP-статистики — уместнее были бы примеры из детекции сигналов (ROC, false alarm rate радаров), это наследие extrasensory-course.

## M01-L04 (124) — safety
- H0–H4 — хорошая шкала. Треб. сверить с knowledge/safety и labs (там "home-safe / supervised / certified-lab").
- стр.52: X-ray порог "~10–20 kV" vs Q3 стр.107 "~15 kV" — мелкое расхождение. ITAR 22 CFR 120-130, EAR 15 CFR 730-774 верно; Wassenaar 42 участника верно; EU 2021/821 верно.
- стр.60: "Student EEG/genetics/GSR/dream data FORBIDDEN in ASRP memory" — след extrasensory-course/ECP.
- Sources без REF-ID.

## M02-L01 (166)
- стр.63: ATFLIR narrow FOV 0.7° — правдоподобно (треб. сверки). Код: 200 px/s → 3.8 mrad/s → 3.8 м/с на 1 км: комментарий "~4" ок.
- стр.89, 159: "AARO's own resolution shows GOFAST is parallax... (AARO grade A)" и в Sources "REF-AARO — AARO Historical Record Vol. I (2024) — GoFast parallax resolution" — Historical Record Report Vol. I НЕ содержит разбора GOFAST (это обзор госпрограмм 1945–2023). Разбор GOFAST AARO опубликовал отдельно (case resolution, 2025 — треб. сверки). Атрибуция к неверному документу => ведёт студента не туда.
- стр.104: "~5000+ Starlink as of 2024" — ок (к 2024 >5000).
- стр.116: Вин 2898/T мкм — верно.
- Sources: REF-NASA/REF-DOD/REF-AARO; нет REF на Stellarium/Heavens-Above/OpenSky.

## M02-L02 (156)
- Таксономия артефактов — сильная. Код параллакса верен (250/1000 = 0.25 рад/с = 250 мрад/с).
- стр.34, 47, 56: снова "AARO GOFAST parallax resolution grade A" — та же атрибуция.
- стр.102: "2004 Nimitz/FLIR, 2015 Roosevelt/GIMBAL, 2015 Roosevelt/GOFAST" — верно.
- стр.149: "Independent ATFLIR/gimbal analyses (grade C); gimbal-turret mechanism literature (grade B)" — без конкретных ссылок (Mick West/Metabunk — grade C; никакой grade-B работы не названо). Нарушение "no claim without cited source".
- Capstone lab H1 (drone + phone) — реально выполнимо, хорошая идея для notebooks.

## M03-L01 (183)
- стр.38: 100 g → 1 Н на грамм — верно.
- стр.39, 68, 70-75: E=½mΔv² = 5e8 J, P=5e8 W — верно; радиатор ~1 км² при 300 K — арифметика верна (σT⁴=459 Вт/м²). НО физически: кинетическая энергия, переданная объекту, НЕ обязана рассеиваться как тепло; "heat trail" — это потери (КПД), а не ΔKE. Урок смешивает полезную мощность и тепловые потери ("If the energy is rejected as heat"). Kill condition «нет радиатора 1 км² → манёвра не было» логически неверен без допущения о КПД. ВАЖНО поправить формулировку: "при КПД η тепловая мощность = (1-η)/η · P".
- стр.50-51: a_perp = ω·R/dt — по сути v/dt при предположении Δω=ω за dt; помечено, но семантически размыто.
- стр.88: "AIT = Aerospace Identity Threshold (course term)" — а в module.yaml/README AIT = "advanced aerospace transport"/"Advanced (AIT) candidate". Расшифровка AIT непоследовательна по курсу (Advanced Intelligent Technology? Aerospace Identity Threshold? advanced aerospace transport). Треб. единого глоссария.
- стр.124: C0–C5 определены; "AARO's published record contains no case above C2" — ок.
- стр.133: rocket eq: e^(1/3)=1.40 верно.
- стр.136: 2.55 ± 1.02 g верно.
- стр.177: "ASRP our-works: finsler-geometry" — странная ссылка для урока о кинематике.

## M03-L02 (162)
- Таблица обычных объектов + decision tree — сильно; годится для контрольных кейсов.
- стр.37, 155: "ICAO/Flightradar24, grade A" без REF.
- стр.103: "~800–1000 radiosondes/day" — ~900 станций × 2 запуска ≈ 1800/день; треб. сверки. "NOAA/University of Wyoming sounding archive" — реальный открытый источник (weather.uwyo.edu/upperair) — надо внести в реестр как REF.
- стр.112: Iridium flares pre-2019 (-8 mag) — верно.
- стр.121: "atmospheric entry filter" — фрагмент "с неба" не обязательно проходит гиперзвуковой вход (обломок самолёта/шара падает с малой скорости) — логика натянута; поправить.
- Sources: REF-AARO, REF-NASA, "ICAO/Flightradar24" — нет REF.
