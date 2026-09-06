# Модуль 03 — Периферия и драйверные границы

## Метаданные
module.yaml/lesson.yaml — заглушки-описания. content.md модуля: 4 слоя (register/driver/BSP/service) — чисто, но required output («fake-register unit tests», «board or simulator smoke test») не подкреплён ни одной лабой.

## 03/01 GPIO, timers, ADC, UART/I2C/SPI (937 строк, 135 КБ) — прочитан полностью
**Тема:** MMIO/clock/volatile, init-order, GPIO BSRR, таймер PSC/ARR/PWM, АЦП + время выборки, UART/I2C/SPI, «пять классов регистров», worked example на STM32F4.
**Строка A:** `03/01 | GPIO/TIM/ADC/UART/I2C/SPI | 3 ошибки (uart_send пишет DR ДО опроса TXE; USART2 на 84 МГц — APB1 max 42/45 МГц; ответ про «volatile не упорядочивает записи в регистры» противоречит 02/01) | формула выборки (N+1)ln2 vs RM (N+2)ln2 с ссылкой на RM; «~1 м» для I2C не из спецификации | нет | требует правки`

### Технические ошибки
1. **`content.md:677–688` и DRAKON-схема `:640–671`** — `uart_send()` **сначала** пишет `USART2->DR = b`, **потом** ждёт `TXE`. Правильный порядок: дождаться `TXE=1` (Transmit Data Register Empty), затем писать `DR`; либо после записи ждать `TC` (bit 6, Transmission Complete). Запись в `DR` при `TXE=0` затирает байт, ещё не переданный в сдвиговый регистр (RM0090 §30.3.2 «Transmitter … TXE bit … cleared when data written to DR; if TXE=0 writing overwrites»). В уроке 02/01 (`uart_putc`) порядок верный — внутренняя несогласованность курса. Схема ЖДАТЬ/WAIT «Записать байт в DR → Флаг TXE?» кодирует ту же ошибку; лаба и Q13 просят студентов повторить паттерн.
2. **`content.md:749–751, 786–788`** — worked example: «APB1 timer clock f_clk = 84 MHz and a core clock of 84 MHz», затем UART-делитель считается от `f_ck = 84 MHz` для **USART2**. На STM32F405/407 USART2 висит на **APB1** с максимумом **42 МГц** (45 МГц на F42x/43x); 84 МГц — это TIMxCLK = 2×PCLK1 (RM0090 §7.2 «Timer clock», §2.3 «Memory map» — USART2 APB1). При SYSCLK=84 МГц и APB1=42 МГц: `USARTDIV = 42e6/(16·115200) = 22,786` → mantissa 22, frac `round(0,786·16)=13` → 22,8125 → 42e6/(16·22,8125) = 115 068 бод (−0,11 %). Расчёт с 84 МГц верен для USART1/USART6 (APB2). Нужно либо заменить USART2→USART1, либо 84→42 МГц.
3. **`content.md:219`** — ответ на Challenge: «between two `volatile` accesses to *different* addresses it [volatile] does not guarantee ordering visible to the hardware bus — that needs a memory barrier (`DMB`/`DSB`)». Дважды неверно для рассматриваемого случая: (а) ISO C гарантирует, что volatile-обращения не переставляются компилятором друг относительно друга (C11 §5.1.2.3p6, §6.7.3p7); (б) на ARMv7-M обращения к **одному периферийному устройству** в Device memory выполняются в программном порядке (ARMv7-M ARM DDI0403E §A3.5.3, «Device memory … ordered»). Барьер нужен между Normal↔Device и перед действиями, зависящими от завершения (WFI, IRQ enable). Урок 02/01 (`:206–214`) говорит ровно это; 03/01 противоречит.
4. `content.md:737–741` — таблица «пять классов»: `IER.EOCIE` для ADC — на STM32F4 `EOCIE` в `ADC_CR1`; регистр `IER` — у ADC семейств F0/F3/L4/G4. Смешаны семейства без оговорки.
5. `content.md:206, 211` — абзац «Look at those three side by side…» дублируется (EN до и RU после блока Misconception) — сбой сборки текста.

