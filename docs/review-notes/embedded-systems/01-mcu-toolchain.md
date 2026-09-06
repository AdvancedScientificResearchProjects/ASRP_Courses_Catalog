# Модуль 01 — MCU, память и toolchain

## Метаданные модуля
- module.yaml: title только RU «MCU, память и toolchain», description-заглушка «Модуль курса: …». lesson.yaml: title RU-Runglish «Карта MCU: CPU, memory map, interrupts, peripherals», description «Урок: …» (заглушки). README модуля: карта Mermaid с обрезанными названиями («Startup Code an»). content.md модуля: адекватная сводка + «board bring-up dossier» как required output — но нигде нет привязки к конкретной плате.

## 01/01 Карта MCU (808 строк, 115 КБ) — прочитан полностью
**Тема:** ядро Cortex-M, карта памяти ARMv7-M, NVIC, MMIO, volatile, SysTick worked example.
**Строка таблицы A:** `01/01 | MCU map, NVIC, MMIO, volatile, SysTick | 3 ошибки (шина, BASEPRI-обоснование, «held in reset») | Thumb для M0; DSB-пример; one-bus | нет | требует правки (мелкие)`

### Технические ошибки
1. `content.md:100/102` — «instruction fetch, data load/store and the peripherals all share **one bus**». Неверно для Cortex-M3/M4 (Harvard: раздельные ICode, DCode и System AHB-Lite шины; Arm Cortex-M4 TRM r0p1 §2.3 «Bus interfaces») и M7 (AXI-M + AHBP). Верно только для Cortex-M0/M0+ (единая AHB-Lite). Правильно: «нет отдельных инструкций ввода-вывода; периферия адресуется теми же load/store» — это верно, но не потому, что «одна шина». Источник: Arm Cortex-M4 TRM (DDI0439) §2.3; Cortex-M0 TRM (DDI0432) §2.2.
2. `content.md:340` и Q7/ответ 7 (`:718–731`), S4 (`:748`) — «Use BASEPRI (not PRIMASK) for critical sections that still let genuine faults through». Обоснование неверно: PRIMASK маскирует только *настраиваемые* исключения; HardFault и NMI проходят и при PRIMASK=1 (ARMv7-M ARM DDI0403E §B1.4.3 PRIMASK: «prevents activation of all exceptions with configurable priority»). Реальная причина предпочесть BASEPRI — оставить включёнными *высокоприоритетные IRQ* (zero-latency interrupts, как в FreeRTOS `configMAX_SYSCALL_INTERRUPT_PRIORITY`). Вопрос 7 корректен по букве (BASEPRI — верный ответ на «пропускающую высокоприоритетный отказ»), но дистрактор a) PRIMASK тоже пропускает faults — вопрос дефектный.
3. `content.md:378/380` — «on STM32 a peripheral powers up **held in reset** with its bus clock gated off». Неточно: RCC_xxxRSTR после сброса = 0 (периферия НЕ в reset), гейтируется только тактирование (RM0090 Rev 19 §7.3.5–7.3.8: reset value 0x0000 0000 для RSTR; §7.3.9–7.3.12 ENR). Правильно: «тактирование выключено, регистры недоступны».
4. `content.md:74/76` — «Cortex-M0/M3/M4/M7 runs the Thumb/Thumb-2 instruction set». M0/M0+ (ARMv6-M) исполняют подмножество Thumb + 6 инструкций Thumb-2 (ARMv6-M ARM DDI0419 §A4.1). Упрощение приемлемое, но таблица регистров и текст про BASEPRI/FAULTMASK не оговаривают, что на ARMv6-M **нет BASEPRI/FAULTMASK и только 2 бита приоритета** (DDI0419 §B1.4.3, B3.4.8).
5. `content.md:616–622` — код `main()` включает тактирование GPIOA и **сразу** пишет `GPIOA_MODER`. RM0090 Rev 19 §6.3.9 (и все F4 RM): «Just after enabling the clock for a peripheral, software must wait for a 2 AHB-cycle delay before accessing the peripheral registers» (errata ES0182 §2.2.x). Урок сам учит правилу «clock→configure», но пропускает документированную задержку — для урока про карту памяти это стоит одной строки `(void)RCC_AHB1ENR;` / `__DSB()`.

