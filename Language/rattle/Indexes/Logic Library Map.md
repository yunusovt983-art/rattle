---
title: "Logic Library Map"
aliases:
  - "Rattle logic library map"
tags:
  - rattle
  - index
  - logic
type: index
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "24 каталога rattle/logic: семантика MIR, ownership, triples, separation logic, typing, guarantees, floats, IO и расширения."
---

# Logic Library Map

`rattle/logic` — 24 каталога, 2 148 файлов, 389 244 текстовых строки,
387 293 code-строки. Это AnTT-библиотеки, а не Rust-код; каждая
библиотека имеет `src/Lib.antt` со списком модулей в порядке чтения. Числа —
из `module-index.json`.

| Каталог | Строк | Что определяет |
|---|---:|---|
| `semantics` | 17 761 | язык MIR, значения, layouts, trees, denotation, память, machine |
| `guarantees` | 5 799 | `IsVerified`, `Claim`, `IsCorrect`, `Typed` для программы |
| `assertions` | 248 | assertions и ghost state |
| `triples` | 2 042 | triple, состояние машины как assertion |
| `ownership` | 2 840 | lifetimes, borrows, владение, как clause читает значение |
| `specs` | 4 326 | `Spec`, вызовы, bounds, markers, termination |
| `descriptions` | 6 803 | смысл описаний функций/типов/крейтов, IO-сессии |
| `generated` | 9 647 | то, что генерирует компилятор: prelude, linking, terms |
| `glue` | 3 735 | что ещё цитируют термы; `pub from` и данные |
| `sep` | 47 332 | separation logic, adequacy, state, places |
| `types` | 10 376 | правила lifetime/borrow/ownership для типов |
| `contracts` | 118 759 | вызовы, witness-ы, linking, adequacy, hard-parts тесты |
| `statements` | 28 819 | цели, их доказательства и соединение |
| `typing` | 30 190 | правила доказательства безопасного кода |
| `checker` | 63 098 | проверка сгенерированной derivation вычислением |
| `coroutines` | 2 815 | тело, которое yield-ит как straight-line |
| `futures` | 1 148 | future и `async fn` |
| `reordering` | 3 417 | та же claim при другом порядке close |
| `floats` | 7 280 | вещественные значения, округление и ошибки |
| `assembly` | 6 138 | код `asm fn` и его доказательство |
| `routines` | 396 | программа с machine code внутри |
| `swapping` | 5 580 | вставка/замена routine и аккаунтов |
| `foreign` | 535 | программа с foreign code и его аксиомами |
| `linux` | 8 209 | системные вызовы Linux, host, таблицы |
| **всего** | **387 293** | 24 каталога |

## Читать по слоям

1. **Что исполняет программа:** `semantics` → `memory` → `machine` →
   `guarantees`.
2. **Что утверждает контракт:** `specs` → `triples` → `ownership` →
   `sep` → `contracts`.
3. **Как проверить безопасный код:** `types` → `typing` → `statements` →
   `checker` → `guarantees`.
4. **Расширения:** `coroutines`, `futures`, `floats`, `assembly`, `routines`,
   `swapping`, `foreign`, `linux`.

Полезные отношения:

- `generated` — не «сгенерированный мусор», а часть доверяемых определений
  для `IsVerified`; его упоминает [source:rattle/logic/guarantees/src/Verified.antt::IsVerified].
- `contracts` — крупнейшая библиотека логики; в ней сосредоточены правила
  вызовов и linking, а также десятки handwritten MIR-тестов.
- `specs` — то место, где `partial`, `total` и `total_if` получают форму
  одного предиката; см. [[Contract and Triple]].
- `checker` — «вычисляющий» checker derivations; он не заменяет kernel, но
  позволяет установить ownership-часть без поиска доказательства.
- `guarantees` — не библиотека текущих теорем, а определение смысла
  утверждения `IsVerified` для программы.

## Связи

- [[Home]] · [[Code Index]] · [[Subsystem Map]]
- [[MIR Semantics and Program Logic]] · [[Contracts and Proof Architecture]]
- [[AnTT Crate Map]] · [[Proof Generation and Checking]]
