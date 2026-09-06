# Заметки M04–M06 + лекции

## M04-L01 (157) MBSE
- Хорошо: "requirement ≠ existence", falsifier list, energy budget 62.5 MW → 0.14 км² (арифметика верна: 6.25e7/459=1.36e5 м²).
- Но та же физическая ошибка: ΔKE трактуется как тепло, которое надо излучить (стр.104 "A = P/(σT⁴)"). Кинетическая энергия уходит в объект, не в радиатор. Kill condition должен формулироваться через КПД/потери, иначе студент "убивает" любой манёвр по неверной логике. (ВАЖНО, повтор M03-L01.)
- стр.98: "embedded-systems course's Buran module (M15) ... Biser-4" — ссылка на внешний курс ASRP (не в репо).
- Sources: "INCOSE handbook grade B" — без издания/года.

## M04-L02 (172) "settled by one number" — самый насыщенный фактами урок; ряд ошибок:
- стр.27, 37, 127, 166: "Talley (NASA CR-2004-213312)" — КОНФЛЯЦИЯ. NASA/CR-2004-213312 = Canning, Melcher, Winet, "Asymmetrical Capacitors for Propulsion" (NASA GRC, Oct 2004; NTRS 20040171929). Talley = R.L. Talley, "Twenty First Century Propulsion Concept", PL-TR-91-3009 (Veritay Technology, USAF Phillips Lab, 1991) — вакуумные тесты Brown-типа. Урок приписывает Talley отчёт Canning et al. и наоборот. LAB-01 (стр.38) даёт правильную атрибуцию Canning/Melcher/Winet — противоречие внутри курса.
- стр.127: "NASA's AIRCAT (Campbell)" — не идентифицируемо (треб. сверки; у Campbell патенты US6317310, US6411493 и др., MSFC).
- стр.28, 99, 115: EmDrive "2014 positive was withdrawn" — НЕВЕРНО. Brady et al. 2014 (AIAA conf., NASA Eagleworks) не отзывался; White et al. 2016 (J. Propulsion & Power 34(4), 2017, DOI 10.2514/1.B36120) — рецензируемая публикация 1.2±0.1 mN/kW, не отозвана. Опровержение: Tajmar et al., SpaceDrive project (2018 IAC; 2021 Proc. Space Propulsion; Neunzig, Weikert, Tajmar 2021/2022) — тяга объясняется тепловым/магнитным артефактом. Формулировка "withdrawn" — фактическая ошибка. Верно: "не воспроизведено в независимых контролируемых тестах".
- стр.34, 102, 124: элемент 115 — "Lazar claimed ~223 g" vs M05-L01 стр.129 "500 pounds" (≈227 кг). 223 г ≠ 500 lb; расхождение ×1000; "one number" курса (10²³) зависит от этого. Кроме того "total ever synthesised ≈ few atoms (10⁰)" — устарело: к 2020-м зарегистрировано >100 атомов Mc (Дубна, GSI, LBNL); в M05-L01 "a few dozen". Внутренняя несогласованность.
- стр.124: Mc-290 t½ ≈ 0.65 s; Mc-287 ~33 ms — примерно верно (NUBASE2020: 287Mc ~37 ms, 288Mc ~164 ms, 289Mc ~330 ms, 290Mc ~650 ms — треб. сверки).
- стр.101, 106: "5 Navy Pais filings dead (maintenance unpaid)" — треб. сверки (US10144532B2 expired 2023? US10135366B2?). Формулировка "5 filings" — из них 2 применения (US2019...) вообще не выдавались.
- стр.121: "FY2025 ~6543 secrecy orders" — треб. сверки (FAS: FY2023 ≈ 6 000+).
- стр.29: 1/c² = 1.11e-17 kg/J верно.
- стр.117 заголовок "The 'six ceilings' for Pais, listed / Пять потолков Pais" — RU/EN расходятся (6 vs 5).

## M05-L01 (170)
- стр.2, 156, 169: битая ссылка "../02-metamaterials-debris-claims-i-vosproizodimost-analiza/" (реальный каталог vosproizVodimost).
- AARO Mg-Zn-Bi null приписан "Historical Record Vol. I" — материаловедческий отчёт (ORNL analysis) опубликован AARO отдельно (2024); треб. сверки атрибуции. Курс называет это "gold standard" — но сам образец ("Art's Parts") пришёл с разорванной цепочкой хранения, что урок сам признаёт (стр.120) — противоречие с "chain intact" (M05-L02 стр.92).
- стр.129: "3 atoms of Mc-288 (t½~87 ms) + Mc-287" — соответствует Oganessian et al. 2004; "confirmed by GSI" (Rudolph et al. 2013) верно.
- Хорошо: таблица методов, чек-лист изотопной аномалии, split-coupon.

## M05-L02 (157)
- Крамерс-Кроних, ladder зрелости — хорошо. Нет ни одной конкретной ссылки (grade B "reproducibility literature").

## M06-L01 (181)
- Лучший урок: ICD 203 + NTSB firewall + ACH + GIMBAL null-досье. Явно: "null dossier = full marks" (стр.24, 61, 111). Это надо перенести в рубрику.
- стр.134: "GEIPAN ~3368 cases, ~3.3% D-class" — треб. сверки; нет REF. "JINR/LLNL 2003, 4 atoms" ok.
- Confidence low/med/high определены операционно — хорошо.

## M06-L02 (150)
- Ссылки на агентную инфраструктуру (source-authenticity-agent и т.п.) — это внутренняя кухня производства курса, не учебный материал. Студент не имеет этих агентов.
- стр.91: "не证据" — китайские иероглифы в русском тексте (артефакт генерации).
- OPEN_QUESTIONS.md — в docs/research; ссылка стр.136 корректна.

## Лекции (8 × ~50 строк)
- Все — оглавления/тезисы без содержания: Navigation, mermaid, thesis 2 абзаца, таблица, assignment. Нет источников, нет REF, нет числовых данных. "2 лекции в неделю × 14 недель" из SYLLABUS никак не обеспечены.
- L01 таблица патентов — консистентна с patent-corpus.
- L02 ссылается на HAL5 источник (Amy Eskridge) как на источник по электрогравитике.
- L03/L06 — LAB-02; L05 — LAB-01; L08 — amy-eskridge-dossier-plan (!) как навигация для лекции об элементе 115 — нерелевантно.
- L04 "Laithwaite" — без ссылок. Лекции не упоминают M04-L02 "one number" (кроме L03 nav).