### Спорные упрощения
- `content.md:514–519, 782–784` — формула `t_s ≥ (R_AIN+R_ADC)·C_ADC·(N+1)·ln2` со ссылкой REF-003 (RM). RM0090 §13.3.? даёт `T_S ≥ (R_AIN+R_ADC)·C_ADC·ln(2^(N+2))` = (N+2)·ln2 (¼ LSB). Урок честно выводит свою (½ LSB) в Deeper — но приписывает её RM. Числа RM для F4: `R_ADC ≤ 6 кОм`, `C_ADC = 4 пФ` ✓ (DS8626 Table 67).
- `content.md:606–612` — «bus kept under about one meter» — не из UM10204 (там только 400 пФ и время нарастания); правило большого пальца, ссылка REF-003 неуместна (нужен NXP UM10204 Rev. 7, §7.1, Table 10).
- `content.md:203` — «`gpio_pin_configure_dt` — clock+mux+mode in one call»: в Zephyr тактирование и pinctrl выполняются в `init` драйвера при загрузке, `configure` задаёт только режим пина.
- `content.md:340` — хук про «for-loop delay… new compiler optimizes differently» — корректно.

### Проверенные расчёты (все сошлись, кроме UART-частоты)
- 84e6/(8399+1) = 10 000 Гц ✓; 84e6/(8400·5000) = 2 Гц ✓; CCR1 = 2500 = 50 % ✓.
- SysTick 84 МГц/1 мс = 83 999 ✓; 48 МГц/2 мс = 95 999 ✓.
- PWM 1 кГц @48 МГц: PSC=0, ARR=47 999, 25 % → 12 000 ✓, 30 % → 14 400 ✓.
- ADC: 2048·3,3/4095 = 1,6505 В ✓. t_s: 16 кОм·4 пФ = 64 нс; ×13 = 832 нс; ×0,693 = 577 нс ≈ 0,58 мкс ✓ (по формуле урока).
- UART: 84e6/(16·115200) = 45,573 ✓; 0,5729·16 = 9,17 → 9 ✓; 45,5625 → 115 226 бод ✓, ошибка 0,023 % ✓ — арифметика верна, **исходная частота для USART2 неверна** (см. ошибку 2).
- I2C: 100/400 кбит/с, 7 бит, 400 пФ ✓ (UM10204). ±2–3 % на сторону — правило, помечено «Спорно» ✓.
- GPIOA_BSRR = 0x4002_0018 ✓; RCC_AHB1ENR 0x4002_3830 ✓; USART2 0x4000_4400 ✓.

### Код (10 листингов)
- RCC enable + `(void)RCC_AHB1ENR` read-back ✓ (закрывает errata-задержку — лучше, чем в 01/01).
- asm `orrs r2,r2,#1` ✓.
- Zephyr `GPIO_DT_SPEC_GET`/`gpio_pin_configure_dt` ✓ (Zephyr ≥ 3.x API).
- BSRR C ✓; asm BSRR ✓.
- FreeRTOS `vTaskDelayUntil` — устаревшее имя, в FreeRTOS ≥ 10.4 рекомендуется `xTaskDelayUntil` (возвращает BaseType_t); компилируется.
- `TIM3->PSC/ARR/CCR1/CR1` — фрагмент без включения OC-режима (`CCMR1.OC1M=PWM1`, `CCER.CC1E`) — «ШИМ» не заработает; для иллюстрации PSC/ARR достаточно, но подпись «50% duty for PWM» вводит в заблуждение.
- `uart_send` — см. ошибку 1; MISRA: `timeout--` внутри условия (Rule 13.3 — side effect в выражении с ++/--) — advisory.
- QNX `open("/dev/ser1")`/`write` ✓ (без проверки fd — ERR33-C, урок 02/02 сам это запрещает).

### Библиография
REF-001/003/004/005/011/013 + UM10204 назван в «Open standards» без ревизии/URL. Реальные ссылки ASRP — снова на пустой сабмодуль.

