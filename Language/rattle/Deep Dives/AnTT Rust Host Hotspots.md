---
title: "AnTT Rust Host Hotspots"
aliases:
  - "AnTT Rust host hotspots"
  - "Rust-хост AnTT по AST"
tags:
  - rattle
  - deepdive
  - antt
  - ast
type: deepdive
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "AST-карта Rust-хоста AnTT: 15,3 млн узлов, 44 620 функций; antt-elab 46,6 %, тесты 34,3 %, топ-функции — сообщения; Plugin/Tactic — точки расширения."
---

# AnTT Rust Host Hotspots

> **TL;DR.** Rust-хост AnTT — 1 604 файла, 15 306 976 AST-узлов,
> 44 620 функций (24 586 методов). `antt-elab` занимает 46,6 % узлов, но
> почти половина его узлов — тесты. За пределами тестов самые длинные
> функции — `word`, `render`, `tell_at_the_horizon` и `lay_out_once`: это
> объяснение и печать, а не kernel. Типы `El`, `Machine`, `Search` и
> трейты `Plugin`/`Tactic` показывают реальную организацию кода.

## Три числа, которые задают масштаб

| Метрика | Все `.rs` | production | tests/benches |
|---|---:|---:|---:|
| файлов | 1 604 | 1 018 | 586 |
| AST-узлов | 15 306 976 | 10 060 614 | 5 246 362 |
| функций | 44 620 | 30 438 | 14 182 |
| методов | 24 586 | 22 587 | 1 999 |
| `impl` | 3 702 | 3 221 | — |
| `struct` | 3 546 | 3 063 | — |
| `enum` | 1 197 | 1 084 | — |
| `call_expression` | 563 671 | 403 220 | — |
| `unsafe_block` | 109 | 101 | — |

Тесты — **34,3 %** всех AST-узлов Rust-хоста, причём у `antt-elab` они
дают 3 438 109 из 7 134 563 узлов (48,2 %). Поэтому рейтинг «по числу
функций» без фильтра по пути склоняется к тестам.

## Крейты по весу

| Крейт/группа | Файлов | Узлов | Функций | Методов | `unsafe` |
|---|---:|---:|---:|---:|---:|
| `antt-elab` | 572 | 7 134 563 | 20 160 | 9 787 | 0 |
| `mathlib/tools` | 76 | 1 378 015 | 2 843 | 1 873 | 8 |
| `antt-tactics` | 188 | 1 213 156 | 3 793 | 3 324 | 0 |
| `antt` (CLI/tests) | 220 | 1 042 478 | 2 778 | 438 | 0 |
| `antt-refiner` | 88 | 895 431 | 2 571 | 2 332 | 0 |
| `antt-text` | 65 | 782 489 | 2 473 | 1 404 | 0 |
| `antt-matches` | 60 | 614 873 | 1 717 | 694 | 0 |
| `antt-values` | 44 | 472 204 | 1 933 | 1 781 | 23 |
| `tools/agda2antt` | 33 | 446 331 | 986 | 299 | 0 |
| `kernel/judge` | 38 | 325 970 | 1 215 | 990 | 33 |
| `kernel/proved` | 75 | 256 698 | 1 478 | 119 | 24 |

`antt-elab` — 46,6 % всех узлов. Production-срез: 3 696 454 узла и
11 151 функция (259 тестовых файлов дают 3 438 109 узлов и 9 009 функций).
Даже после вычитания тестов `antt-elab` больше любого другого крейта.
`antt-tactics` имеет 3 324 метода из 3 793 функций (87,6 %) — это
поверхность trait-реализаций, а не набор свободных функций.

## Где сидят большие функции

| Строк | Функция | Файл:строка |
|---:|---|---|
| 2 131 | `word` | `antt-elab/src/matter/scope.rs:2819` |
| 1 323 | `tell_at_the_horizon` | `antt-elab/src/elab/shows/mod.rs:7003` |
| 1 276 | `normal_forms` | `antt-elab/src/session/words/shown.rs:697` |
| 1 266 | `render` | `antt-elab/src/elab/shows/mod.rs:10703` |
| 1 244 | `word` | `antt-elab/src/matter/type_mismatch.rs:802` |
| 1 144 | `lay_out_once` | `antt-text/src/show.rs:4130` |
| 987 | `go` | `antt-text/src/copy.rs:7904` |
| 933 | `analyze_in` | `antt-elab/src/ide.rs:927` |
| 814 | `derive_within` | `antt-terms/src/data.rs:581` |
| 784 | `command` | `antt-cli/src/lib.rs:5892` |
| 771 | `close` | `antt-elab/src/session/standing.rs:1288` |
| 759 | `say_what_the_sides_compute_to_unwatched` | `antt-elab/src/session/words/shown.rs:2369` |

`antt-elab/src/elab/shows/mod.rs` — крупнейший нететовый файл: 174 773
узла, 461 функция. Его docstring: «Что ядро нашло, показанное словами:
контексты с display-именами, цели, hover-ы, отказы». Следующие —
`antt-text/src/copy.rs` (121 555), `antt-elab/src/report.rs` (112 680),
`antt-elab/src/artifact.rs` (99 814), `session/entry.rs` (95 569). Это
слой представления/сериализации, а не kernel.
[source:antt/crates/antt-elab/src/elab/shows/mod.rs::What the core has found, shown in words]

