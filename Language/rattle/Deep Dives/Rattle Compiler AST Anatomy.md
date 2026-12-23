---
title: "Rattle Compiler AST Anatomy"
aliases:
  - "Rattle compiler AST"
  - "Анатомия компилятора Rattle по AST"
tags:
  - rattle
  - deepdive
  - ast
type: deepdive
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "AST-анатомия компилятора: .rt-функции, requires/ensures/ghost, unsafe по фазам и 24 млн .antt-узлов доказательств; backend — 87,7 % proof-массы."
---

# Rattle Compiler AST Anatomy

> **TL;DR.** В компиляторе Rattle 4 751 `.rt`-файл и 57 121 `fn`-токен;
> 41,8 % функций — в `backend`, 24,4 % — в `proving`. В `.antt` контрасте
> ещё резче: из 24,06 млн узлов компилятора 21,10 млн (87,7 %) лежит в
> `compiler/backend`. Верифицированный backend — не приложение к
> компилятору, а основная инженерная масса. При этом AST показывает, что
> доверие не пропорционально размеру: маленький фронтенд доверен, а большой
> backend — доказан.

## `.rt`: функции и контрактные слова по фазам

Это **структурный скан** токенов, а не парсер компилятора: счётчики
`fn`/`requires`/`ensures` — частоты после удаления комментариев и строк,
включая tests. `fn` = слово `fn` с последующим идентификатором; `pub` —
если он встречается в пяти предыдущих токенах.

| Группа | Файлов | `fn` | `pub` | `requires` | `ensures` | `ghost` | `unsafe` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `compiler/backend` | 2 284 | 23 875 | 8 163 | 11 600 | 19 738 | 10 169 | 60 |
| `compiler/proving` | 1 126 | 13 953 | 7 140 | 1 052 | 1 280 | 1 068 | 96 |
| `compiler/resolve` | 190 | 3 167 | 1 402 | 2 037 | 1 900 | 705 | 0 |
| `compiler/types` | 136 | 2 142 | 1 154 | 470 | 1 546 | 790 | 0 |
| `compiler/elaborate` | 136 | 2 097 | 963 | 1 889 | 1 771 | 462 | 9 |
| `compiler/borrowck` | 121 | 2 083 | 741 | 1 853 | 1 601 | 555 | 5 |
| `compiler/typeck` | 95 | 1 646 | 800 | 1 006 | 1 024 | 261 | 2 |
| `compiler/syntax` | 100 | 1 496 | 640 | 195 | 789 | 474 | 0 |
| `compiler/lower` | 57 | 661 | 269 | 408 | 755 | 589 | 2 |
| `compiler/driver` | 130 | 1 592 | 648 | 73 | 206 | 142 | 52 |
| `compiler/interpreter` | 53 | 845 | 330 | 174 | 305 | 103 | 0 |

Всего по `rattle/` — 7 643 `.rt`, 78 915 `fn`, 26 758 `requires`, 44 297
`ensures`, 22 124 `ghost`, 3 453 `unsafe`. В тестовых путях (`/tests/` или
`rattle/tests/`) — 20 586 `fn`; ещё 620 — в `examples`. Атрибуты-токены:
1 379 `total`, 3 693 `never_panics`, 1 445 `unconfined`, 2 143 `partial`.

Где `unsafe`: в `syntax`, `types` и resolve — ноль, в backend — 60, в
proving — 96; основная масса — в `library/std` (1 176) и `library/core`
(577). Это согласуется с тем, что стандартная библиотека и спецификация
системных вызовов, а не парсер, — место для небезопасных операций.

## `.antt`: где живёт доказательная масса

| Группа `.antt` | Файлов | Узлов | `signature` | `clause` |
|---|---:|---:|---:|---:|
| `compiler/backend` | 10 415 | 21 096 372 | 72 969 | 119 637 |
| `compiler/lower` | 369 | 705 336 | 2 554 | 3 539 |
| `compiler/types` | 404 | 300 346 | 2 284 | 2 996 |
| `compiler/proving` | 1 126 | 278 273 | 2 810 | 3 112 |
| `compiler/syntax` | 240 | 245 015 | 2 901 | 4 255 |
| `compiler/resolve` | 304 | 189 204 | 1 632 | 1 687 |
| `compiler/borrowck` | 221 | 188 480 | 1 346 | 1 458 |
| `compiler/elaborate` | 300 | 171 715 | 1 867 | 2 517 |
| `compiler/typeck` | 160 | 69 219 | 774 | 807 |

