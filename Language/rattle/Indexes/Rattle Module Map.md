---
title: "Rattle Module Map"
aliases:
  - "Rattle compiler module map"
tags:
  - rattle
  - index
type: index
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "25 верхнеуровневых модулей компилятора Rattle: роль, размер и связи с pipeline, доказательствами и backend."
---

# Rattle Module Map

Таблица — верхний уровень `rattle/compiler/`, всего 25 каталогов с
`BUILD.bazel`. Строки — `code_lines` из `module-index.json` (включают
исходники, спецификации `.antt`, доказательства и тесты). Это карта
ответственности, а не `import`-граф.

| Модуль | Строк | Роль |
|---|---:|---|
| `syntax` | 50 228 | парсинг `.rt`, грамматика, AST/views, AnTT-текст и токены |
| `resolve` | 81 140 | модули, заголовки, интерфейсы, имена в телах |
| `types` | 64 793 | представление типов, unification, trait solver, witnesses |
| `typeck` | 36 218 | проверка типов, coercions, goals, раскрытие методов |
| `elaborate` | 59 096 | явные временные, drops, closures, captures, typed body |
| `borrowck` | 51 239 | moves, mutability, loans, lifetimes; ничего не меняет |
| `lower` | 81 866 | typed body и элементы → MIR |
| `body` | 33 101 | типизированное тело до borrowck/lowering |
| `mir` | 14 895 | MIR как хранилище: байтовые items и enum-представления |
| `driver` | 30 988 | `Session`, квери-граф `Key`, orchestration |
| `engine` | 7 143 | инкрементальный движок запросов |
| `pool` | 4 136 | пул потоков для параллельных проходов |
| `known` | 7 571 | заранее проверенные сущности, к которым можно обращаться без отказа |
| `traits` | 29 555 | witness-ы, associated types, проверка impl |
| `encoding` | 9 391 | кодирование того, что компилятор пишет на диск |
| `lemmas` | 6 608 | общие леммы для доказательств |
| `limits` | 1 414 | единая конфигурация лимитов |
| `interpreter` | 17 574 | интерпретатор MIR для чтения рядом с семантикой |
| `proving` | 261 282 | derivation, goals, proof-terms, prover, validation, quote |
| `antt` | 5 247 | Rattle-обёртка proof checker; `Project::check` |
| `antt-facade` | 13 855 | граница Rattle ↔ Rust-AnTT: opaque-типы и plain-функции |
| `cli` | 13 728 | CLI-аргументы и шаги компилятора |
| `test-harness` | 153 | поддержка тестовых сценариев |
| `backend` | 2 335 170 | passes, codegen, refinement, ABI, x86, link, runtime |
| **всего** | **3 227 514** | 25 модулей; включает 2,3 млн строк backend |

## Карта чтения

- **Начать с потока** — [[Compilation Pipeline]].
- **Frontend вглубь** — [[From Source to MIR]].
- **Borrow/move/lifetime** — `borrowck` и его `specs/`:
  `specs/` описывает правила, но код не доказан; AnTT проверяет его
  последствия через `proving`/`logic`.
- **Доказательства** — `proving` ([[Proof Generation and Checking]]) и
  `logic` ([[Logic Library Map]]).
- **Кодогенерация** — `backend` ([[Backend Presets and Code Generation]];
  [[Verified Backend and Refinement]]).
- **Границы доверия** — `antt`, `antt-facade`, `known`, `limits`;
  см. [[Trusted Base and Threat Model]].

## Что неочевидно

- `backend` — не только кодогенератор: 649 файлов и 149 408 строк в
  `backend/refinement` — это доказательство соответствия машине. Вся
  программа бэкенда держится на общей теореме, а не на доверии к
  проходам-оптимизаторам.
- `proving` — не «решатель всех теорем». Он выбирает derivation и строит
  цели; собственно доказательства пишутся в `proofs/` и проверяются AnTT.
- `elaborate` и `typeck` разделены: type checking определяет, какие
  семейства допустимы; elaboration материализует всё, что раньше было
  неявным, в типизированное тело.
- `driver` и `engine` — не рантайм программ, а инкрементальная компиляция
  крейта.

## Связи

- [[Home]] · [[Code Index]] · [[Subsystem Map]]
- [[Compilation Pipeline]] · [[Proof Generation and Checking]]
