# Модуль 05 — Надёжность, питание, эксплуатация

## Метаданные
module.yaml/lesson.yaml — заглушки. content.md модуля: «watchdog = progress monitor, not blind kick» — хорошая формулировка. Completion standard «вызвать/смоделировать 3 отказа» — без лабы.

## 05/01 Watchdog, brown-out, boot modes, recovery (899 строк, 123 КБ) — прочитан полностью
**Тема:** IWDG/WWDG, progress monitoring, BOR/PVD, boot modes STM32F4, RCC->CSR, SYSRESETREQ, лестница эскалации.
**Строка A:** `05/01 | IWDG/WWDG, BOR/PVD, boot modes, reset cause | 2 ошибки (на STM32F4 выбор boot — пины BOOT0+BOOT1(PB2), а не option-бит nBOOT1 — в тексте, таблице, Trail и Q4; «техник заземляет пин» — BOOT0 надо подтянуть к VDD) | IWDG_WINR в структуре F4; порядок 0x5555→0xCCCC | нет | требует правки`

### Технические ошибки
1. **`content.md:451–453, 476–480, 508–509, 785–786, 797`** — «On STM32F4, if `BOOT0 = 1` (plus the option bit `nBOOT1`), it starts the vendor's ROM bootloader»; таблица «System memory: BOOT0 = 1 + nBOOT1»; Trail-ответ и Q4 «`nBOOT1`». На STM32F405/407/415/417 (RM0090 Rev 19 §2.4 «Boot configuration», Table 2) режим задаётся **двумя пинами**: BOOT0 и **BOOT1 = PB2**: `BOOT1=x, BOOT0=0` → Main Flash; `BOOT1=0, BOOT0=1` → System memory; `BOOT1=1, BOOT0=1` → Embedded SRAM. Option-бит `nBOOT1` существует у F0/F3/L0/L4/G0 (там BOOT1 в option bytes). На F42x/F43x добавлен option-бит BFB2 (dual-bank boot), но не nBOOT1. Ошибка тиражируется в тест (Q4 засчитывает неверный ответ как правильный).
2. **`content.md:437, 439`** — хук: «A technician **grounds** one pin, plugs in USB, and reflashes over DFU». Для входа в системный загрузчик STM32 BOOT0 нужно **подтянуть к VDD** (=1), а не заземлить; заземлённый BOOT0 — это как раз штатная загрузка из Flash. Урок сам далее пишет «never guess pin polarity» (`:504`).
3. `content.md:635` — `typedef struct { volatile uint32_t KR, PR, RLR, SR, WINR; } IWDG_TypeDef;` — регистр `IWDG_WINR` (0x10) есть у F0/F3/F7/L4/G4/H7, но **отсутствует** у STM32F4 (RM0090 §21.4: KR, PR, RLR, SR). Для «STM32F4 bare-metal» структура неточна (безвредно, т.к. WINR не используется).

### Спорные упрощения
- `content.md:652–660` — порядок инициализации IWDG: 0x5555 → PR → RLR → wait SR → 0xCCCC. RM0090 §21.3.2 предписывает: 0xCCCC (enable) → 0x5555 → PR → RLR → wait SR → 0xAAAA. Порядок урока работает (ключ 0x5555 открывает доступ к PR/RLR и до запуска), но отличается от документированного; для «production-практик» стоит следовать RM.
- `content.md:575–577` — счётчики в `RTC->BKPxR` «переживают сброс при VBAT» — верно, но требует `PWR->CR.DBP=1` и включения PWR clock — не сказано (студент упрётся в запись, которая «не держится»).
- `content.md:695` — «power-on always sets PORRSTF» ✓, но на F4 **любой system reset (IWDG/WWDG/SW) также ставит `PINRSTF`**, т.к. внутренний сброс тянет NRST вниз (RM0090 §6.1.2). Классификатор урока (IWDG раньше PIN) это корректно обходит, но текст объясняет только POR-совпадение.
- `content.md:162` — «RAD750 at 133 MHz» — Curiosity RCE RAD750 работает до 200 МГц (JPL: «up to 200 MHz», типично цитируют 133); ок как цитата dossier.

