# Модуль 02 — C/C++ correctness

## Метаданные
module.yaml/lesson.yaml — RU-Runglish заглушки («Урок: Undefined behavior, volatile, atomics и register access»). README модуля: карта Mermaid с обрезанным «02 · MISRA». content.md модуля — 3 абзаца, чисто.

## 02/01 UB, volatile, atomics, register access (785 строк, 113 КБ) — прочитан полностью
**Тема:** UB→симптомы, volatile и типы памяти Cortex-M (Normal/Device/SO), барьеры, torn read 64-бит, LDREX/STREX, _Atomic, критические секции.
**Строка A:** `02/01 | UB, volatile, atomics, barriers | 4 ошибки (механика хука UB; int8_t «UB»; _Atomic RMW «собирается на M0»; asm возвращает в r1) | GIMBAL-шутка искажает факт; «Normal may reorder» на in-order M3/M4 | нет | требует правки`

### Технические ошибки
1. **`content.md:63–69, 114`** — хук: «`while (t < deadline) t++;` … signed overflow is UB → optimizer "proves" the loop can never end and emits a plain infinite loop». Механика неверна. Если `t < deadline`, инкремент `t` **достигает** `deadline` без переполнения — предположение «переполнения нет» не делает цикл бесконечным; наоборот, GCC при `-O2` сворачивает цикл без побочных эффектов в `t = max(t, deadline)` (или удаляет его целиком), т.е. реальный симптом такого «таймаута» — **нулевая задержка**, а не зависание. Классический пример бесконечного цикла от UB — `for (int i = 0; i <= INT_MAX; i++)` или `while (x + 1 > x)`. Строка таблицы «timeout loop never ends at -O2» ошибочна. Источник: ISO/IEC 9899:2011 §6.5p5 (signed overflow UB); GCC `-fstrict-overflow` docs; демонстрация — godbolt `-O2` для этого цикла.
2. **`content.md:131–135`** — Trail: «`for (int8_t i = 0; i < 200; i++)` is UB-bound because … signed overflow (UB)». Неверно: `i++` для `int8_t` выполняется в `int` (integer promotion, C11 §6.3.1.1p2), переполнения `int` нет; **обратное преобразование 128 → `int8_t` — implementation-defined** (C11 §6.3.1.3p3), не UB. GCC определяет его как modulo → `i` становится −128, цикл бесконечен из-за **wrap**, а не UB. Правильная квалификация — MISRA C:2012 Rule 10.3/10.4 (essential type), CERT INT31-C (conversion loses data), не INT32-C. Симптом (бесконечный цикл) верен, причина — нет.
3. **`content.md:439–448, 620, 673–686`** — «portable C11 … also builds on a Cortex-M0 (as a masking sequence, since M0 has no LDREX/STREX)» и Q6 «RMW через маскирование». Для `arm-none-eabi-gcc -mcpu=cortex-m0` `atomic_fetch_add_explicit` на 32-бит объекте компилируется в **вызов `__atomic_fetch_add_4`** из libatomic, которого **нет** в GNU Arm Embedded Toolchain (libatomic не собирается для bare-metal) → `undefined reference to '__atomic_fetch_add_4'` на этапе линковки. Clang аналогично. Загрузка/сохранение `_Atomic` на ARMv6-M — inline, RMW — libcall. Правильно: «на ARMv6-M RMW требует пользовательской реализации `__atomic_*` (обычно через PRIMASK) или critical section вручную». Источник: GCC libatomic docs; GCC bug 62022; Zephyr `arch/arm/core/cortex_m/` предоставляет собственные `__atomic_*` именно поэтому.
4. `content.md:429–437` — asm `atomic_inc`: результат остаётся в `r1`, а `bx lr` возвращает `uint32_t` — по AAPCS32 возвращаемое значение должно быть в `r0` (нужно `mov r0, r1` перед `bx lr`). Мелко, но урок утверждает «вот во что компилируется».
5. `content.md:265` — `#include "cmsis_gcc.h"` напрямую: файл требует предварительного `core_cmX.h`/device header (`__CORTEX_M`, `__FPU_PRESENT`); правильный include — `"stm32f4xx.h"` или `<core_cm4.h>`.

