# Модуль 04 — Сборка, тестирование и отладка

## Метаданные
module.yaml/lesson.yaml — заглушки. README: карта Mermaid «01 · CMake» (обрезано). content.md модуля: «три петли» — ок.

## 04/01 CMake/Make, кросс-компиляция, артефакты (973 строки, 122 КБ) — прочитан полностью
**Тема:** Make DAG/-MMD, CMake generator/2 фазы/PUBLIC-PRIVATE, toolchain file + TRY_COMPILE STATIC_LIBRARY, ELF/BIN/HEX/MAP, size-бюджет, startup C/ARM asm/RISC-V asm.
**Строка A:** `04/01 | Make, CMake, toolchain file, artifacts, size | 1 ошибка (RISC-V `_start` без инициализации `sp`/`gp`) + повтор memcpy-хазарда | CMAKE_C_FLAGS вместо *_INIT в toolchain-файле; хук «.bin в 0x0 → fault»; «40 минут» до Марса | нет | корректно, мелкие правки`

### Технические ошибки
1. **`content.md:619–639`** — RISC-V RV32 `_start`: копирует `.data`, обнуляет `.bss` и делает `call main` **без установки указателя стека** (`la sp, _estack`) и `gp` (`.option norelax; la gp, __global_pointer$`). В отличие от Cortex-M (MSP грузится аппаратно из вектора 0), на RISC-V после сброса `sp` не определён — `call main` с мусорным `sp` упадёт на первом же push. Листинг подписан «та же задача, другая архитектура» — упущена главная архитектурная разница. Источник: RISC-V Unprivileged ISA v20191213 §2.1 (нет аппаратной инициализации регистров); riscv-newlib `crt0.S`; SiFive Freedom E SDK `entry.S`.
2. `content.md:584–593` — C `Reset_Handler` с циклами копирования/обнуления — тот же не оговорённый хазард `-ftree-loop-distribute-patterns` → `memcpy/memset` (см. 01/02 ошибка 3). Повтор в третьем уроке без предупреждения.
3. `content.md:780–784` — в toolchain-файле `set(CMAKE_C_FLAGS ...)`/`set(CMAKE_EXE_LINKER_FLAGS ...)`. CMake docs (cmake-toolchains(7), «Cross Compiling») рекомендуют `CMAKE_C_FLAGS_INIT`/`CMAKE_EXE_LINKER_FLAGS_INIT`: toolchain-файл читается многократно (в т.ч. в `try_compile`), а обычный `set` переопределяет кэш и ломает `-DCMAKE_C_FLAGS=...` пользователя. Не ошибка функционально, но противоречит цитируемому REF-020.

### Спорные упрощения
- `content.md:443–445` — хук «flash `fw.bin` to `0x00000000` → chip faults instantly». На STM32 OpenOCD откажется программировать по 0x0 (нет flash-банка), а не «чип упадёт»; на MCU с Flash по 0x0 (NXP LPC, nRF52) — сработает штатно. Сценарий верен только для чипов, где 0x0 — не Flash и программатор разрешает запись (напр. в RAM).
- `content.md:211–213` — «один `git pull` даёт одинаковую прошивку во всех трёх [VS/Xcode/Make]» — байтовая идентичность между генераторами не гарантирована (пути в DWARF, порядок объектов); утверждение противоречит тезису урока «pure function of pinned inputs» (генератор — тоже вход).
- `content.md:402` — «Mars rover 225 million km … wait forty minutes» — при 225 млн км односторонняя задержка ≈ 12,5 мин, round-trip ≈ 25 мин; «40 мин» соответствует ~360 млн км. Мелочь в шутке.

### Проверенные расчёты
- Intel HEX `:0100000037C8`: 01+00+00+00+37 = 0x38; 0x100−0x38 = 0xC8 ✓.
- size: 18240+112 = 18352 ✓; 112+4096 = 4208 ✓; 63000 ≤ 65536 ✓; 18000 ≤ 20480 ✓.
- Map excerpt: `.bss` load 0x0800471c + 0x70 = 0x0800478c ✓ (внутренне согласован).
- «Flash = text + data, RAM = data + bss» ✓ (text включает .rodata в binutils size ✓).
- «Overflow 12224 B, таблица 4096 элементов» — 4096×4 = 16384 ✓ правдоподобно.

### Код (10 листингов)
- Makefile ✓ (pattern rule, `$^ $@ $<`, `-include`); в рецепте линковки нет `-T`/`-nostartfiles` — фрагмент.
- bash gcc/arm-none-eabi-gcc ✓.
- `arm.cmake` ✓ работоспособен (см. *_INIT); `CMakeLists.txt` ✓ (`project(fw C ASM)`, `.s` распознаётся как ASM, `add_custom_command POST_BUILD` ✓).
- objcopy ✓; C startup — memcpy-хазард; ARM asm ✓ (`.syntax unified`, post-index, локальные метки); RISC-V asm — нет `sp`/`gp` (ошибка 1).
- Map excerpt ✓.