### Проверенные расчёты (все сошлись)
- IWDG: t = (RLR+1)·PSC/f_LSI; PR=3 → ÷32 ✓ (RM0090 §21.4.2: PR 0..6 → 4,8,16,32,64,128,256; 7 → 256 ✓); (999+1)·32/32000 = 1,000 с ✓; макс 4096·256/32000 = 32,768 с ≈ 32,8 ✓; 2 с → RLR = 1999 ✓.
- LSI 17–47 кГц (DS8626 Table 40: f_LSI min 17 / typ 32 / max 47 кГц) ✓ помечено «Спорно» ✓.
- WWDG: t = t_PCLK1·4096·2^WDGTB·(T[5:0]+1) ✓ (RM0090 §21.4); сброс при T6→0 (0x40→0x3F) ✓; 4096/42e6 = 97,52 мкс ✓.
- Адреса: IWDG 0x4000_3000 ✓; RCC_CSR = 0x4002_3800+0x74 ✓; биты RMVF 24 … LPWRRSTF 31 ✓; SCB_AIRCR 0xE000_ED0C ✓; 0x05FA0004 = VECTKEY|SYSRESETREQ ✓ (ARMv7-M ARM §B3.2.6).
- BOR F4: Level 3 ≈ 2,70–2,85 В, Level 2 ≈ 2,40–2,52, Level 1 ≈ 2,10–2,22, off ≈ 1,72 В (DS8626 Table 21) — «1.7–2.7 В» ✓; PVD PLS 2,0–2,9 В ✓ (RM0090 §5.4.1).
- AVR MCUSR PORF/BORF/EXTRF/WDRF ✓; BODLEVEL 1,8/2,7/4,3 В ✓ (ATmega328P DS §28.2).

### Код (10 листингов)
- `iwdg_kick` ✓; FreeRTOS supervisor ✓ (флаги `volatile` — для однословных ок); asm `movw r1,#0xAAAA; str` ✓; Zephyr wdt API ✓ (`wdt_install_timeout`/`wdt_setup`/`wdt_feed`, `WDT_FLAG_RESET_SOC`) — актуален для Zephyr 3.x/4.x.
- PVD_IRQHandler — псевдокод ✓; AVR — комментарий.
- asm SYSRESETREQ + `dsb` ✓ (Arm рекомендует DSB после записи AIRCR).
- `iwdg_start_1s` ✓ (см. порядок); `reset_cause_read_and_clear` ✓ логика приоритетов разумна; `RCC_CSR |= RMVF` — RMW сохраняет LSION ✓.
- MISRA: `for(;;);` ✓; enum ✓; magic numbers `0x5555` без #define — стиль.

### Сильные стороны
Лестница эскалации, progress-monitoring, «reboot is a data point», честный overclaim-guard по ISO 26262/IEC 61508 — сильнейший урок первых пяти модулей по инженерной зрелости.

## 05/02 Power modes, telemetry, field diagnostics (869 строк, 111 КБ) — прочитан полностью
**Тема:** WFI/WFE, SCB->SCR биты, Sleep/Stop/Standby/Shutdown, энергобюджет (duty cycle), FreeRTOS tickless idle + lost-wakeup guard, health_record_t, fault_trace_t + CFSR/addr2line.
**Строка A:** `05/02 | power modes, energy budget, tickless idle, telemetry, fault trace | 0 фактических ошибок; 3 спорных упрощения (гипербола «нет DSB → умер за 2 дня»; «struct сравнима побайтно» при padding; ISB после WFI «перечитывает тактирование») | — | нет | корректно`

### Технические ошибки
— не найдено. Проверены: биты SCR (SLEEPONEXIT=1, SLEEPDEEP=2, SEVONPEND=4 — ARMv7-M ARM §B3.2.7) ✓; FreeRTOS API (`configUSE_TICKLESS_IDLE`, `configEXPECTED_IDLE_TIME_BEFORE_SLEEP`, `portSUPPRESS_TICKS_AND_SLEEP`, `eTaskConfirmSleepModeStatus`→`eAbortSleep`) ✓; «WFI возвращается при pending IRQ даже при PRIMASK=1» ✓ (ARMv7-M ARM §B1.5.17); авто-стек 8 слов ✓; CFSR = UFSR|BFSR|MMFSR, BFAR/HFSR ✓ (§B3.2.15–B3.2.18); PWR->CSR (F4) / PWR->SR1 (L4) флаги SBF/WUF ✓; Voyager-1 FDS-сбой ноябрь 2023 → апрель 2024 ✓.

