# Заметки: оболочка курса и конфигурация

## course.yaml / arcanum.yaml
- id: pending-platform-course-id (не присвоен); status draft; title длинный EN/RU; description обещает "reproducible circuit-level experiments".
- arcanum.yaml: schema 1, ok.

## README.md (161 строк)
- Стр. 5/33: "16 Labs". Стр. 59: "16 source-anchored labs with plots and controls" — оверклейм (лабы в основном протоколы без данных).
- Command Map: M6 = "Patents + Capstone". Нет упоминания ECP вообще. Хорошо: Evidence Posture таблица (стр.125-131), Safety Boundary (147-155).
- Стр 83: patent corpus "Tesla, Brown, Campbell/NASA, Dean, Wallace, Pais, Shawyer, Frolov/Chernobrov".
- Стр 160: git submodule update — .gitmodules ссылается на 4 submodules по ssh (knowledge/arcanum12th-documents, knowledge/asrp.media-documents, clis/arcanum12th-cli, knowledge/uap-reverse-engineering-study) — каталогов нет в дереве (не инициализированы).

## SYLLABUS.md (78 строк)
- Стр. 5-8: НАЗВАНИЕ "UAP Reverse Engineering: History, Evidence, Materials, Propulsion and Extended Cognitive Perception" — отличается от course.yaml и README.
- Стр 12: 14 недель, 2 лекции + 1 лаба в неделю = 28 лекций, но lectures/ = 8, уроков 12.
- Learning outcomes стр 36-44: "document ECP/percipient work as hypothesis-generation" (стр. 43) — нет в уроках. "radiocarbon analysis" (41) — ok в модуле 5. Нет outcomes по сенсорной форензике, кинематике, MBSE — при том что 3 из 6 модулей об этом!
- Assessment стр 63-69: 20/20/15/15(ECP protocol critique)/30 = 100.
- Integrity rule — хорошо.

## COURSE_CALENDAR.md (37 строк)
- Gantt: 5 секций (14+14+28+28+14 дней = 14 недель), старт 2026-01-05.
- Таблица недель: 1 рамка, 2 история аномалий, 3 госотчёты ODNI/NASA/AARO, 4 сенсоры, 5 материалы, 6 Element 115/Dubna, 7 propulsion I (Biefeld-Brown), 8 propulsion II (EMDrive и т.д.), 9 Amy Eskridge & IES / HAL5, 10 patents & OSINT, 11 ECP & percipients (Blinding and convergence), 12 "Why use trained cognition when instruments are insufficient", 13 studio, 14 defense.
- Не соответствует порядку модулей (модуль 3 flight dynamics и 4 RE-method не имеют недель; недели 2, 9, 11, 12 не имеют уроков). Нет привязки к лабам LAB-01..16, нет REF.

## assignments/README.md (20 строк)
- Mermaid: A1 Source map → A2 Sensor packet → A3 Kinematics → A4 Patent card → A5 Lab protocol → A6 Capstone dossier (6 заданий).
- Таблица: 1 Provenance map, 2 Instrument limit memo, 3 Patent record brief, 4 ECP protocol critique, 5 Amy Eskridge dossier section (5 заданий, другие названия!). Диаграмма и таблица противоречат друг другу. Нет весов, нет сроков, нет рубрик.

## readings/README.md (29)
- 4 уровня (Primary/Archive/Secondary/Interpretive). "Required readings are assigned in COURSE_CALENDAR.md" — но там нет readings вообще. Примеры вторичных: Factually, Pakistan Today, local news.

## projects/README.md (33)
- Capstone: 7 обязательных разделов. Нет критерия/рубрики, нет упоминания "unresolved" как допустимого вердикта. Темы: "person, institution..." — дозволяет досье на персону (конфликт с README "People are not dossiers").

## sources/README.md (55)
- 21 SRC-ID. Типы: HAL5 PDF/PROGRAM (первичные), MUSHA-2008-JBIS (ResearchGate), BAHDER-FAZI (arXiv physics/0211001), NASA-ASYM-CAP-PROP (NTRS 20040171929), IANCONESCU (arXiv 1011.1393), MARTINS-PINHEIRO x2 (arXiv 1008.0552, 1102.4253), TAJMAR-EM-GRAVITY-2024 (arXiv 2402.15640), ASRP-DUBNA-115 (asrp.media интервью), LINKEDIN-TWO-GRAVITY (LinkedIn pulse), ELEMENTY-HORZHAVY (elementy.ru), ATOMIC-ENERGY-ALT-GRAVITY-DM (news 2026-02-09), KOZYREV-SELECTED-WORKS (timashev.ru), FACTUALLY x3, PAKISTAN-TODAY-2026, LOCALNEWS-2026, ASRP-UAP-STUDY (../UAP_Reverse_Engineering_Study — путь не существует внутри репо), EXTRASENSORY-COURSE (../extrasensory-course).
- Patent Search Queue: "Amy Eskridge", "Richard Eskridge" — поиск по персонам (конфликт с "People are not dossiers").

## modules/README.md
- Две карты: 6 CourseKit модулей И "OCW Expansion Map" из 8 модулей (01 Historical Foundations ... 07 ECP and Extended Cognition, 08 RE Studio). Второй список не соответствует реальным модулям — источник ECP-противоречия.
## modules/01/README.md — перечислены только 2 урока из 4 (03 statistics, 04 safety отсутствуют), но module.yaml и SUMMARY содержат 4.
## module.yaml/lesson.yaml — согласованы (ids, пути). Все status draft. 
## modules/05/content.md стр 17: "where instrument gaps may justify ECP as hypothesis routing only" — единственное упоминание ECP в modules/.
## book.toml: authors "ASRP — Denis Y. Banchenko"; git-repository-url github.