### Библиография
REF-005/020/021/001/003/022/024/025/026. Нет ссылок на: CMake cmake-toolchains(7) §Cross Compiling for bare metal (`CMAKE_TRY_COMPILE_TARGET_TYPE`), GNU Make manual §4.14 (`-include`), §10.5 (pattern rules), Intel HEX spec (Intel Hexadecimal Object File Format Specification Rev A, 1988), binutils `size` docs.

### Сильные стороны
Полный, проверяемый мини-проект CMake с правильным `STATIC_LIBRARY`-фиксом и честным «size ≠ stack fits». Самый «готовый к копированию» код курса — основа для LAB-01.

## 04/02 Unit, HIL, simulation, failure logs (664 строки, 89 КБ) — прочитан полностью
**Тема:** 4 уровня верификации (unit/sim/HIL/field log), Unity, Renode, DWT CYCCNT, failure record + RCC->CSR, обратная петля лог→тест.
**Строка A:** `04/02 | unit/sim/HIL/failure logs | 1 ошибка (asm DWT-замер клоббер r1/r3/lr после `bl`) | /4096 vs /4095 между уроками 03/01 и 04/02; «QEMU без периферии»; QNX «half the world's dashboards» как факт | нет | корректно, мелкие правки`

### Технические ошибки
1. **`content.md:242–251`** — asm (B): `ldr r1,[r3]; bl adc_sample_and_convert; ldr r2,[r3]; subs r0,r2,r1; bx lr`. По AAPCS32 `r0–r3` и `r12` — caller-saved: вызываемая функция вправе затереть `r1` (значение «до») и `r3` (адрес CYCCNT); кроме того `bl` перезаписывает `lr`, и финальный `bx lr` вернётся не к вызывающему, а на инструкцию после `bl` (бесконечный цикл/сбой). Корректно: `push {r4, r5, lr}; ldr r4,=0xE0001004; ldr r5,[r4]; bl ...; ldr r0,[r4]; subs r0,r0,r5; pop {r4, r5, pc}`. Урок 13/01 посвящён calling convention — здесь его нарушают. Источник: Arm AAPCS32 (IHI0042) §6.1.1 «Core registers».
2. `content.md:417–419, 435` — формула `V = code·Vref/4096` (полная шкала = 4096), в 03/01 (`:511`) — `code·Vref/(2^N−1)` = 4095. Оба соглашения встречаются (ST в AN/RM использует 4096 для приведения, 4095 — для «код max = Vref»), но курс должен выбрать одно и объяснить разницу в ¼ LSB. Внутренняя несогласованность.

### Спорные упрощения
- `content.md:170` — «QEMU runs your ELF, no peripherals» — QEMU имеет машины с моделями периферии (netduinoplus2, stm32vldiscovery, microbit) — ISS-классификация неточна; «голый ISS» — это скорее `qemu-system-arm -M none` или Arm FVP без моделей.
- `content.md:49, 51` — «половина автомобильных приборок в мире работает на QNX» — vendor claim (см. 03/02).
- `content.md:507` — список флагов RCC->CSR без `BORRSTF` (brown-out reset, бит 25 на F4) — именно он нужен в следующем уроке про brown-out.
- `content.md:234–236` — на Cortex-M7 требуется `DWT->LAR = 0xC5ACCE55` перед записью в DWT (F407 — M4, ок), стоило оговорить, т.к. Contested-блок упоминает M7.
- Опора на REF-042 (собственная статья Arcanum12th о QNX/SEAPI) как источник про tracepoints в HIL — самоцитирование, не первичный источник.

### Проверенные расчёты
- 1/168e6 = 5,952 нс ✓; 200 тактов = 1,190 мкс ✓.
- LSB 3300/4096 = 0,8057 мВ ✓; code 1240 → 1240·3300·100/40960 = 9990,2 → 9990 → 99,90 °C ✓ (LM35: 999 мВ/0,806 = 1240 ✓). Переполнения нет: 4095·3300·100 = 1,35e9 < 2^32 ✓.
- DWT_CYCCNT 0xE000_1004 ✓ (DWT base 0xE000_1000, +0x04; ARMv7-M ARM §C1.8).
- RCC_CSR флаги F4 (IWDGRSTF 29, WWDGRSTF 30, SFTRSTF 28, PORRSTF 27, PINRSTF 26, RMVF 24) ✓ RM0090 §7.3.21.
- AARO FY24: 757 новых, 1652 всего, 21 «merit further analysis» ✓ примерно.

### Код (9 листингов)
- `in_range` ✓; `temp_from_adc` ✓ (`out == 0` вместо `NULL` — стиль); Unity тесты ✓ (`TEST_ASSERT_INT32_WITHIN(50,10000,c)` при c=9990 ✓); gcc-команда ✓.
- DWT C ✓ (нужен `#include "core_cm4.h"`); asm — ошибка 1; FreeRTOS run-time stats макросы ✓ (нужен `configGENERATE_RUN_TIME_STATS`).
- `read_reset_reason` ✓ (без BORRSTF/LPWRRSTF в декодере при упоминании LPWRRSTF в тексте — мелочь).
- `renode-test temp_sim.robot` ✓ правдоподобно.

### Сильные стороны
Честная «Contested» про WCET vs измеренный максимум; шестиполевой failure record — готовый артефакт; замыкание лог→unit-тест. Хорошая связка с 05/01 (IWDG).