### Спорные упрощения
1. `content.md:53–55, 83–85, 169–171, 176–177` — хук: прототип «умер за два дня» из-за отсутствия `DSB` перед `WFI`; механика: «запись, вооружающая RTC, зависла в write buffer → будильник поставлен после засыпания → проснёмся на событие позже». Arm рекомендует DSB перед WFI/WFE (Cortex-M4 TRM r0p1 §… «Power management»; Arm AN321 §4.9) для завершения памятных транзакций перед clock-gating — рекомендация верна, но типичный наблюдаемый симптом отсутствия DSB — **ложное немедленное пробуждение** (ещё не сброшенный pending-флаг), а не «пропуск первого пробуждения». На Cortex-M3/M4 write buffer дренируется до входа в сон (TRM: «processor waits for outstanding memory transactions»). Причинно-следственная связь хука преувеличена; барьер оставить, историю смягчить.
2. `content.md:83, 140, 154, 166, 703` — `__ISB()` после `__WFI()` «чтобы забранные вперёд инструкции перечитали новую настройку тактирования». ISB не связан с тактированием; он нужен после изменений, влияющих на instruction stream (VTOR, MPU, CONTROL, cache/flash-ускоритель). После WFI ISB безвреден, но обоснование неверное.
3. `content.md:495–513` — `health_record_t` «поля, что машина сравнит побайтно по всему флоту» — структура с `uint8_t schema_ver` + `uint32_t` содержит 3 байта padding (implementation-defined, C11 §6.7.2.1p15); для wire-формата нужна сериализация/`__attribute__((packed))` + фиксированный endianness. MISRA C:2012 Rule 19.? / CERT DCL39-C (не передавать структуры с padding наружу). Урок про «сравнимые записи» этого не оговаривает.
4. `content.md:842, 852` — источники: «ASRP FreeRTOS RU course, "Производительность"» (ссылка на каталог курсов) и «FreeRTOS most widely deployed — https://github.com/zephyrproject-rtos/zephyr (comparison)» — репозиторий Zephyr как источник о распространённости FreeRTOS нелогичен.
5. `content.md:267` — «Mars rovers power down each Martian night… to save energy in the cold» — Curiosity/Perseverance питаются от MMRTG (постоянная мощность), «сон» — управление тепловым/энергетическим бюджетом батарей; формулировка ок как популяризация, но без источника.

### Проверенные расчёты (все сошлись)
- (100·1 + 1·99)/100 = 1,99 мА ✓.
- Q_active = 20·0,1 = 2,000 мА·с ✓; Q_sleep = 0,005·9,9 = 0,0495 ✓; I_avg = 2,0495/10 = 0,205 мА ✓; 2000/0,205 = 9756 ч = 406,5 сут ✓; always-on 2000/20 = 100 ч ≈ 4,2 сут ✓.
- Q9: 1200/0,1 = 12 000 ч = 500 сут ✓.
- Challenge (без ответа в уроке): 50 мкА·10 с = 0,5 мА·с; − 0,005·~9,9 ≈ 0,0495 → Q_active ≤ ≈0,45 мА·с.
- fault_trace_t = 4+4+4+4+1+1+2 = 20 байт = 5 BKP-регистров ✓.
- Токи режимов (L4-класс): Stop2 ~1 мкА, Standby ~0,3 мкА, Shutdown ~30 нА — диапазоны урока ✓.

### Код (9 листингов)
- bare-metal sleep ✓ (`#include "cmsis_compiler.h"` — нужен device header для `SCB`); FreeRTOS idle hook ✓ (нужен `configUSE_IDLE_HOOK 1`); asm ✓; FreeRTOSConfig ✓; lost-wakeup guard ✓ (упрощённый порт; реальный порт использует BASEPRI/`portDISABLE_INTERRUPTS`); `health_record_t`, `fault_trace_t` ✓ (padding, см. выше); `enter_stop_mode` ✓ порядок арм→SLEEPDEEP→PWR→DSB→WFI→ISB→clear→clocks — корректен для STM32; addr2line ✓.

### Сильные стороны
Энергобюджет с честной арифметикой; «race to sleep» с формулой P∝CV²f в senior-треке; чёткое разделение RCC->CSR vs PWR status; чёрный ящик с CFSR. Практически готовый материал для лабы по энергопотреблению (ТЗ §C просит «измерение энергопотребления» — здесь есть база, но без методики измерения: шунт/INA226/Power Profiler Kit не описаны).
