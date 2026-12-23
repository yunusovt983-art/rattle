---
title: "AST Deep Index"
aliases:
  - "Rattle AST deep index"
  - "Глубокий AST Rattle"
tags:
  - rattle
  - index
  - ast
type: index
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "Где на самом деле масса AST: Mathlib 63,4 % .antt, backend 87,7 % компилятора, antt-elab 46,6 % Rust-хоста; тесты 34,3 % Rust-узлов, топ-функции — рендер сообщений."
---

# AST Deep Index

> **TL;DR.** Распределение AST меняет интуицию об архитектуре. В `.antt`
> 63,4 % узлов — перевод Mathlib, но среди **Rattle-компилятора** 87,7 %
> узлов сидит в `compiler/backend`; в Rust-хосте 46,6 % всех узлов у
> `antt-elab`, а 34,3 % — тесты. Самые длинные production-функции — не
> kernel, а словари сообщений, `shows` и печать (`word`, `render`,
> `lay_out_once`). Это карта того, где проект платит за объяснимость,
> доказательства и тесты.

## Где масса `.antt`

| Область | Файлов | Узлов | Доля всех `.antt` |
|---|---:|---:|---:|
| `antt/mathlib` | 11 230 | 71 376 170 | 63,4 % |
| `rattle/compiler` | 14 778 | 24 055 317 | 21,4 % |
| `rattle/library` | 2 122 | 5 156 449 | 4,6 % |
| `rattle/logic` | 1 984 | 4 348 281 | 3,9 % |
| `antt/third_party` | 579 | 1 451 274 | 1,3 % |
| `antt/fixtures` | 4 407 | 1 387 442 | 1,2 % |
| `x86-model/x86` | 408 | 1 141 462 | 1,0 % |
| `rattle/examples` | 543 | 726 454 | 0,6 % |
| `rattle/bootstrap` | 211 | 526 157 | 0,5 % |
| `antt/lib` | 222 | 486 855 | 0,4 % |
| `antt/port` | 143 | 360 800 | 0,3 % |
| `x86-model/x86-user` | 117 | 304 852 | 0,3 % |
| остальные | — | — | < 2 % |

Внутри компилятора снова выделяется backend:

| Группа `.antt` | Файлов | Узлов | `signature` | `clause` |
|---|---:|---:|---:|---:|
| `rattle/compiler/backend` | 10 415 | 21 096 372 | 72 969 | 119 637 |
| `rattle/compiler/lower` | 369 | 705 336 | 2 554 | 3 539 |
| `rattle/compiler/types` | 404 | 300 346 | 2 284 | 2 996 |
| `rattle/compiler/syntax` | 240 | 245 015 | 2 901 | 4 255 |
| `rattle/compiler/resolve` | 304 | 189 204 | 1 632 | 1 687 |
| `rattle/compiler/borrowck` | 221 | 188 480 | 1 346 | 1 458 |
| `rattle/compiler/elaborate` | 300 | 171 715 | 1 867 | 2 517 |
| `rattle/compiler/proving` | 1 126 | 278 273 | 2 810 | 3 112 |
| `rattle/compiler/typeck` | 160 | 69 219 | 774 | 807 |

В 14 778 `.antt`-файлах компилятора — 95 075 `signature` и 147 319
`clause`; backend даёт 76,8 % от этих `signature`. Отдельно заметен один
файл: `rattle/library/std/proofs/System/Linux/Wrappers.antt` — **662 049
узлов** (40 546 строк), больше следующего файла в 6,3 раза.

## Где масса Rust-хоста

| Крейт/группа | Файлов | Узлов | Функций | Методов | `unsafe_block` |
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

`antt-elab` — 46,6 % всех 15,3 млн Rust-узлов и 45,2 % всех 44 620
функций. Но у него огромная тестовая часть: 3 696 454 узла/11 151
функция production против 3 438 109 узлов/9 009 функций в tests. По всему
`antt` production — 10 060 614 узлов (65,7 %), tests/benches — 5 246 362
(34,3 %). Поэтому рейтинги без разделения по тестам вводят в заблуждение.

## Гигантские функции: не там, где ядро

Топ production-функций по AST-span (строки включают тело):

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

Почти все верхние узлы — **диагностика/представление**: `word` в
`matter` формулирует findings, `shows` показывает контексты, цели и
hover-ы, `antt-text` печатает/копирует термы. Самые большие узлы — не
`antt-judge` и не `antt-elab`-type checker. Но длина функции — грубый
proxy: длинная `word` может быть таблицей ветвей сообщений.

## Черты и контексты

| Трейт реализован | Раз | Методов в impl-ах | Тип-владелец | Методов |
|---|---:|---|---:|---:|
| `Drop` | 133 | `Plugin` 397 | `El` | 1 664 |
| `Worded` | 115 | `Tactic` 286 | `Machine` | 1 604 |
| `From` | 80 | `Sem` 184 | `Search` | 1 076 |
| `Tactic` | 57 | `Drop` 141 | `Scoper` | 792 |
| `Plugin` | 56 | `Worded` 115 | `Tr` | 746 |
| `Default` | 48 | `Looks` 84 | `Cx` | 577 |
| `Deref` | 38 | `Modules` 74 | `Walk` | 490 |
| `Debug` | 37 | `NativeExtension` 67 | `Reader` | 485 |