### Спорные упрощения
- `content.md:206–214` — «Normal: core may reorder». Cortex-M3/M4 — in-order ядра без спекуляции; переупорядочивание — только через однослотовый write buffer (для Normal-памяти) и на M7 (store buffer, AXI). Утверждение архитектурно корректно (ARMv7-M ARM §A3.5.5 разрешает), но практическая необходимость `DMB` перед запуском DMA на M4 — из-за write buffer, стоит сказать явно.
- `content.md:188–190` — 👽 GIMBAL «one baffling clip … because nobody grabbed a second frame» — видео содержит десятки секунд кадров; шутка искажает факт ради каламбура, что запрещено §4 enhanced-standard.
- `content.md:121` Ariane 5 «37 seconds» vs dossier «T+38 s» (реально: отказ SRI H0+36,7 с, разрушение ~39 с). Мелкая нестыковка с собственным knowledge/.
- Дублированная мини-навигация (`:6` и `:9`).

### Проверенные расчёты
- 2^32 мкс = 4 294 967 296 мкс ≈ 71,6 мин ✓. 168 МГц → 1/168e6 = 5,952 нс ✓. USART2 base 0x4000_4400 (APB1 +0x4400) ✓; SR +0x00, DR +0x04, TXE=bit7 ✓ (RM0090 §30.6). Sequence diagram призрака (0x1_FFFF_FFFF → lo=0xFFFF_FFFF, tick, hi=2 → 0x2_FFFF_FFFF) ✓.
- Типы памяти: 0x0/0x2000_0000 Normal, 0x4000_0000 Device, 0xE000_0000 Strongly-ordered ✓ (ARMv7-M ARM §B3.1 Table B3-1).
- Single-copy atomic для выровненных 8/16/32 ✓ (§A3.5.2). ARMv6-M без LDREX/STREX ✓. Exception entry сбрасывает local monitor ✓ (§A3.4.4).

### Код (10 листингов)
- `uart_putc` ✓ компилируется; asm-цикл `ldr/tst #128/beq` ✓ реалистичен.
- DMA-фрагмент — statements вне функции (фрагмент), имена регистров F4-правдоподобны; идея `__DMB()` верна.
- `read_us` double-read ✓ корректен при монотонном счётчике (условие: ISR пишет lo, затем hi при переносе).
- `read_us_crit` save/restore PRIMASK ✓ (CMSIS intrinsics имеют memory clobber → компиляторный барьер).
- FreeRTOS `taskENTER_CRITICAL` ✓ (BASEPRI на CM3/4, PRIMASK на CM0 порте — не оговорено).
- `atomic_inc` C через `__LDREXW/__STREXW` ✓; asm — r1 vs r0 (см. ошибку 4); `1:`/`1b` локальные метки GNU as ✓.
- `_Atomic` fetch_add relaxed ✓ семантически; на M0 не линкуется (ошибка 3).
- MISRA: `(*(volatile uint32_t *)0x40004400u)` — Rule 11.4 (integer→pointer) требует deviation — не сказано, хотя урок про MISRA-словарь.

### Библиография
REF-001/003/005/010/011/012/013 — без разделов. Правила CERT названы верно (INT32-C, EXP32-C, EXP33-C, EXP34-C, EXP39-C, ARR30-C, CON43-C, SIG31-C) — это лучший уровень цитирования в курсе. Нет прямой ссылки на ARMv7-M ARM §A3.5 (memory types), Arm AN321 (barriers), ISO C11 §5.1.2.3 (volatile as side effect).

## 02/02 MISRA/CERT: локальные правила (905 строк, 125 КБ) — прочитан полностью
**Тема:** MISRA vs CERT, категории/решаемость, CERT priority, Power of Ten, три «сита» (компилятор→анализатор→ревью), Deviation Record, MISRA Compliance.
**Строка A:** `02/02 | MISRA/CERT, Power of Ten, CI-gate, deviations | 2 ошибки (Ariane = FLP34-C, не INT32-C; Rule 11.4 — Advisory, а не Required) | assert() без оговорки про NDEBUG; «-Wdouble-promotion на чипе без FPU» | «baseline today is MISRA C:2012» — MISRA C:2023 вышел 04.2023 (сам урок в Sources ссылается на C:2023) | корректно, мелкие правки`

