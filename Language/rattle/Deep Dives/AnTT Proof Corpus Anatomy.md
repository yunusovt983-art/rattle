---
title: "AnTT Proof Corpus Anatomy"
aliases:
  - "AnTT proof corpus"
  - "Корпус AnTT по AST"
tags:
  - rattle
  - deepdive
  - antt
  - ast
type: deepdive
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "38 217 non-core .antt, 112,5 млн AST-узлов: Mathlib 63,4 %, backend 87,7 % компилятора, 195 784 signature и 283 091 clause; импортные оси и крупнейшие файлы."
---

# AnTT Proof Corpus Anatomy

> **TL;DR.** В 38 217 non-core `.antt` — 112,5 млн AST-узлов, 195 784
> top-level `signature` и 283 091 `clause`. 63,4 % узлов — перевод Mathlib;
> но он даёт лишь 9,7 % `signature`. Среди Rattle-компилятора 87,7 %
> узлов — `compiler/backend`. Корпус — не один монолит: Mathlib — стресс-тест
> масштаба, backend — инженерная proof-масса Rattle, logic/library —
> семантическая основа.

## Доли по областям

| Область | Файлов | Узлов | Доля | `signature` | `clause` |
|---|---:|---:|---:|---:|---:|
| `antt/mathlib` | 11 230 | 71 376 170 | 63,4 % | 19 056 | 20 807 |
| `rattle/compiler` | 14 778 | 24 055 317 | 21,4 % | 95 075 | 147 319 |
| `rattle/library` | 2 122 | 5 156 449 | 4,6 % | 16 278 | 20 816 |
| `rattle/logic` | 1 984 | 4 348 281 | 3,9 % | 16 676 | 24 590 |
| `antt/third_party` | 579 | 1 451 274 | 1,3 % | 4 568 | 6 581 |
| `antt/fixtures` | 4 407 | 1 387 442 | 1,2 % | 15 670 | 21 131 |
| `x86-model/x86` | 408 | 1 141 462 | 1,0 % | 8 225 | 13 857 |
| `rattle/examples` | 543 | 726 454 | 0,6 % | 3 504 | 4 373 |
| `rattle/bootstrap` | 211 | 526 157 | 0,5 % | 1 216 | 2 594 |
| `antt/lib` | 222 | 486 855 | 0,4 % | 2 344 | 3 046 |
| `antt/port` | 143 | 360 800 | 0,3 % | 788 | 886 |
| `x86-model/x86-user` | 117 | 304 852 | 0,3 % | 2 640 | 3 317 |

`rattle/compiler` — 58,4 % всех non-Mathlib узлов и 48,6 % всех
`signature`. Mathlib — 63,4 % узлов, но 9,7 % `signature`: у его
определений в среднем гораздо больше AST-материала на объявление. Это
делает Mathlib масштабным стресс-тестом, но не «архитектурой Rattle».

## Top-level форма корпуса

Верхние типы узлов (только непосредственные дети `source_file`):

| Тип | Число | Что значит |
|---|---:|---|
| `use_declaration` | 686 216 | импорт (в среднем 18,0 на файл) |
| `comment` | 298 206 | комментарий как узел дерева |
| `clause` | 283 091 | уравнение/ветка объявления |
| `mod_declaration` | 196 332 | модуль внутри файла |
| `signature` | 195 784 | имя + тип определения |
| `unfolding_declaration` | 18 344 | пометка раскрытия |
| `ruleset_declaration` | 9 431 | именованный набор правил simp |
| `record_declaration` | 9 250 | запись |
| `data_declaration` | 8 510 | (индуктивный) тип данных |
| `fixity_declaration` | 1 525 | mixfix-объявление |
| `mutual_declaration` | 532 | взаимно рекурсивный блок |

`signature` — не «число теорем»: в AnTT нет отдельного синтаксиса
«theorem»; уравнение доказывает или определяет утверждение. 51 файл
(0,13 %) дал parse error: 50 в `antt/mathlib`, 1 в `antt/tools`; это
предел грамматики, не автоматический дефект файла. 2 316 `.core.antt`
исключены: грамматика их не читает.

## Импортные оси

686 216 `use_declaration` показывают, на чём стоит корпус:

