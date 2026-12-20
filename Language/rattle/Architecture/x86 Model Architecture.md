---
title: "x86 Model Architecture"
aliases:
  - "x86-model architecture"
tags:
  - rattle
  - architecture
  - x86
type: architecture
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "x86-model — двойная Lean/AnTT модель процессора, Linux-процессов, исполняемый runner и demo-компилятор с теоремой CompilerCorrect."
---

# x86 Model Architecture

> **TL;DR.** `x86-model` — не эмулятор ради скорости, а формальная
> операционная семантика: 894 файла в `x86/` описывают ISA, память, paging,
> прерывания и виртуализацию, 244 в `x86-user/` — Linux-процессы; рядом
> Lean-runner, исполняющий реальные бинарники, и `x86-demo` с теоремой
> `CompilerCorrect`. Утверждения о соответствии реальным чипам и Linux
> **тестируются, но не доказываются**; модель односторонняя и не описывает
> время, кеши и спекуляции.

## Части модели

| Каталог | Файлов | Строк | Роль |
|---|---:|---:|---|
| `x86/` | 894 | 152 413 | ISA, decode/encode, память, paging, interrupts, VMX/SVM, Lean+AnTT |
| `x86-user/` | 244 | 49 735 | `UserMachine`, Linux-интерфейс, загрузка и системные вызовы |
| `x86-run/` | 52 | 8 201 | исполняемая интерпретация семантики, запуск ELF и boot Linux |
| `x86-demo/` | 35 | 4 481 | маленький верифицированный компилятор выражений |
| `x86-examples/` | 50 | 889 | Linux, Doom, GCC, Python, nginx, Java, KVM, Lean — см. [[x86 Examples and Evidence]] |
| `third_party/` | 102 | 17 243 | XED и другие опоры |

В `x86-model` 639 `.lean` и 633 `.antt`; у большинства модулей есть пара:
Lean-версия для исполнения и AnTT-версия для теорем Rattle. Они не
эквивалентны по построению: документ прямо говорит, что Lean-версию тестят, а
AnTT-версию *предполагают* эквивалентной. См.
[source:rattle/docs/THREAT_MODEL.md::The machine model].

## Сборка и запуск

Модель `x86` и `x86-user` развивается в двух версиях — Lean и AnTT; `x86-run`
и `x86-demo` существуют только в Lean, а `x86-examples` — это скрипты поверх
раннера. Модель следует описанию Intel/AMD и добавляет специализации для
нескольких наблюдавшихся семейств чипов; `x86/docs/COVERAGE.md` перечисляет
пропуски. [source:x86-model/README.md::formal model of x86 processors developed in both Lean and AnTT]
[source:x86-model/README.md::runner and the compiler are only provided as Lean implementations]

Lean-часть собирается через `elan`/`lake`, AnTT-часть — через `ANTT_HOME` и
`env.sh` (он кладёт `antt` в `PATH` и подключает библиотеки).
`./env.sh ./build_all.sh` строит всё, `lake build` — только Lean. `x86-run`
требует x86-64 Linux, C-компилятора и Linux 6.7+ для процессов; на других
платформах обе сборки его пропускают. Это и объясняет, почему в нашем
исследовании запуски не выполнялись — снимок исследован на macOS.
[source:x86-model/README.md::to build all Lean and AnTT components]
[source:x86-model/README.md::needs x86-64 Linux and a C compiler]

`x86-run` — **не sandbox**: он выполняет многие системные вызовы гостя на
машине-хозяине, поэтому недоверенный код нужно запускать в виртуальной
машине; для записи файлов есть `--box`. [source:x86-model/README.md::The runner is not a security sandbox]
`x86-demo` демонстрирует end-to-end путь: README приводит пример
`compile 1 2 add 7 mul neg` → программа, которая печатает `-21` и нативно,
и под `x86-run`. [source:x86-model/README.md::Both print -21]

## Композиция

