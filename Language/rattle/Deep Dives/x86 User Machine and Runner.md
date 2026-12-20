---
title: "x86 User Machine and Runner"
aliases:
  - "x86-user and x86-run"
tags:
  - rattle
  - deepdive
  - x86
type: deepdive
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "UserMachine — семантика многопоточного Linux-процесса над x86; World и Allocator закрывают окружение, x86-run исполняет ELF, x86-demo доказывает CompilerCorrect."
---

# x86 User Machine and Runner

> **TL;DR.** `x86-user` добавляет к модели процессора `UserMachine`: набор
> потоков, память, Linux-интерфейс, системные вызовы, сигналы, fork/exec,
> allocator и `World` как I/O-автомат. `x86-run` исполняет реальные ELF на
> этой семантике (через host shim для внешнего мира), причём каждое
> достигнутое состояние выводится из `Origin` шагами модели. `x86-demo`
> доказывает `CompilerCorrect` для маленького компилятора выражений.

## Из чего состоит Linux-процесс

`UserMachine` — один набор потоков и одно адресное пространство, общий для
всех процессов модели; `Thread` исполняет дерево инструкций над памятью,
`AddressSpace` отвечает за трансляцию, а `Kernel` описывает переходы при
syscall/fault/interrupt/signal. Конкретный Linux задаётся
`Linux.kernel A scope`: `A` — стратегия allocator'а, `scope` — какие
потомки `fork`/`execve` остаются в модели. Остальное окружение задаёт
`World`: он отвечает на requests, посылает сигналы, управляет таймерами,
страницами и файлами, а также может действовать сам.

Ключевые границы:

- **Не доказано, что настоящая ОС реализует этот интерфейс.** `x86-user` —
  интерфейс, относительно которого доказываются программы; `CLAIM.md`
  описывает, какие реальные запуски ему соответствуют, и эти утверждения
  тестируются, а не доказываются.
- **`Defined`** говорит, что все достигнутые состояния принадлежат
  `Modelled`; **`Partial`** добавляет `post` для завершившихся;
  **`Total`** — что каждый fair run заканчивается. Это разные уровни, их
  нельзя сводить к одному слову «корректно».
- Мир — не пассивный оракул: он сам делает шаги и может менять гонки,
  раскладку файлов и порядок пробуждений; справедливость и `willReply`
  входят в утверждения.

## Поток runner

```mermaid
flowchart TB
  ELF["ELF + Launch"] --> RUN["x86-run: loader, interpreter, Reached"]
  CPU["x86: модель процессора"] --> USER["UserMachine: threads, memory"]
  USER --> RUN
  USER --> KERNEL["Linux.kernel A scope"]
  ALLOC["Allocator A"] --> KERNEL
  WORLD["World: I/O automaton"] --> KERNEL
  RUN --> HOST["host shim: реальные syscalls и файлы"]
  HOST -. "вне модели" .-> OS["реальный Linux"]
  USER --> DEMO["x86-demo: CompilerCorrect"]
  CLAIM["CLAIM.md: tested, not proved"] -.-> OS
```

> **Объяснение по Фейнману.**
> **Что происходит.** `x86-run` загружает ELF и запускает его шаг за шагом
> по `UserMachine`. Когда программа делает системный вызов, семантика
> обращается к `Linux.kernel`; часть операций уходит в host shim, который
> вызывает реальный Linux. `Reached` гарантирует, что состояние runner'а
> получено шагами модели, но не гарантирует, что host-мир соответствует
> реальности. **Почему так.** Если бы runner просто исполнял инструкции «как
> CPU», это была бы ещё одна эмуляционная реализация, а не свидетельство о
> семантике. Поэтому состояния типизированы как `Reached`, а все внешние
> ответы должны пройти через интерфейс `World`. Граница «тестируется, не
> доказывается» проходит между моделью и реальным Linux. **Аналогия.** Это
> стенд, где прибор собран по чертежу; каждое показание стенда можно
> объяснить шагом чертежа, но совпадение чертежа с реальным прибором
> проверяет отдельная таблица испытаний. **Привязка к коду.** `UserMachine` —
> [source:x86-model/x86-user/lean/X86User/Machine/UserMachine.lean::UserMachine];
> `Reached` — [source:x86-model/x86-run/X86Run/Run/Engine/Turn.lean::Reached];
> `CompilerCorrect` — [source:x86-model/x86-demo/X86Demo/Compiler.lean::CompilerCorrect];
> описание claim — [source:x86-model/x86-user/README.md::A small-step semantics for a process under Linux 6.18].

## Что именно доказывает x86-demo

`x86-demo` компилирует простое выражение над 64-битными целыми в ELF,
который печатает результат, и доказывает `CompilerCorrect`: при заданных
условиях на файл, launch, world, seccomp и fair run процесс печатает
значение выражения. Это не доказательство для Rattle-компилятора целиком:
demo использует свою логику `ProofInfra` и только Lean-реализацию; он
показывает, что на этой модели **можно** провести end-to-end доказательство
от физики/арифметики до произвольного вывода.

`x86-run` сам по себе — не security sandbox: host shim делает реальные
системные вызовы, guest может читать файлы своего пользователя, а
ограничения (`confine.c`) — best effort. Это прямо сказано в его README;
использовать runner для недоверенного кода нельзя без виртуальной машины.

## Проверка и доказательства

- `x86/user` и `x86/lean` содержат теоремы `RunsAreEx86`, `MemoryIsEx86`,
  `Ex86IsTso` — они о модели, а не об аппаратуре.
- `x86-run` проверяется тем, что исполнение идёт через семантику:
  `Reached` и равенство ядра `quickKernel_eq`.
- `CLAIM.md` связывает модель с реальным процессором: слева — реальная
  система, справа — множество допустимых запусков модели; утверждение
  одностороннее и имеет список предположений и пробелов (`COVERAGE.md`).
- Модель не даёт прогресса по умолчанию: она не утверждает, что fair run
  существует; это отдельная посылка для теорем.

## Связи

- [[Home]] · [[x86 Model Architecture]] · [[Backend Refinement]]
- [[x86 Examples and Evidence]] · [[Trusted Base and Threat Model]] · [[Open Questions and Limits]]