Весь каталог `rattle/compiler` — 14 778 `.antt`, 24 055 317 узлов и
95 075 `signature`; backend — 87,7 % узлов и 76,8 % `signature`. Чтобы
почувствовать масштаб: backend-доказательства — 21,1 млн AST-узлов, в
7,1 раза больше всех вместе взятых `compiler/lower`, `types`, `syntax`,
`resolve`, `borrowck`, `elaborate`, `typeck` и `proving`.

## Почему это важно

1. **Доказательство — не отдельная папка, а форма backend'а.** 10 415
   `.antt`-файлов только в `backend` несут 72 969 объявлений. Это цена
   трёх кодогенераторов и общего refinement-контракта.
2. **Размер не равен доверию.** `.rt`-фронтенд существенно меньше backend,
   но именно он доверен до MIR; в свою очередь backend доказан, хотя
   занимает несопоставимо большую долю. Архитектура измеряется не LOC, а
   тем, что именно проверено и где находится граница.
3. **`proving` не равен `backend`.** В `.rt` proving — 13 953 функции и
   1 126 файлов; его `.antt` — только 278 273 узла. Основная proof-масса
   находится рядом с кодогенерацией, а не в генераторе целей.
4. **`unsafe` сосредоточен в библиотеках** (std/core), не в фазах
   компилятора; это ещё один аргумент, что «небезопасный» не означает
   «непроверенный»: std-контракты проверяются той же логикой.
5. **Гиганты — не всегда ядро.** Верхние `.rt`-файлы по числу функций —
   `library/std/src/os/linux.rt` (586), `compiler/antt/src/facade.rt` (141)
   и `compiler/types/src/definition.rt` (90); в Rust-хосте топ-функции —
   рендер сообщений (см. [[AST Deep Index]]). Важно отличать
   функциональную сложность от поверхности объяснения отказов.

## Схема

```mermaid
flowchart LR
  RT["compiler .rt\n4 751 files · 57 121 fn"] --> BE["backend\n23 875 fn · 41,8 %"]
  RT --> PROV["proving\n13 953 fn · 24,4 %"]
  RT --> REST["other compiler stages\n19 293 fn · 33,8 %"]
  AN["compiler .antt\n24,06M nodes · 95 075 signature"] --> AB["backend .antt\n21,10M nodes · 72 969 signature"]
  AN --> AR["other compiler .antt\n2,96M nodes"]
```

> **Объяснение по Фейнману.**
> **Что происходит.** `.rt`-функции распределены между фазами, но
> backend и proving вместе дают около двух третей. В `.antt` backend
> занимает 87,7 % узлов компилятора. Самые заметные точки `unsafe` — std и
> core, а не парсер и не type checker; contract-слова `requires/ensures`
> гуще всего в backend, proving и resolve. **Почему так.** Backend содержит
> три кодогенератора, три пресета, общий refinement-контракт и
> оптимайзеры; каждый шаг должен быть доказан относительно одной семантики
> MIR, поэтому доказательная масса растёт быстрее, чем текст алгоритма.
> **Аналогия.** Это суд присяжных: адвокат (frontend) может говорить
> коротко, но протокол заседания (backend proof) занимает тысячи страниц и
> именно он проверяется по правилам. **Привязка к коду.**
> [source:rattle/compiler/backend/README.md::The backend takes MIR to an executable];
> [source:rattle/compiler/backend/build/src/lib.rt::build];
> [source:rattle/compiler/driver/src/query.rt::Key].
> Числа — `ast-index.json`, `ast-deep.json`; методика — [[AST Index]].

## Ограничения счёта

Числа даны после исправления escape-aware token-сканера, см.
[[Deeper Pass Review]]. Границы функций, размеры и плотность контрактных
слов — отдельный слой [[Rattle Function Index]].

- Сканер `.rt` не знает макросов, generics и вложенности областей; он
  считает item-слова после вычистки комментариев/строк. Поэтому это
  структурная карта, а не полноценный AST и не доказательство, что файл
  парсится компилятором.
- Даже слово `requires` может быть частью имени/текста; мы называем это
  «частотностью токена», а не числом proof obligations.
- `.antt` покрывает только non-core файлы; 2 316 `.core.antt` вне
  грамматики. 51 файл с parse errors (50 mathlib, 1 tools) не учтён в
  успехах, но остаётся в totals узлов/топ-списков.
- Все числа включают тесты, если не сказано «production». См.
  [[AST Deep Index]] о разделении тестов в Rust.

## Связи

- [[Home]] · [[AST Index]] · [[AST Deep Index]]
- [[Rattle Module Map]] · [[Compilation Pipeline]] · [[Contracts and Proof Architecture]]
- [[AnTT Proof Corpus Anatomy]] · [[AnTT Rust Host Hotspots]]