`Plugin` и `Tactic` — не просто «ещё интерфейсы»: 56 impl-ов `Plugin` дают
397 методов, 57 `Tactic` — 286. Это главные **точки расширения** AnTT:
хост может добавить модуль, синтаксис, тактику, не меняя kernel; готовый
терм всё равно проходит kernel. Типы `El`, `Machine`, `Search`, `Scoper`,
`Tr`, `Cx` — большие контексты-владельцы, вокруг которых крутится
большинство методов. Ссылки:
[source:antt/crates/antt-elab/src/plugin.rs::pub trait Plugin],
[source:antt/crates/antt-elab/src/tactic.rs::pub trait Tactic],
[source:antt/crates/antt-tree/src/looks.rs::pub trait Looks],
[source:antt/crates/antt-matches/src/sem.rs::pub trait Sem].

## Импортные оси и большие файлы `.antt`

Самые частые импорты — фундамент, а не прикладные модули:
`Prim.Native.Nat` (16 024), `std.Path` (14 174), `std.List` (11 835),
`std.Bool` (8 820), `std.Logic` (8 785), `mathlib.Prelude.Base` (8 551),
`std.Option` (7 607), `RattleGenerated.Prelude` (7 257). Это 686 216
`use_declaration`; в среднем 18 на файл. По узлам первые файлы — тот же
`Wrappers.antt` (662 049), затем `mathlib`-файлы (`StructureSheaf.antt`
105 599, `CategoryTheory/Limits/Cones.antt` 104 805) и
`Core/Data/List/Lemmas.antt` 97 962.

## Что из этого следует

1. **Размер ≠ граница доверия.** Фронтенд компактнее backend, но именно он
   доверен до MIR; в нём меньше кода, а не меньше риска.
2. **Backend — основная инженерная масса Rattle.** Это не только 2,3 млн
   строк, но и 21,1 млн `.antt`-узлов и 72 969 `signature`; на него же
   приходятся самые большие доказательные модули.
3. **`antt-elab` — центр Rust-хоста, но его тесты — почти половина его
   AST.** Для содержательных выводов нужно отделять 259 тестовых файлов
   (3,44 млн узлов) от 313 production-файлов (3,70 млн).
4. **Точки расширения видны в типах.** `Plugin`, `Tactic`, `Sem`, `Looks`,
   `Worded` — не случайные трейты; у них десятки реализаций. Kernel при
   этом остаётся маленьким отдельным звеном.
5. **Главные «горячие» функции — сообщения.** Длинные `word`/`shows`
   говорят о стоимости качественной диагностики и о том, что
   «elaborator» — это не один алгоритм, а большое пространство контекстов.

Этот индекс — обзор; вертикали — [[Rattle Compiler AST Anatomy]],
[[AnTT Rust Host Hotspots]], [[AnTT Proof Corpus Anatomy]].
Метод и ограничения — [[AST Index]].
Графовый слой (call-name census и `impl`-топология) — [[AST Graph Index]].

```mermaid
flowchart TB
  AN["112,5 млн .antt-узлов"] --> MATH["mathlib 63,4 %"]
  AN --> RC["rattle/compiler 21,4 %"]
  RC --> BE["backend 87,7 % узлов компилятора"]
  RU["15,3 млн .rs-узлов"] --> EL["antt-elab 46,6 %"]
  EL --> ES["prod 3,70 млн\n tests 3,44 млн"]
  RU --> TEST["все tests/benches 34,3 %"]
  EL --> MSG["топ-функции: word, shows, render, print"]
  RU --> TR["трейты: Plugin 56 impl / Tactic 57 impl"]
```

> **Объяснение по Фейнману.**
> **Что происходит.** По `.antt` доминируют Mathlib и backend; по `.rs` —
> `antt-elab`, причём почти половина его узлов в тестах. Самые длинные
> методы — не в kernel, а в `shows`/`matter`/`antt-text`. Большие типы
> `El`, `Machine`, `Search` владеют сотнями и тысячами методов, а трейты
> `Plugin`/`Tactic` образуют поверхности расширения. **Почему так.**
> Масса кода растёт там, где дороже объяснить отказ и проверить
> оптимизацию, а не только принять решение kernel. Тесты — это отдельный
> крупный слой свидетельства; считать их production-сложностью нельзя.
> **Аналогия.** В больнице самый большой штат — не хирурги, а диагностика,
> документооборот и обучение; но доверие всё равно опирается на небольшую
> операционную, где проверяют каждое действие. **Привязка к коду.**
> [source:antt/crates/antt-elab/src/elab/shows/mod.rs::What the core has found, shown in words];
> [source:antt/crates/antt-elab/src/tactic.rs::A tactic: Rust code that stands behind an item of a module];
> [source:antt/crates/antt-elab/src/plugin.rs::pub trait Plugin].
> Машинные числа — `ast-index.json`, `ast-deep.json`; проход —
> `.workflow/rattle-architecture/index_ast.py`.

## Связи

- [[Home]] · [[AST Index]] · [[Code Index]]
- [[Rattle Compiler AST Anatomy]] · [[AnTT Rust Host Hotspots]]
- [[AnTT Proof Corpus Anatomy]] · [[Method and Evidence]]
