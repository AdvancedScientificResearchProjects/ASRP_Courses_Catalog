# Модуль 06 — QNX Deep Case

## Метаданные
- **Схема module.yaml отличается** от модулей 01–05: здесь `id: 06-qnx-deep-case` (строка), `weeks: [7]`, `outputs: [...]`, нет `type`, `course_id`, `lessons[]`. lesson.yaml: только `title/description/index/remote_id/active`, нет `type/id/module_id/slug`; description «Урок 1». Два разных YAML-диалекта в одном репозитории → валидация по одной схеме (артефакт №8) невозможна без нормализации.
- README: карта Mermaid «02 · QNX: trace» (обрезано). content.md модуля: адекватные «core questions», required output — QNX architecture memo.

## 06/01 QNX: микроядро, sync IPC, resource managers (681 строка, 122 КБ) — прочитан полностью
**Тема:** procnto, MsgSend/Receive/Reply и состояния блокировки, priority inheritance/цепочки, TimerTimeout, resmgr, SCHED_FIFO/RR/SPORADIC, APS, tracelogger.
**Строка A:** `06/01 | QNX microkernel, IPC, resmgr, scheduling | 0 фактических ошибок; мелочи в коде (`min()` без определения, нет `<sys/stat.h>`/`<errno.h>`) | vendor-цифры («>50 % cockpits», «120M+ vehicles») со ссылкой на REF-040 (документация), хотя это пресс-релиз; «приоритет 0–255» (0 — idle) | нет упоминания QNX SDP 8.0 (2023) / версии | корректно`

### Технические ошибки
— не найдено. Проверено: сигнатуры `ConnectAttach(nd,pid,chid,index,flags)`, `MsgSend(coid,smsg,sbytes,rmsg,rbytes)`, `TimerTimeout(id,flags,notify,ntime,otime)` с `_NTO_TIMEOUT_SEND|_NTO_TIMEOUT_REPLY` ✓ (QNX SDP 7.1 C Library Reference); состояния STATE_SEND/STATE_REPLY/STATE_RECEIVE ✓ (System Architecture, «Message passing»); наследование приоритета сервером по умолчанию (без `_NTO_CHF_FIXED_PRIORITY`) ✓; pulses / `MsgSendPulse` / sigevent ✓; SCHED_FIFO/RR/SPORADIC ✓; Adaptive Partitioning ✓; `tracelogger`/`TraceEvent()`/.kev/System Profiler ✓; resmgr-скелет соответствует каноническому примеру QNX «Writing a Resource Manager» (`iofunc_read_verify`, `_IO_XTYPE_NONE`, `_RESMGR_NOREPLY`, `dispatch_block/handler`) ✓; QNX OS for Safety 2.2 — IEC 61508 SIL3 / ISO 26262 ASIL D ✓ (с корректной scope-оговоркой в Safety).

### Спорные упрощения
1. `content.md:110` — «Over half of car digital cockpits run QNX… (REF-040; QNX is cited in 120M+ vehicles…)». REF-040 — SDP documentation, где таких цифр нет; источник — пресс-релизы BlackBerry (2020: 175M, 2023: 235M+). Vendor marketing подано со ссылкой на документацию — нарушение integrity rule; в `embedded-in-real-vehicles.md` §2.1 это помечено как «Reported».
2. `content.md:479` — «priority from 0 to 255» — в QNX Neutrino 0 зарезервирован под idle-поток; пользовательские 1–63 по умолчанию (настраивается `procnto -P`), привилегированные до 255 (System Architecture, «Thread scheduling → Priority»). Уточнение полезно для урока про «сервер уснул на приоритете 3».
3. `content.md:106` — «procnto… порядка десятков килобайт» — честно помечено в Deeper как talking point ✓.
4. `content.md:200–207` — asm «что MsgSend делает на дне: `svc #0`» — на QNX/ARMv7 kernel call действительно через SVC, но регистры/номера вызовов условны; помечено как иллюстрация ✓.
5. Ни слова о QNX SDP 8.0 (2023; новое ядро/планировщик, Ubuntu-хост) — для «deep case» стоит зафиксировать версию, к которой относятся API.

### Код (7 листингов)
- QNX client `MsgSend` ✓; FreeRTOS 2 queues ✓; asm svc — иллюстрация; `TimerTimeout` ✓; resmgr — компилируется на QNX при добавлении `#include <sys/stat.h>` (S_IFCHR), `<errno.h>` (EOK, ENOSYS), `<stdlib.h>`/собственного `min()`; POSIX client ✓ (без проверки `fd`).
- MISRA/CERT: `read(fd, buf, sizeof buf)` без проверки результата — ERR33-C; `while(1)` ✓.

### Сильные стороны
Диагностика «SEND-blocked долго = баг, REPLY-blocked долго = медленно» — отличная практическая эвристика; Contested про Tanenbaum–Torvalds; честный senior-трек «inheritance ≠ cure-all». Capstone с POSIX-fallback реализуем без QNX-лицензии.

