---
title: "Rattle · AST Diagrams"
created: 2026-12-19
type: architecture
tags: [rattle, ast, architecture]
source: "/Volumes/Kingston/Wiki_Arch/reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
---

# Rattle · AST Diagrams

Пять диаграмм глубокого AST-прохода по Rattle и AnTT: какие файлы чем
разобраны, где лежит AST-масса, как она делится по фазам компилятора,
Rust-хосту и корпусу `.antt`. Числа статические; подробные цитаты и
Фейнман-объяснения — в заметках `Language/rattle/` по ссылкам под каждой
схемой.

**Статус.** Реализовано: `index_ast.py`, `ast-index.json`,
`ast-deep.json`, пять заметок `Language/rattle/`. Запланировано:
type-aware граф вызовов через rust-analyzer/LSP; исправление 51
`.antt`- и 4 `.rs`-ошибок tree-sitter не входило. Сборка и тесты
продуктов не запускались.

## 1. Схема проходов

```mermaid
flowchart LR
  SRC["source tree"] -->|".antt"| AT["tree-sitter-antt\n38 217 files"]
  SRC -->|".rs"| RS["tree-sitter-rust\n1 604 files"]
  SRC -->|".rt"| RT["token scanner\n7 643 files"]
  AT --> AN["112 538 519 nodes\n195 784 signature · 283 091 clause"]
  RS --> RUST["15 306 976 nodes\n44 620 functions · 24 586 methods"]
  RT --> RAT["9 863 087 tokens\n78 903 fn tokens"]
  AN --> IDX["ast-index.json\nast-deep.json"]
  RUST --> IDX
  RAT --> IDX
  IDX --> V["AST Deep Index\n+ три вертикальные заметки"]
```

> **Что это:** два настоящих tree-sitter-разбора (`.antt`, `.rs`) и
> комментарий-осознанный token-сканер (`.rt`). **Реализовано:** все три
> прохода и сводные JSON. **Запланировано:** type-aware семантика и
> call graph. Подробно — [AST Index](../../Language/rattle/Indexes/AST%20Index.md).

## 2. Где масса AST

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

> **Что это:** распределение AST-узлов по областям и крейтам; тесты и
> production разделены. **Реализовано:** замер по 1 604 `.rs` и 38 217
> `.antt`. **Запланировано:** семантический граф и профиль выполнения.
> Подробно — [AST Deep Index](../../Language/rattle/Indexes/AST%20Deep%20Index.md).

## 3. Компилятор: `.rt` и `.antt`

```mermaid
flowchart LR
  RT["compiler .rt\n4 751 files · 57 121 fn"] --> BE["backend\n23 875 fn · 41,8 %"]
  RT --> PROV["proving\n13 953 fn · 24,4 %"]
  RT --> REST["other compiler stages\n19 293 fn · 33,8 %"]
  AN["compiler .antt\n24,06M nodes · 95 075 signature"] --> AB["backend .antt\n21,10M nodes · 72 969 signature"]
  AN --> AR["other compiler .antt\n2,96M nodes"]
```

> **Что это:** Rattle-код и его доказательства по фазам компилятора.
> **Реализовано:** структурный `.rt`-скан и `.antt`-подсчёт. В `.rt`
> backend — 41,8 % функций, в `.antt` backend — 87,7 % узлов.
> **Запланировано:** проверяемый граф зависимостей фаз. Подробно —
> [Rattle Compiler AST Anatomy](../../Language/rattle/Deep%20Dives/Rattle%20Compiler%20AST%20Anatomy.md).

## 4. Rust-хост: `antt-elab` и тесты

```mermaid
flowchart TB
  EL["antt-elab\n7,13M nodes · 20 160 fn"] --> EP["production\n3,70M nodes · 11 151 fn"]
  EL --> ET["tests\n3,44M nodes · 9 009 fn"]
  EL --> SHOW["shows / report / matter / print\nсамые большие функции"]
  TA["antt-tactics\n1,21M nodes · 3 793 fn"] --> SEAM["Plugin 56 impl · Tactic 57 impl"]
  KJ["kernel/judge\n0,33M nodes · 1 215 fn"] --> K["отдельное ядро\n1,063 production fn"]
```

> **Что это:** центры Rust-хоста AnTT и его поверхности расширения.
> **Реализовано:** AST-подсчёт 44 620 функций, 24 586 методов, 109
> `unsafe_block`. **Запланировано:** rust-analyzer для разрешённых вызовов.
> Подробно — [AnTT Rust Host Hotspots](../../Language/rattle/Deep%20Dives/AnTT%20Rust%20Host%20Hotspots.md).

## 5. Корпус AnTT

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

> **Что это:** пять областей корпуса `.antt` и место backend внутри
> компилятора. **Реализовано:** 195 784 `signature`, 283 091 `clause`,
> 686 216 `use` учтены. **Запланировано:** граф импортов с разрежением
> namespace и сверка с LSP. Подробно —
> [AnTT Proof Corpus Anatomy](../../Language/rattle/Deep%20Dives/AnTT%20Proof%20Corpus%20Anatomy.md).

## Связи

- [Rattle Home](../../Language/rattle/Home.md)
- [AST Index](../../Language/rattle/Indexes/AST%20Index.md)
- [AST Deep Index](../../Language/rattle/Indexes/AST%20Deep%20Index.md)