### Спорные упрощения
- `content.md:464–470` — asm-пример `str; dsb; str` как «упорядочить две MMIO записи». Обращения к Device memory (0x4000_0000) уже упорядочены между собой относительно одного периферийного устройства (ARMv7-M ARM §A3.5.3, Device memory ordering). DSB нужен для *завершения* записи перед следующим *не-памятным* действием (WFI, включение IRQ в NVIC после сброса pending, смена VTOR). Пример учит правильному инструменту с неточным обоснованием. Ср. Arm AN321 «ARM Cortex-M Programming Guide to Memory Barrier Instructions» §4.
- `content.md:295–297` — «hand data to the main loop through volatile shared variables» — для однословных флагов ок, но в MISRA-курсе стоит сразу сказать про `_Atomic`/`stdatomic`.
- Hook `:60` — история «HardFault на первой инструкции, потому что код думал, что грузится в ОС» — надуманная; реальная типичная причина HardFault «до main» — неверный `_estack`/VTOR/`.data` копирование.

### Проверенные расчёты
- SysTick: RELOAD = 16e6·1e-3 − 1 = 15 999 ✓; период = (15999+1)/16e6 = 1,000 мс ✓; 1 такт = 62,5 нс ✓; макс период 24-бит = 2^24/16e6 = 16 777 216/16e6 = 1,048576 с ✓ (в тексте «≈1.049 s» ✓). S1: 48e6·1e-3 − 1 = 47 999 ✓.
- Адреса: GPIOA base 0x4002_0000 (F4) ✓, ODR +0x14 ✓, BSRR +0x18 ✓, MODER +0x00 ✓, RCC_AHB1ENR = 0x4002_3800+0x30 = 0x4002_3830 ✓ (RM0090 §7.3.10). SysTick CTRL/LOAD/VAL/CALIB 0xE000E010/14/18/1C ✓ (DDI0403E §B3.3.2). Bit-band алиасы 0x2200_0000/0x4200_0000 ✓. PPB 0xE000_0000–0xE00F_FFFF ✓. EXC_RETURN 0xFFFFFFF9/FD ✓. Tail-chain ~6 тактов, латентность 12 тактов (M3/M4 zero-wait) ✓. CMSIS IRQn −14/−13/−5/−2/−1 ✓.
- Утверждение «STM32 implements only 4 priority bits» — верно для F1/F2/F4/F7/L4 (16 уровней); есть семейства с 3 (некоторые) — ок как общий факт.

### Код (5 листингов)
- C `REG32`/`GPIOA_ODR |=` — компилируется; RMW не атомарен (сам урок это далее объясняет) ✓.
- asm set bit 5 — корректен (`orr r1, r1, #(1<<5)` — допустимый imm) ✓.
- asm vector table — `.section .isr_vector,"a"` ✓.
- C SysTick+GPIO — компилируется при наличии startup с `SysTick_Handler`; замечание про задержку после RCC (см. ошибку 5); `led_on ^= 1u` в ISR — ок. MISRA: `for(;;){}` без `__WFI` — ок для учебного примера; отсутствуют прототипы (MISRA C:2012 Rule 8.4 — `SysTick_Handler` без предварительного объявления) — мелочь.
- FreeRTOS blink — компилируется (при `#include "FreeRTOS.h"/"task.h"`, отсутствуют).
- asm SysTick — корректен.

### Библиография урока
REF-001/003/004/013 — все без раздела/ревизии. Ссылка на «UAP humor anchor» AARO PDF реальна. Журнал: ACM TECS (без статьи). ASRP: две статьи из in-repo mirror `knowledge/arcanum12th-documents/documents/...` — **сабмодуль пуст (не инициализирован)** → все ссылки `../../../../knowledge/arcanum12th-documents/...` в репозитории битые.

