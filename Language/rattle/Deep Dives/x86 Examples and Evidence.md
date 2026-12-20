---
title: "x86 Examples and Evidence"
aliases:
  - "x86-examples"
  - "Восемь примеров x86-model"
tags:
  - rattle
  - deepdive
  - x86
type: deepdive
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "Восемь сценариев x86-examples — Linux, KVM, Doom, GCC, Java, Lean, nginx, Python: сколько шагов модели, что доказывается достижимостью и почему это слабые тесты правил."
---

# x86 Examples and Evidence

> **TL;DR.** `x86-examples` запускает на формальной модели восемь реальных
> систем: Linux загружается с reset на четырёх процессорах, KVM поднимает
> второй Linux, Doom рисует 70 кадров, GCC собирает ray tracer, Java
> запускает OpenJDK JIT, Lean проверяет теорему о модели, nginx отвечает по
> TLS 1.3, Python исполняет CPython+NumPy. Каждый прогон доказывает
> достижимость состояний в модели — но **не** корректность программы.
> Примеры намеренно названы слабыми тестами: много ошибок в правилах модели
> они не замечают.

## Что и за сколько

Время — оценка для Intel Sapphire Rapids; «шаги» — шаги small-step модели.

| Пример | Что запускается | Шагов | Минут |
|---|---:|---:|---:|
| `linux` | Linux 7.0 с reset на четырёх процессорах до shell | 52 млн | 9 |
| `kvm` | То же ядро на одном процессоре загружает Linux в VM | 48 млн | 15 |
| `doom` | Doom рисует 70 кадров | 250 млн | 15 |
| `gcc` | GCC собирает ray tracer и затем запускает его | 230 млн | 14 |
| `java` | OpenJDK с JIT-компиляторами и collector | 150 млн | 11 |
| `lean` | Lean проверяет доказательство о самой модели | 720 млн | 50 |
| `nginx` | Веб-сервер отвечает по TLS 1.3 | 43 млн | 3 |
| `python` | CPython с потоками, SQLite и NumPy | 340 млн | 17 |

Каждый каталог примера имеет один `run.sh`: он скачивает нужное, запускает
и сравнивает результат с `expected`. Первый запуск собирает `../x86-run`
за несколько минут на 16 ядрах и может скачать Lean. Оценки — не наши
измерения: в этом исследовании примеры не запускались.
[source:x86-model/x86-examples/README.md::Linux 7.0 boots from reset on four processors]

Верхний `x86-model/README.md` для `linux/run.sh shell` указывает **5 минут**,
тогда как `x86-examples/README.md` даёт для Linux **9 минут**. Документы
расходятся; мы не измеряли ни один из вариантов и не выбираем одно значение
молча. Это пример того, почему тайминги в вики помечены как оценки.

## Что именно исполняется

```mermaid
flowchart TB
  RUN["<name>/run.sh:\nскачать, запустить, сравнить с expected"] --> BUILD["первый запуск:\nсобрать ../x86-run"]
  RUN --> MODE{"какой слой модели?"}
  MODE -->|"linux, kvm"| MACH["x86: whole machine\nпрошивка, ядро, программы"]
  MODE -->|"doom, gcc, java, python, nginx"| PROC["x86-user: процесс\nпамять, потоки, signals"]
  PROC --> HOST["внешний мир отвечает\nо файлах, сокетах, времени"]
  MACH --> STEP["x86-run: шаги семантики"]
  PROC --> STEP
  STEP --> DIFF{"вывод = expected?"}
  DIFF -->|"да"| REACH["состояния достижимы в модели"]
  DIFF -->|"нет"| FAIL["ошибка примера"]
  REACH --> LIMIT["но не доказано:\nпрограмма верна / Defined / все запуски"]
```