## Трейты и владельцы методов

| Трейт реализован | Раз | Методов |
|---|---:|---:|
| `Drop` | 133 | `Plugin` — 397 |
| `Worded` | 115 | `Tactic` — 286 |
| `From` | 80 | `Sem` — 184 |
| `Tactic` | 57 | `Drop` — 141 |
| `Plugin` | 56 | `Worded` — 115 |
| `Default` | 48 | `Looks` — 84 |
| `Deref` | 38 | `Modules` — 74 |
| `Debug` | 37 | `NativeExtension` — 67 |

По числу методов типы-владельцы: `El` (1 664), `Machine` (1 604),
`Search` (1 076), `Scoper` (792), `Tr` (746), `Cx` (577), `Walk` (490),
`Reader` (485), `Elab` (446), `Call` (418), `Tc` (285), `Table` (271),
`Parser` (238), `Terms` (214), `Seen` (213). Это архитектура больших
методов-контекстов, а не поток свободных функций.

`Plugin`/`Tactic` — реальные surfaces расширения: 56 и 57 реализаций.
`Plugin` описывает host-расширение: модули из кода, синтаксис, `fill` и
`build`; `Tactic` — Rust-код за термином: `shapes`, `options`, `answer`
и отказ как данные. Терм, который они строят, всё равно проверяется
kernel. См. [source:antt/crates/antt-elab/src/plugin.rs::pub trait Plugin],
[source:antt/crates/antt-elab/src/tactic.rs::pub trait Tactic].

## `unsafe`, тесты и границы

- `unsafe_block`: 109 всего, 101 в production. `antt-elab`, `antt-tactics`,
  `antt-refiner` — по нулю; `kernel/judge` — 33, `kernel/proved` — 24,
  `antt-values` — 23, `antt-appendvec` — 13. AST показывает, что
  unsafe-острова сосредоточены в низкоуровневых/ускоряющих местах, а не в
  парсере-элабораторе.
- `antt-elab` в production — 3,70 млн узлов против 3,44 млн в тестах;
  `antt-matches` — 427 тыс. против 188 тыс.; `antt-text` — 462 тыс. против
  320 тыс. Нельзя называть «сложностью компилятора» весь AST без тестов.
- `call_expression` — 563 671, но это **не** граф вызовов: имена и
  перегрузки не разрешены, `field_expression` — 595 484. Для
  семантического графа нужен отдельный type-aware проход (rust-analyzer /
  LSP), которого в этом снимке ещё нет.

```mermaid
flowchart TB
  EL["antt-elab\n7,13M nodes · 20 160 fn"] --> EP["production\n3,70M nodes · 11 151 fn"]
  EL --> ET["tests\n3,44M nodes · 9 009 fn"]
  EL --> SHOW["shows / report / matter / print\nсамые большие функции"]
  TA["antt-tactics\n1,21M nodes · 3 793 fn"] --> SEAM["Plugin 56 impl · Tactic 57 impl"]
  KJ["kernel/judge\n0,33M nodes · 1 215 fn"] --> K["отдельное ядро\n1,063 production fn"]
```

> **Объяснение по Фейнману.**
> **Что происходит.** AST-вес Rust-хоста распределён неравномерно:
> `antt-elab` — центр, но почти половина его узлов тесты; длинные
> функции — `word`/render/print в `shows`, `matter` и `antt-text`.
> Большие типы `El`, `Machine`, `Search` держат сотни методов, а
> `Plugin`/`Tactic` реализуются десятками типов. `kernel/judge` при этом
> отдельный и маленький. **Почему так.** AnTT проектировался для
> агентского масштаба: основная цена — объяснить и проверить, а не только
> вынести вердикт. Plugin/Tactic позволяют наращивать возможности без
> расширения kernel; тесты занимают свою долю и не должны выдаваться за
> production-сложность. **Аналогия.** Это город с большим телецентром,
> где большая часть площади ушла под студии и архивы, но въезд по
> пропускам проверяет маленькая будка. **Привязка к коду.**
> [source:antt/crates/antt-elab/src/plugin.rs::pub trait Plugin];
> [source:antt/crates/antt-elab/src/tactic.rs::A tactic: Rust code that stands behind an item of a module];
> [source:antt/crates/antt-elab/src/matter.rs::pub trait Worded].
> Машинные числа — `ast-index.json` / `ast-deep.json`, проход —
> `.workflow/rattle-architecture/index_ast.py`.

## Связи

- [[Home]] · [[AST Index]] · [[AST Deep Index]]
- [[AnTT Architecture]] · [[AnTT Crate Map]] · [[AnTT Kernel and Elaboration]]
- [[Rattle Compiler AST Anatomy]] · [[AnTT Proof Corpus Anatomy]]
- [[AST Graph Index]] — call-name census и `impl`-топология; почему это не граф вызовов.