### Педагогика/формат
Сильно: лестница «крючок→идея→как работает→микропрактика→глубже», честная «Contested» вставка про bit-banding, learning outcomes с привязкой к вопросам теста. Слабо: 2 UAP-шутки на урок про AARO-«выключатель» — не «distort a fact», но нарочито; объём 115 КБ на первый урок.

## 01/02 Компилятор, linker script, startup, прошивка (850 строк, 113 КБ) — прочитан полностью
**Тема:** cross-compile флаги, 4 стадии gcc, MEMORY/SECTIONS, VMA/LMA, Reset_Handler, objcopy/OpenOCD.
**Строка A:** `01/02 | toolchain, linker script, startup, flashing | 3 ошибки (направление M0↔M4 — в цели урока №1, хуке, примере и Q1; «silent ABI mismatch»; memcpy-хазард в Reset_Handler не упомянут) | хук «.text по 0x0 → ничего не работает» при boot-алиасе STM32 | нет | требует правки`

### Технические ошибки
1. **`content.md:67–69, 79, 739, 758` — направление несовместимости ISA перевёрнуто.** Текст: «changes `cortex-m4` → `cortex-m0` … board dies instantly with a HardFault», пример: «Wrong dialect: `-mcpu=cortex-m0` → the M4 gets fed M0-flavoured code and faults on the first instruction it can't decode», Q1: «`-mcpu=cortex-m0` firmware flashed to a Cortex-M4 board → HardFault», ответ: «M0 cannot decode Thumb-2». Факт: ARMv6-M — строгое подмножество ARMv7-M (ARMv7-M ARM DDI0403E, §A1.2 «ARMv7-M is backwards compatible with ARMv6-M»); код под Cortex-M0 исполняется на Cortex-M4 без ошибок. Падает **обратная** ситуация: код `-mcpu=cortex-m4` (Thumb-2: `ldr r3,[r0],#4`, IT-блоки, `sdiv`, VFP) на Cortex-M0 → UsageFault UNDEFINSTR, эскалируемый в HardFault (на ARMv6-M UsageFault отсутствует). Плюс: `-mcpu=cortex-m0 -mfloat-abi=hard -mfpu=fpv4-sp-d16` в примере даже не соберётся (`error: -mfloat-abi=hard: selected architecture lacks an FPU`). Это Learning outcome №1 урока — ошибка системная: перевернуть хук, пример, Q1 и ответ.
2. **`content.md:106`** — «a `hard` object and a `soft` object cannot be linked together — a **silent** ABI mismatch, not a compile error». GNU ld проверяет `Tag_ABI_VFP_args` и **громко отказывает**: `error: fw.elf uses VFP register arguments, main.o does not` (binutils, `elf32-arm.c`, `elf32_arm_merge_eabi_attributes`). Несовместимость `hard`↔`soft`/`softfp` — ошибка линковки, а не тихая; тихая проблема — только при обходе через `--no-warn-mismatch`. Q7 (`:751`) ответ b «link/ABI mismatch» корректен, но текст в Deeper противоречит.
3. **`content.md:375–397, 686–707`** — `Reset_Handler` на C с циклами `while (dst < &_edata) *dst++ = *src++;` / `*dst++ = 0u;`. GCC при `-O2` (и `-O1` с tree-loop-distribute-patterns) распознаёт идиомы и заменяет их вызовами `memcpy`/`memset` из libc. В данном примере это сработает (newlib memcpy не зависит от .data/.bss), но это именно тот хазард, который ТЗ просит проверить: урок не упоминает ни `-fno-builtin`, ни `__attribute__((optimize("no-tree-loop-distribute-patterns")))`, ни `-ffreestanding`, ни `volatile`-указатели. Для урока, который учит «вы сами — runtime», это обязательная оговорка (ср. GCC manual «-ftree-loop-distribute-patterns»; CMSIS `startup_ARMCM4.c` использует `__PROGRAM_START`/ассемблер). Также: (a) нет `. = ALIGN(4)` перед `_sdata/_edata/_sbss/_ebss` в linker script (`:660–670`) — словное копирование при невыровненном размере `.data` перечитает до 3 байт за LMA и перепишет до 3 байт `.bss` (безвредно, но UB по C и нарушение MISRA C:2012 Rule 18.1); (b) нет `ENTRY(Reset_Handler)` → с `-nostartfiles` ld выдаст «cannot find entry symbol _start; defaulting to 0x08000000»; (c) `.data`/`.bss`-циклы — MISRA 18.1/18.4 (арифметика указателей за пределами объекта `_sidata`) — нужна документированная deviation; (d) нет `__attribute__((noreturn))`, нет включения FPU (`SCB->CPACR`) до `main` — при `-mfloat-abi=hard` первая FP-инструкция до `SystemInit` даст UsageFault NOCP.
4. `content.md:400–411` — сниппет «Zephyr `z_prep_c`»: реальный порядок в `arch/arm/core/cortex_m/prep_c.c` (Zephyr 3.x/4.x): `relocate_vector_table(); z_arm_floating_point_init(); z_bss_zero(); z_data_copy(); z_arm_interrupt_init(); z_cstart();` — `.bss` обнуляется **до** копирования `.data`, а `z_data_copy` компилируется только при `CONFIG_XIP`. Псевдокод помечен как Zephyr без оговорки «упрощено».