### Технические ошибки
1. `content.md:43–45, 55` — «[Ariane 5] … We meet this exact bug class again later as CERT rule **INT32-C**». Отказ Ariane 501 — переполнение при преобразовании 64-бит float (горизонтальная скорость BH) в 16-бит signed integer (Lions Report §2.1, «Operand Error»). В CERT это **FLP34-C** («Ensure that floating-point conversions are within range of the new type»), а не INT32-C (переполнение знаковой целочисленной арифметики). Предлагаемый «фикс» `if (value <= 32767)` — упрощение (нужна проверка обеих границ и NaN).
2. `content.md:564, 609–620, 688–709, 822–827` — Rule 11.4 трактуется как правило, требующее формального Deviation Record («Rule 11.4 deviated in hal_gpio.c … approver»). В MISRA C:2012 (и C:2023) **Rule 11.4 — Advisory** («A conversion *should* not be performed between a pointer to object and an integer type»). По собственной таблице урока (`:655`) Advisory не требует формальной записи. Для примера Deviation Record корректнее взять Required-правило: 11.3 (cast между указателями на разные объектные типы, Required) или 11.6 (void*↔integer, Required). Урок про категории сам путает категорию центрального примера.
3. `content.md:122/124` — «Its baseline today is MISRA C:2012». Устарело: MISRA C:2023 (Third Edition, Second Revision) опубликован в апреле 2023 и заменяет C:2012 + Amendments 1–4. В Sources (`:896`) сам урок ссылается на MISRA C:2023. Идентификаторы правил при этом совпадают, так что содержание не страдает.
4. `content.md:616–620` — «region (58 − 40 = 18 lines)» — строки 40–58 включительно = 19 строк. Мелочь.

### Спорные упрощения
- `content.md:402–410` — `assert()` как «≥2 assertions per function» без оговорки: newlib `assert` требует `__assert_func` и при `-DNDEBUG` исчезает; Holzmann требует, чтобы assertions были side-effect free и оставались активными (rule 5 — «assertions must be used to check for anomalous conditions that should never happen in real-life executions … recovery action»). Для safety-курса — нужен собственный `ASSERT` с safe-state обработчиком.
- `content.md:462` — «`-Wdouble-promotion` (accidental float→double on a chip with **no FPU**)» — на чипе без FPU всё равно soft-float; ловушка актуальна для чипов с **single-precision FPU** (M4F/M7 sp), где `double` уходит в софт.
- `content.md:381` — `xTaskCreateStatic` требует `configSUPPORT_STATIC_ALLOCATION 1` — не сказано.
- `content.md:598` — «MISRA Compliance framework» — стоит назвать документ: MISRA Compliance:2020.

### Проверенные расчёты
- CERT priority: severity×likelihood×remediation, каждый 1..3; 3·3·3=27 L1 ✓; 1·2·2=4 L3 ✓; 2·2·2=8 L2 ✓; уровни L1={12,18,27}, L2={6,8,9}, L3={1,2,3,4} ✓ (SEI CERT C «Risk Assessment»). Remediation cost инвертирован (low cost → 3) ✓.
- Power of Ten — 10 правил перечислены верно (Holzmann, IEEE Computer 39(6), 2006) ✓.
- MISRA категории Dir 4.1 ✓, Rule 17.7 Required ✓, 16.4 Required ✓, 21.3 Required ✓, 14.4 Required ✓, 15.5 Advisory ✓, 11.4 — **Advisory** (см. ошибку 2).
- USART1 base 0x4001_1000 ✓ (APB2).
- `probe(x)`: `x+1>x` → `movs r0,#1; bx lr` при GCC -O2 ✓ (подтверждается godbolt); `-Wstrict-overflow` no-op с GCC 8 → «no warning guaranteed» ✓.

### Код (9 листингов)
- Static buffer ✓; `xTaskCreateStatic` сигнатура ✓; POSIX malloc ✓; `set_channel` с assert ✓ (см. выше); gcc-флаги ✓; `drain()` намеренно дефектный — таблица детекторов адекватна; asm x86/ARM ✓.
- MISRA-соответствие самого курса: `#define UART_SR (*(uint32_t *)0x40011000u)` — намеренная иллюстрация ✓.

### Сильные стороны
Лучший урок модуля по методологии: разделение decidable/undecidable, Deviation Record, «clean tool run ≠ compliance», честная таблица «что чем ловится». Это то, что стоит сохранить.

### Библиография
REF-005/010/011/012/014/020/021/026/060–063/065. Реальные внешние ссылки: ESA, Lions report (MIT mirror), Holzmann PDF, ghs.com, MISRA publications, CERT wiki ✓. Нет: MISRA Compliance:2020 (документ), MISRA C:2012 Addendum 2/3 (CERT mapping — есть в knowledge/deep-research DRS-002, но не процитирован), cppcheck misra addon docs.