> **Объяснение по Фейнману.**
> **Что происходит.** Каждый `run.sh` загружает нужные файлы Ubuntu 26.04
> (кроме Lean и ядра), строит `x86-run` и исполняет сценарий по шагам
> модели. `linux` и `kvm` идут по машине целиком: с reset, прошивкой, ядром
> и программами. Остальные — как процесс `x86-user`: спецификация Linux
> обрабатывает память/потоки/сигналы, а компьютер-хозяин отвечает за файлы,
> сокеты и время. Затем вывод сравнивается с ожидаемым. **Почему так.**
> Проверка достижимости состояния в модели — это свидетельство, что модель
> достаточно выразительна для реального ПО, а не доказательство его
> корректности. Именно поэтому авторы прямо называют примеры слабыми
> тестами: даже специально сломанные правила модели многие прогоны не
> замечают. **Аналогия.** Испытание на стенде показывает, что двигатель
> вообще проворачивается; оно не доказывает, что он не заклинит на другой
> нагрузке, а стенд с намеренно перевёрнутым датчиком может всё равно
> выдать «исправен». **Привязка к коду.**
> [source:x86-model/x86-examples/README.md::Every state is proved reachable in the model];
> [source:x86-model/x86-examples/README.md::The examples are weak tests of the model's rules].

## Чего эти запуски не доказывают

- **Достижимость ≠ корректность.** README: запуск показывает, что модель
  может исполнить программу, а не что программа корректна или `Defined`, и
  не что все запуски заканчиваются хорошо.
  [source:x86-model/x86-examples/README.md::A run shows that the model can run the program]
- **Слабые тесты правил.** Все примеры, кроме `lean`, гонялись на копиях
  модели с намеренно сломанными правилами; многие прогоны всё равно прошли.
  Ни один не заметил, что арифметика перестала устанавливать parity flag.
  [source:x86-model/x86-examples/README.md::None noticed when arithmetic never set the parity flag].
- **Процессные примеры без `fork`/`execve` и без сбоя записи**: их
  системная поверхность уже, чем у обычной программы.
  [source:x86-model/x86-examples/README.md::The programs that run as processes never fork or call]
- **Нет проверки memory order**: процессы пишут прямо в память, а
  загруженные процессоры исполняются по очереди и успевают опустошить
  буферы до следующего. [source:x86-model/x86-examples/README.md::No example exercises memory order]
- **Ранний fetch разрешён моделью**, поэтому у программ, меняющих код,
  включая Java, есть stuck-запуски; `x86-run` сам никогда не фетчит раньше.
  [source:x86-model/x86-examples/README.md::never fetches early]
- **Lean и `io_uring`**: Lean запрашивает `io_uring`; `x86-run` его
  отвергает, а Linux по умолчанию — нет. Это ещё одна граница, которую
  README не скрывает. [source:x86-model/x86-examples/README.md::Lean asks for]

## Требования и практическая цена

- x86-64 Linux 6.7+ для процессов, Lean, GNU-tools, `gcc`, `curl`, `zstd`;
  для `linux`/`kvm` — также `make`, `flex`, `bison`, `bc`, `libelf-dev`.
- Процессорам нужны Haswell, Gracemont или Zen+; Landlock; 9 GiB адресного
  пространства. Сборка требует около 1 GiB на поток Lean, поэтому её
  запускают без `ulimit -v`. Не использовать `sudo`.
- Путь к каталогу не должен содержать пробелов и двоеточий.
- До старта: `downloads` ≈ 390 МБ; `work` распаковывается до ≈ 2,5 ГБ.
  `MIRROR` переопределяет Ubuntu-зеркало; `packages` содержит хеши файлов.
- Кроме Lean и ядра, программы — немодифицированные файлы Ubuntu 26.04;
  ядро собрано из исходников Ubuntu, а `linux/run.sh ubuntu` загружает
  Ubuntu-шное ядро. [source:x86-model/x86-examples/README.md::390 MB for all]

## Зачем читать примеры в контексте Rattle

Они образуют важный, но ограниченный слой свидетельства между `x86-model`
и `CLAIM.md`: показывают, что formal семантика выдерживает масштаб Linux,
JIT и TLS, но не заменяют ни доказательство соответствия железу, ни тесты
корректности программ. Это та же граница, что у `x86-demo` и
`CompilerCorrect`: работающий пример не равен теореме. См.
[[x86 Model Architecture]], [[x86 User Machine and Runner]] и
[[Trusted Base and Threat Model]].

## Связи

- [[Home]] · [[x86 Model Architecture]] · [[x86 User Machine and Runner]]
- [[Open Questions and Limits]] · [[Test Map]] · [[Trusted Base and Threat Model]]