### Спорные упрощения
- `content.md:201–203` хук «`.text` по 0x0000_0000, Flash с 0x0800_0000 → firmware does absolutely nothing». На STM32 при BOOT0=0 регион 0x0000_0000 **алиасит** Flash (RM0090 §2.4 «Boot configuration»), так что образ, слинкованный на 0x0 и записанный в 0x0800_0000, обычно **работает** (абсолютные адреса попадают в алиас). Реальный отказ — если программатор попытается писать по LMA 0x0 (нет flash-банка). Хук противоречит уроку 01/01 (`:175`), где алиас объяснён.
- Дублированная мини-навигация (`:6` и `:28` — два блока «On this page» с разными якорями).
- «Voyager ~69.63 KB» повторяется из dossier без первичного источника (Voyager: CCS 2×4096 18-бит слов, FDS 8198 16-бит слов, AACS 2×4096 18-бит — сумма ≈ 69,63 КБ по расчёту NASA/JPL FAQ; допустимо).

### Проверенные расчёты
- 0x0800_0000 = 134 217 728 = 128 МиБ ✓. 512K → последний байт 0x0807_FFFF ✓. `_estack`: 128K → 0x2002_0000 ✓; 192K → 0x2003_0000 ✓; 256K → 0x2004_0000 ✓. Full-descending: первый push в `_estack−4` ✓ (ARMv7-M ARM §B1.4.1).
- `_sidata = LOADADDR(.data)` до определения `.data` — допустимо в GNU ld (многопроходное вычисление; так делает ST в `STM32F407VGTx_FLASH.ld`) ✓.

### Код (9 листингов)
- asm vector table ✓; asm `.data` copy (`ldr r3,[r0],#4` post-indexed — только ARMv7-M, помечено верно) ✓; C `Reset_Handler` — компилируется, см. ошибку 3; Zephyr — псевдокод; ld-скрипт — рабочий минимум с оговорками (ALIGN/ENTRY/.ARM.exidx отсутствуют); bash build — `-nostartfiles` + newlib `__libc_init_array` линкуется; для `printf` потребовался бы `-specs=nosys.specs` (не сказано); OpenOCD `program fw.elf verify reset exit` ✓; `objcopy -O binary` ✓; `program fw.bin 0x08000000` ✓.

### Библиография
REF-001/003/004/005/020/022/023/025/065 — без разделов. Нет ссылки на GNU ld manual §3.5 (MEMORY), §3.6.8.2 (AT>), Arm AAPCS32 (hard/soft float), ARMv7-M ARM §B1.5.5 (reset behaviour). Ссылки ASRP (bits-and-bytes, electronics) — на пустой сабмодуль.
