---
title: "MIR Semantics and Program Logic"
aliases:
  - "Rattle MIR semantics"
tags:
  - rattle
  - architecture
  - semantics
type: architecture
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "MIR как дерево выборов, операций и вызовов; история и world моделируют потоки и гонки; triple и separation logic доказывают контракты."
---

# MIR Semantics and Program Logic

> **TL;DR.** Семантика Rattle не прячет недетерминизм в метатеории: функция —
> это дерево выборов, операций, вызовов и возвратов; машина исполняет эти
> деревья в потоках, хранит историю видимых обращений и объясняет гонки,
> память, системные вызовы и честное завершение. Программа-логика (triple,
> ownership, separation logic) доказывает контракт именно над этим деревом.

## Слои семантики

| Библиотека | Что определяет | Ключевые сущности |
|---|---|---|
| `semantics/language` | синтаксис MIR, значения, типы, раскладка, операции | `Term`, `Place`, `Statement`, `Layout`, `MemoryOp` |
| `semantics/integers`, `ieee`, `floats` | целая и вещественная арифметика, NaN, округление | `Float`, `Round`, `Integer` |
| `semantics/trees` | деревья выбора и вызовов | `Tree`, `Node`, `Choice` |
| `semantics/denotation` | что делает инструкция: дерево исходов | `run_rvalue`, `run_action`, `Platform` |
| `semantics/memory` | блоки, адреса, provenance, частичная память | `Memory`, `Block`, `Pointer` |
| `semantics/machine` | потоки, история, world, планирование | `State`, `History`, `World`, `Run` |

В `logic/semantics/language/src/Syntax.antt` описаны `Ty`, `Term`, `Place`,
`Operand`, `Statement`; в `logic/semantics/machine/src/Machine.antt` —
`Outcome` и `State`; в `trees/src/Tree.antt` корень дерева — `Tree`.
[source:rattle/logic/semantics/language/src/Syntax.antt::Term]
[source:rattle/logic/semantics/machine/src/Machine.antt::State]
[source:rattle/logic/semantics/trees/src/Tree.antt::Tree]

## Как устроена машина

```mermaid
flowchart TB
  SYN["MIR: Term, Place, Statement"] --> TREE["Tree: Choice, Operation, Call"]
  DEN["Denotation: операция → дерево"] --> TREE
  TREE --> MACH["Machine: threads, State, Step"]
  MEM["Memory: блоки и provenance"] --> MACH
  HIST["History: views и access conflict"] --> MACH
  WORLD["World: запросы, ответы, таймеры, сигналы"] --> MACH
  MACH --> FAIR["Fairness: Run, Terminates, Deadlocked"]
  LOGIC["Logic: Triple, Ownership, Sep, Spec"] --> GUAR[Guarantees: IsCorrect, IsVerified]
  FAIR --> GUAR
  MACH --> GUAR
```

> **Объяснение по Фейнману.**
> **Что происходит.** Операция MIR превращается в дерево возможных исходов:
> выбор ветви, чтение памяти, вызов, возврат или fault. Поток исполняет это
> дерево шаг за шагом; `History` хранит, какие обращения уже видны потоку, а
> `World` — запросы/ответы, таймеры и сигналы. Нарушение `Tree`-семантики
> (undefined behavior) отделено от определённого `abort`: fault может дать
> произвольный результат, abort — это явный исход. `Fairness` задаёт, что
> значит «бесконечный запуск» и когда завершение обязательно.
> **Почему так.** Одна и та же программа компилируется и оптимизируется
> разными способами; если семантика спрятана в реализации, контракт нельзя
> перенести через backend. Дерево с явными вызовами оставляет каждую функцию
> независимым значением, а `History`/`World` не дают коду «читать будущее»
> другого потока. **Аналогия.** Это шахматный этюд: дерево вариантов известно
> заранее, партия — его проход, а судья знает, какие ходы уже видны; гонка —
> это попытка одновременно переставить фигуру и получить ответ, который эта
> перестановка ещё не создала. **Привязка к коду.**
> `Tree` — [source:rattle/logic/semantics/trees/src/Tree.antt::Tree];
> `History` — [source:rattle/logic/semantics/machine/src/History.antt::History];
> `World` — [source:rattle/logic/semantics/machine/src/World.antt::World];
> `Run` — [source:rattle/logic/semantics/machine/src/Fairness.antt::Run].

## Программа-логика

`logic` — это не один парсер контрактов, а несколько уровней:

- `assertions`, `triples`, `ownership`, `specs` — состояния, тройки, займы,
  владение и форма контракта;
- `sep` — separation logic и её adequacy;
- `types` — правила lifetime/borrow, `contracts` — вызовы и связывание;
- `statements` — цели и леммы, которые соединяют доказательства;
- `typing`, `checker` — правила проверки безопасного кода;
- `guarantees` — итог `IsVerified` для программы;
- `floats`, `coroutines`, `futures`, `assembly`, `foreign`, `linux` — расширения.

Root-файл `logic/README.md` задаёт три принципа, без которых схема не
понятна: функция означает дерево; контракт — `Spec`, а `requires`/`ensures`
— сахар; `IsCorrect` и `IsVerified` связывают `main` с семантикой MIR. Ключевой
факт: **доказательства видят контракты вызываемых функций, а не их тела**; только
отдельная лемма связи между крейтами соединяет вызывающего и вызываемого.

`IsVerified` — [source:rattle/logic/guarantees/src/Verified.antt::IsVerified];
формы спецификаций — [source:rattle/logic/specs/src/Forms/Picking.antt::Contract].
Полная карта — [[Logic Library Map]].

## Что важно не перепутать

- Fault (undefined behavior) и abort (определённый исход с причиной) —
  разные вещи. Контракт может запретить abort, но не делает fault хорошим.
- `terminates`/`total` — свойства при условии fair run; системный вызов может
  блокироваться, поэтому total-код не делает IO.
- Потоки и гонки — часть модели, а не побочный комментарий: конфликт
  обращения с невидимым уже обращением фиксируется как гонка.
- MIR не знает lifetimes, drop, closure, `Box`, allocator и `join`; это
  библиотеки и правила поверх MIR. Поэтому доказанная память зависит от
  контрактов stdlib.

## Связи

- [[Home]] · [[Rattle HLD]] · [[MIR]] · [[Contract and Triple]]
- [[Contracts and Proof Architecture]] · [[Verified Backend and Refinement]]
- [[Logic Library Map]] · [[Trusted Base and Threat Model]]
- [[Rattle Effects and Totality]] — операторы, abort, потоки, async/pin, SIMD и границы total.