## 03/02 HAL, BSP, bare metal, test seams (825 строк, 101 КБ) — прочитан полностью
**Тема:** слои bare-metal/HAL/BSP/app, три шва (vtable / link-time / parameter), volatile≠barrier, init-order, UART BRR, фейк-драйвер, objdump-проверка.
**Строка A:** `03/02 | HAL/BSP/seams, fake driver, BRR | 2 ошибки (asm `strb` в USART_DR — RM требует 16/32-бит доступ; битые пути `microelectronics-course/...` на ASRP-статьи) + ссылка на несуществующий «LAB-03 из README модуля» | «QNX >50% dashboards» как факт (vendor claim) | нет | корректно, мелкие правки`

### Технические ошибки
1. `content.md:481` — asm `strb r2, [r1]` (байтовая запись в `USART_DR`). RM0090 Rev 19 §30.6 «USART registers»: «The peripheral registers have to be accessed by half-words (16 bits) or words (32 bits)». Байтовый доступ к APB-регистрам USART не документирован; правильно `strh`/`str`. В C-версии (`r->DR = buf[i]`) запись 32-битная ✓ — asm-листинг расходится с C.
2. `content.md:767–768, 803–805` — ссылки `[ASRP-I2C]`, `[ASRP-BITS]`, `[ASRP-ELEC]` указывают на `microelectronics-course/knowledge/arcanum12th-documents/...` — это путь в **другом** репозитории (курс микроэлектроники), не относительный и не существующий здесь; плюс сабмодуль пуст. Битые ссылки (нарушение §6a enhanced-standard).
3. `content.md:664/666` — «Deliverable is the LAB-03 artifact from the module README» — в `modules/03-peripherals-drivers/README.md` нет LAB-03; в labs/README LAB-03 — «GPIO, timers and interrupt latency» (не seams), в COURSE_CALENDAR LAB-03 — «GPIO/timer latency». Ссылка на несуществующий артефакт.

### Спорные упрощения
- `content.md:432, 796` — «QNX (>50% of dashboards)» подано как факт; в `embedded-in-real-vehicles.md` §2.1 это «Reported >50% market share» (vendor PR). Нарушение собственного integrity rule (vendor marketing ≠ proof).
- `content.md:404` — «Set the mode before the pin mux and the first byte can be lost» — правдоподобно (глитч на TX при переключении AF), но без источника; в RM0090 рекомендуется настраивать AF до включения TE — ок как правило.
- `content.md:318` — «две volatile-записи железо всё ещё может переставить» — верно для Normal memory, неверно для Device memory одного периферийного блока (см. 03/01 ошибка 3); формулировка размыта.

### Проверенные расчёты
- 16e6/(16·9600) = 104,1667 ✓; frac round(0,1667·16)=round(2,67)=3 ✓; BRR = 0x683 ✓ (совпадает с примером RM0090 §30.3.4).
- 8e6/(16·9600) = 52,083 ✓; frac 1 ✓; BRR = 0x341 ✓.
- Биты SR/CR1 (TXE 7, TC 6, RXNE 5; UE 13, TE 3, RE 2, RXNEIE 5) ✓ RM0090 §30.6.1/30.6.4.

### Код (9 листингов)
- Zephyr `DEVICE_DT_GET(DT_NODELABEL(usart2))` + `uart_poll_out` ✓.
- FreeRTOS `xQueueSend(..., portMAX_DELAY)` ✓ (из ISR так нельзя — не оговорено, но контекст task).
- POSIX `write(fd,&c,1)` ✓ (без проверки результата — ERR33-C).
- asm poll-then-send ✓ по логике (см. strb).
- `stm32_write` ✓ корректный порядок TXE→DR, bounded wait ✓; `return (int)len` size_t→int narrowing (MISRA 10.8) — мелочь.
- `hal_uart.h` vtable ✓; `fake_write` ✓ (fail_after семантика: «отказ, если fail_after < len» — не «на N-м байте», как обещано в тексте «fail on 3rd»).
- Структура регистров `volatile uint32_t SR, DR, BRR, CR1, CR2, CR3` ✓ порядок F4.

### Сильные стороны
Чёткая методология seams (Feathers), честная граница «green host test ≠ pin toggled», реальный objdump-критерий. Один из наиболее «инженерных» уроков.
