---
title: "AnTT Crate Map"
aliases:
  - "AnTT crate map"
tags:
  - rattle
  - index
  - antt
type: index
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "26 Cargo-пакетов AnTT, 52 внутренних ребра и граница между elaborator, общими термами, основным и доказанным ядрами."
---

# AnTT Crate Map

По `antt/Cargo.toml` и всем вложенным `Cargo.toml` (без
`mathlib/tools`): **26 пакетов**, **52 внутренних ребра**, **1 593 `.rs`-файла**
и **1 203 957 физических строк Rust** в каталогах пакетов. В эти строки
входят тесты и комментарии; это не «LOC ядра».

## Слои и пакеты

| Пакет | Rust-строк | Роль |
|---|---:|---|
| `antt` | 102 174 | бинарник CLI, сборка kernel registry и fixture gates |
| `antt-cli` | 7 486 | `antt check`, `report`, `print`, `fmt`, `lsp` |
| `antt-core` | 4 143 | отдельный checker без elaborator; `antt-core --show` |
| `antt-elab` | 649 872 | surface: lexer, scope, elaboration, session, кеш, fixity |
| `antt-refiner` | 60 068 | ядро elaborator: blank-и, conversion, решения правил |
| `antt-tactics` | 83 340 | `rw`, `simp`, `omega`, `cc`, `grind`, `search` и др. |
| `antt-values` | 33 402 | evaluator/conversion/typing с метапеременными |
| `antt-matches` | 51 939 | dependent pattern matching → eliminators, generic по семантике |
| `antt-tree` | 6 214 | данные, которыми обмениваются части elaborator |
| `antt-terms` | 20 834 | уровни, термы, таблицы сессии, интерфейс ядра |
| `antt-judge` | 23 174 | **основной kernel** для завершённых термов |
| `antt-proved` | 20 751 | драйвер доказанного kernel'а |
| `antt-proved-kernel` | 15 781 | правила proved kernel'а, переведённые в Lean/Aeneas |
| `antt-proved-store` | 2 125 | хранилище этого kernel'а |
| `antt-proved-wide` | 57 | wide-числа для proved-ядра |
| `antt-appendvec` | 1 674 | append-only arena, единственный `unsafe`-слой под terms |
| `antt-bytes` | 3 026 | байты сообщений/файлов, имена, хеши |
| `antt-text` | 63 914 | текстовый core-формат, printer и reader |
| `antt-formats` | 3 759 | форматы checked-файлов и модульных интерфейсов |
| `antt-lsp` | 3 637 | LSP поверх `antt-ide` |
| `antt-ide` | 432 | seam между frontend'ом и server'ом |
| `antt-export` | 4 161 | экспорт термов внешним checker'ам |
| `antt-native` | 2 767 | расширения `nat`, `char`, `string` |
| `antt-meter` | 509 | лимит на память процесса |
| `antt-process-sys` | 104 | `_exit`, `getrlimit`, huge pages |
| `agda2antt` | 38 614 | транслятор Agda cubical библиотеки |

## Граница ядра

```mermaid
flowchart TB
  CLI["antt / antt-cli"] --> ELAB["antt-elab"]
  ELAB --> REF["antt-refiner"]
  ELAB --> TAC["antt-tactics"]
  ELAB --> VAL["antt-values"]
  ELAB --> TERMS["antt-terms"]
  ELAB --> JUDGE["antt-judge"]
  REF --> VAL
  TAC --> VAL
  TERMS --> ARENA["antt-appendvec"]
  CORE["antt-core"] --> JUDGE
  CORE --> PROVED["antt-proved"]
  PROVED --> PK["antt-proved-kernel"]
  PK --> PS["antt-proved-store"]
  PK --> PW["antt-proved-wide"]
  JUDGE -. "без внутренних зависимостей" .-> EXT["std + num-bigint"]
```

> **Объяснение по Фейнману.**
> **Что происходит.** `antt-elab` — самая толстая часть: она превращает
> surface-текст в термы и пользуется `antt-refiner`, тактиками и values.
> Термы уходят в `antt-terms`, а затем в основной kernel `antt-judge`.
> `antt-core` может вместо основного kernel'а поднять `antt-proved` —
> отдельное доказанное ядро. **Почему так.** Если бы elaborator и kernel
> были одним пакетом, ошибка эвристики была бы неотличима от ошибки
> ядра, и независимая перепроверка потеряла бы смысл. Поэтому у
> `antt-judge` нет внутренних зависимостей: он не подключает даже
> elaborator/values, хотя повторяет часть их вычислений на своей стороне.
> **Аналогия.** Это как отдельный кассовый аппарат: продавец может
> ошибиться в чеке, но итоговую сумму считает аппарат, которому не нужен
> интерфейс продавца. **Привязка к коду.** `antt-judge` —
> [source:antt/kernels/judge/src/lib.rs::A kernel for finished terms];
> `antt-core` — [source:antt/crates/antt-core/src/lib.rs::A checker with no elaborator];
> поток пакетов — [source:antt/crates/antt-elab/src/lib.rs::antt's surface language].

## Зависимости, которые стоит знать

- У `antt-elab` 11 внутренних зависимостей — это максимум; он связывает
  presentation, tactics и kernel. У `antt-cli` — 8.
- Самый высокий fan-in — у `antt-terms` (6): через него идут kernel,
  elaborator, text, export и native.
- `antt-judge` — лист по внутренним зависимостям; это архитектурное
  свойство, а не случайность.
- `antt-appendvec` — единственный пакет с `unsafe`-кодом, через который
  `antt-terms` получает arena. `antt-process-sys` и `antt-values` тоже
  имеют `unsafe`-острова, но не входят в путь main kernel'а.
- `antt-proved` — не альтернатива kernel'у для обычного `antt check`:
  основной путь проверки — `antt-judge`; proved kernel запускается через
  `antt-core`/отдельную перепроверку.

## Оговорки о числах

`rust_lines` — физические строки `.rs` в каталоге пакета, включая тесты.
Это не совпадает со счётом `code-index` по верхнему `antt/crates` из-за
разных границ (пакеты `kernels/*` и `tools/agda2antt`); сравнивать нужно
одноимённые метрики. Источник — `crate-index.json`.

## Связи

- [[Home]] · [[Code Index]] · [[Subsystem Map]]
- [[AnTT Architecture]] · [[AnTT Kernel and Elaboration]]