## 06/02 QNX: trace/SEAPI evidence и safety case (828 строк, 108 КБ) — прочитан полностью
**Тема:** логи vs трасса, procnto-instr/tracelogger/.kev, Intel ITT/SEAPI, трёхслойная корреляция CPU/kernel/GPU, диагностический алгоритм, claim→argument→evidence (ISO 26262/GSN), worked example инверсии приоритетов.
**Строка A:** `06/02 | tracing, SEAPI/ITT, safety-case leaf | 2 ошибки («READY-blocked» — несуществующее состояние QNX, смешение READY и REPLY-blocked; сценарий инверсии противоречит дефолтному наследованию приоритета из 06/01; пресс-релиз pr_6118_3 = 50M, а цитируется как 120M+) | «SEAPI binary нельзя в VTune» — со слов статьи курса | нет | требует правки (мелкие, но в центральном примере)`

### Технические ошибки
1. **`content.md:109, 426, 634–636, 671`** — «**READY-blocked** 16 ms», «Critical thread READY-blocked?», таблица «READY-blocked (inversion) ~16 ms». В QNX Neutrino нет состояния READY-blocked: READY — это *не блокированное* состояние (готов, ждёт CPU), а блокированные — SEND/RECEIVE/REPLY/MUTEX/…-blocked (QNX System Architecture, «Thread life cycle», STATE_READY vs STATE_REPLY). В сценарии перцепция после `MsgSend` находится в **REPLY-blocked**, а вытеснённый **сервер** — в READY. Собственный Deeper-блок урока (`:139`) описывает состояния верно, основной текст и схема §5 — нет. Для урока, чья цель «читать состояния с трассы», это принципиально.
2. **`content.md:616–618, 664`** — механика инверсии: «perception (prio 60) MsgSend → shared server (prio 40); telemetry (prio 50) preempts server». По 06/01 (`:233`) и QNX docs сервер **по умолчанию наследует приоритет клиента** при приёме сообщения — сервер бежал бы на 60 и телеметрия (50) его не вытеснила бы. Сценарий возможен только при `_NTO_CHF_FIXED_PRIORITY` на канале, при работе сервера в отдельном потоке или при блокировке сервера на ресурсе, удерживаемом низкоприоритетным (классическая mutex-инверсия). Предлагаемый «фикс» — «дать серверу наследование приоритета на канале» — подразумевает, что оно было выключено, но урок этого не говорит → внутреннее противоречие модуля. Правильно: явно указать `_NTO_CHF_FIXED_PRIORITY` в постановке или перестроить пример на мьютекс внутри сервера.
3. `content.md:38, 806` — «BlackBerry reports … **120M+ vehicles** ([QNX press](https://www.qnx.com/news/pr_6118_3.html))» — пресс-релиз pr_6118_3 (2014) — о **50 млн** автомобилей (так он и записан в `embedded-in-real-vehicles.md` §2.1 «QNX 50M milestone»); «120M+» — пресс-релиз 2017 г. (pr_?), «175M» — 2020, «235M+» — 2023. Ссылка не подтверждает число.

### Спорные упрощения
- `content.md:345` — «SEAPI binary trace **cannot** be loaded into VTune» — утверждение из статьи Arcanum12th (REF-042); первичного источника (IntelSEAPI README) нет. IntelSEAPI действительно пишет собственный формат и экспортирует в Chrome JSON/ETW/DTrace; VTune импортирует ITT только при живом сборе — ок, но требует ссылки.
- `content.md:117` — «wide vs fast» режимы ✓ (`_NTO_TRACE_SETALLCLASSESWIDE/FAST`), но не сказано про `_NTO_TRACE_ADDCLASS`/фильтры по событиям (нужны для «trace plan»).
- Adaptive partitioning: окно 100 мс по умолчанию ✓ (без ссылки).

### Проверенные расчёты
- 30 Гц → 33,33 мс ✓; 12+6+2 = 20 мс, запас 13,3 мс ✓; 20+16 = 36 > 33,3 ✓.
- ITT API сигнатуры ✓ (`__itt_task_begin(domain, taskid, parentid, name)`); `TraceEvent` константы ✓; `ClockCycles()` ✓; `mrs x0, CNTVCT_EL0` ✓; FreeRTOS `traceTASK_SWITCHED_IN` ✓.

### Код (8 листингов)
- TraceEvent ✓; tracelogger ✓; ClockCycles ✓; DWT ✓ (повтор из 04/02); AArch64 asm ✓; ITT ✓; FreeRTOS trace macro ✓; kernel marker ✓.

### Сильные стороны
Разделение «log = дневник / trace = камера», честный Contested «trace ≠ WCET proof», misconception «certified OS ≠ certified product», S4 с оценкой «поднять приоритет телеметрии» — сильный safety-педагогический материал. Q8 (READY за более приоритетным — не инверсия) — хорошо, но конфликтует с терминологией основного текста.