| Импортируемое пространство | Раз |
|---|---:|
| `Prim.Native.Nat` | 16 024 |
| `std.Path` | 14 174 |
| `std.List` | 11 835 |
| `std.Bool` | 8 820 |
| `std.Logic` | 8 785 |
| `mathlib.Prelude.Base` | 8 551 |
| `std.Option` | 7 607 |
| `RattleGenerated.Prelude` | 7 257 |
| `native.List` | 6 534 |
| `mathlib.Prelude.Basic` | 5 835 |

Это не граф зависимостей файлов: каждый `use` — лишь текстовый импорт
namespace; но частоты показывают ядро: Nat/Path/List/Bool/Logic и
`RattleGenerated.Prelude`. Rattle-специфичные имена начинаются лишь ниже
— `RattleLanguage.Syntax` (4 096), `RattleLanguage.Value` (3 278) и др.

## Крупнейшие файлы и концентрация

| Узлов | Файл |
|---:|---|
| 662 049 | `rattle/library/std/proofs/System/Linux/Wrappers.antt` |
| 105 599 | `antt/mathlib/.../AlgebraicGeometry/StructureSheaf.antt` |
| 104 805 | `antt/mathlib/.../CategoryTheory/Limits/Cones.antt` |
| 97 962 | `antt/mathlib/.../Core/Data/List/Lemmas.antt` |
| 95 653 | `antt/mathlib/.../Names.antt` |
| 91 685 | `antt/mathlib/.../CategoryTheory/Bicategory/Product.antt` |

`Wrappers.antt` — 40 546 строк и **662 049 узлов**: один файл больше
следующего в 6,3 раза. Он доказывает `os/linux.rt`; это не общий
рефакторинг, а концентрация доказательной работы вокруг системных
обёрток. По числу `signature` впереди уже mathlib-файлы
(`IntDivModLemmas.antt`, 564) и тестовые `Stated.antt` (510).

## Схема

```mermaid
flowchart TB
  ALL["112,5 млн .antt-узлов\n38 217 файлов"] --> MATH["mathlib\n71,38 млн · 63,4 %"]
  ALL --> COMP["rattle/compiler\n24,06 млн · 21,4 %"]
  ALL --> LIB["rattle/library\n5,16 млн · 4,6 %"]
  ALL --> LOG["rattle/logic\n4,35 млн · 3,9 %"]
  ALL --> OTHER["остальное\n7,60 млн · 6,7 %"]
  COMP --> BE["backend\n21,10 млн · 87,7 % компилятора"]
  COMP --> FRONT["прочие фазы\n2,96 млн"]
```

> **Объяснение по Фейнману.**
> **Что происходит.** Больше всего AST-узлов в переводе Mathlib, но
> внутри Rattle главная масса — backend. У Mathlib много материала на
> объявление, но лишь 9,7 % всех `signature`; у компилятора 48,6 %
> `signature`. Импортные оси — Nat, Path, List, Bool, Logic. Один
> `Wrappers.antt` содержит 662 049 узлов. **Почему так.** Mathlib — это
> внешний стресс-тест выразительности, а не кодовый центр Rattle; его
> огромные термы увеличивают AST-массу. Backend же несёт доказательства
> оптимизаций и codegen, поэтому у него так много `.antt` и `signature`.
> **Аналогия.** Это библиотека: в ней может быть в десять раз больше
> страниц, чем в инженерном бюро, которое её использует; но именно бюро
> проектирует мост. **Привязка к коду.**
> [source:antt/README.md::a translation of nearly all of Mathlib];
> [source:rattle/compiler/backend/README.md::The backend takes MIR to an executable];
> [source:rattle/logic/guarantees/src/Verified.antt::IsVerified].
> Проход и JSON — `.workflow/rattle-architecture/index_ast.py`,
> `ast-index.json`, `ast-deep.json`; метод — [[AST Index]].

## Связи

- [[Home]] · [[AST Index]] · [[AST Deep Index]]
- [[Rattle Compiler AST Anatomy]] · [[AnTT Rust Host Hotspots]]
- [[Logic Library Map]] · [[AnTT Architecture]] · [[Method and Evidence]]