```mermaid
flowchart TB
  LEAN["Lean 4\nX86 / X86User / X86Run"] --> CORE["x86: ISA, decode, encode, memory order, paging, interrupts, virtualization"]
  ANTT["AnTT\nX86 / X86User"] --> CORE
  CORE --> USER["x86-user: UserMachine + Linux kernel interface"]
  USER --> RUN["x86-run: runner, loader, boot"]
  USER --> DEMO["x86-demo: compiler expressions → ELF"]
  CORE --> CLAIM["CLAIM.md: tested, not proved"]
  USER --> CLAIM
  RUN --> CHECK["Reached: каждый шаг runner — Step модели"]
  DEMO --> THM["CompilerCorrect: ELF выводит значение выражения"]
  CORE --> THM
```

> **Объяснение по Фейнману.**
> **Что происходит.** `x86` описывает состояние процессора и каждый шаг
> выполнения инструкции, включая TSO-порядок памяти, страницы и прерывания.
> `x86-user` надстраивает над этим процессы Linux: адресное пространство,
> системные вызовы, сигналы, потоки, allocator и world. `x86-run` исполняет
> эти определения, а `x86-demo` доказывает для конкретного языка, что
> выпущенный ELF печатает результат выражения. **Почему так.** Rattle нужно
> не «примерно знать» x86, а иметь семантику, на которой можно строить
> `IsCompiledFrom`. При этом реальный чип и Linux сложнее любой модели:
> поэтому есть отдельный документ `CLAIM.md`, который говорит, при каких
> допущениях реальный запуск моделируется, и перечисляет, где модель может
> застрять. **Аналогия.** Это подробная карта города с обозначенными
> проходимыми улицами: доказательство по карте верно, если карта
> соответствует городу; отдельная таблица сообщает, где карта устарела и чего
> она не обещает. **Привязка к коду.** Предикаты Run — 
> [source:x86-model/x86/lean/X86/Theory/Theorems.lean::RunsAreEx86];
> `CompilerCorrect` — [source:x86-model/x86-demo/X86Demo/Compiler.lean::CompilerCorrect];
> состояние runner'а — [source:x86-model/x86-run/X86Run/Run/Engine/Turn.lean::Reached];
> граница `UserMachine` — [source:x86-model/x86-user/lean/X86User/Machine/UserMachine.lean::UserMachine].

## Что доказано, что проверено, что допущено

- **Доказано в Lean**: несколько relations о модели памяти и процессах;
  например `RunsAreEx86`, `MemoryIsEx86`, `Ex86IsTso`, а также
  `CompilerCorrect` для demo-компилятора. Это утверждения о **модели**, не о
  физическом чипе.
- **Проверено действиями**: runner исполняет ELF под семантикой; его `Reached`
  говорит, что состояние достигнуто шагами модели и из `Origin`. Это
  свидетельство выполнимости, не доказательство того, что guest корректен.
- **Допущено / протестировано**: `CLAIM.md` связывает модель с реальными
  Intel Haswell+ / AMD Zen+; совпадение проверено экспериментами и аудитом,
  но не формально. Существуют намеренно допустимые «лишние» запуски; модель
  может не покрыть редкие исполнения, транзакции, устройства и т. п.
  README добавляет объём проверки: heavy red-teaming by Claude и массовый
  fuzz testing на реальном железе; вывод тот же — tested, not proved.
  [source:x86-model/README.md::heavy red-teaming by Claude]
- **Не обещано**: timing, caches, power, speculation, bounds на прогресс
  (машина не обязана иметь fair run), безопасность гостя.

## Почему x86-model — обязательная часть чтения Rattle

Rattle доказывает свойства о MIR и переносит их на ELF через `IsCompiledFrom`,
где исполняемый файл запускается как процесс `x86-model`. Поэтому вопрос «что
доказано о программе?» нельзя отделить от следующих вопросов:

1. верна ли модель процессора и Linux на требуемом классе запусков;
2. учтены ли в ней нужные инструкции, страницы, системные вызовы и потоки;
3. не находятся ли конкретные используемые формы в списке исключений.

Эти вопросы обсуждаются в [[Backend Refinement]] и
[[Trusted Base and Threat Model]]. Формальный интерфейс процесса и
мир (`UserMachine`, `World`) разобран в [[x86 User Machine and Runner]].

## Связи

- [[Home]] · [[Rattle HLD]] · [[Trusted Base and Threat Model]]
- [[x86 User Machine and Runner]] · [[x86 Examples and Evidence]] · [[Backend Refinement]]
