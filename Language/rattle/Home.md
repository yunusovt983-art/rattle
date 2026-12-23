---
title: "Home"
aliases:
  - "Rattle wiki"
  - "Rattle — второй мозг"
tags:
  - rattle
  - moc
type: MOC
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "Точка входа в LLM-вики Rattle: что за система, как читать, все разделы, машинные индексы и границы исследования."
---

# Home

> **TL;DR.** Это «второй мозг» по снимку `reference_Language/rattle-main`:
> 49 содержательных заметок (плюс эта карта, контракт, журнал и
> сгенерированный индекс), 10 обзорных заметок в Indexes и 5 содержательных разделов.
> Rattle — Rust-подобный язык с контрактами на AnTT, formally defined MIR,
> verified backend до x86-64 Linux и собственным bootstrap. Начни с
> [[Rattle HLD]] и [[System Overview and Three Artifacts]], затем
> [[Compilation Pipeline]].

## Что это за система

| Артефакт | Размер | Роль |
|---|---:|---|
| [`rattle/`](../../reference_Language/rattle-main/rattle/README.md) | 33 725 файлов · 210,4 МБ | язык, компилятор, program logic, stdlib, примеры |
| [`antt/`](../../reference_Language/rattle-main/antt/README.md) | 24 028 · 463,3 МБ | proof assistant: kernel, elaborator, tactics, cache |
| [`x86-model/`](../../reference_Language/rattle-main/x86-model/README.md) | 1 384 · 11,1 МБ | Lean/AnTT модели x86 и Linux-процессов |

Всего — 59 147 записей, 684,9 МБ, 13,2 млн физических текстовых строк.
Это **статический снимок**: без `.git`, без запусков сборки и тестов.
Числа и метод — [[Code Index]] и [[Method and Evidence]].

## Маршрут чтения

1. [[Rattle HLD]] — двенадцать решений, которые объясняют форму системы.
2. [[System Overview and Three Artifacts]] — три проекта и их общий контракт.
3. [[Compilation Pipeline]] — путь `.rt` → MIR → доказательство → ELF.
4. [[Contracts and Proof Architecture]] — как контракт становится целью.
5. [[Verified Backend and Refinement]] — почему `IsVerified` не теряется в кодегене.
6. [[Trusted Base and Threat Model]] — что именно принимается на веру.
7. Дальше — по интересу: Architecture → Deep Dives → Concepts.

## Architecture (12)

| Заметка | О чём |
|---|---|
| [[Rattle HLD]] | 12 решений и форма системы |
| [[System Overview and Three Artifacts]] | `rattle` / `antt` / `x86-model` и масштаб |
| [[Compilation Pipeline]] | `syntax → resolve → types → elaborate → borrowck → lower` |
| [[Contracts and Proof Architecture]] | `requires/ensures/spec`, цели, `IsVerified` |
| [[Verified Backend and Refinement]] | пресеты, кодогенераторы, `IsBuiltFrom`/`IsCompiledFrom` |
| [[MIR Semantics and Program Logic]] | дерево, память, история, world, triple |
| [[Bootstrap Chain]] | AnTT → stage 1 → self-host → byte equality |
| [[Trusted Base and Threat Model]] | TCB, гарантии и известные границы |
| [[AnTT Architecture]] | поверхность, термы, два ядра, кеш |
| [[x86 Model Architecture]] | модель процессора, Linux-процессов, runner, demo |
| [[Build System and Bazel Architecture]] | Bazel × Cargo × Lake, `CrateInfo`, proof actions |
| [[LSP and Code Navigation]] | `antt lsp` уже есть; проект `rattle lsp` на `Session` и query engine |

## Deep Dives (14)

| Заметка | О чём |
|---|---|
| [[From Source to MIR]] | frontend: syntax, resolve, types, elaborate, borrowck, lower |
| [[Proof Generation and Checking]] | derivation → цели → `proofs/` → AnTT → `IsVerified` |
| [[Backend Presets and Code Generation]] | Dev / O3 / Baseline и три генератора |
| [[AnTT Kernel and Elaboration]] | forced solutions, blanks, tactics, kernel |
| [[AnTT Cache and Parallel Checking]] | групповой кеш, чтения, модули и потоки |
| [[x86 User Machine and Runner]] | `UserMachine`, `World`, `x86-run`, `CompilerCorrect` |
| [[x86 Examples and Evidence]] | 8 примеров: 52–720 млн шагов, что достигается и чего запуск не доказывает |
| [[Rattle Compiler AST Anatomy]] | `.rt` и `.antt` по фазам; backend — 87,7 % proof-массы |
| [[Exprc Proof Boundary]] | Где начинается гарантия компилятора выражений и что связывает дерево с выводом ELF? |
| [[AnTT Rust Host Hotspots]] | Rust AST: `antt-elab` 46,6 %, тесты 34,3 %, трейты и гигантские функции |
| [[Incremental Query Engine]] | Что пересчитывается после правки и где останавливается каскад изменений |
| [[AnTT Proof Corpus Anatomy]] | `.antt`: Mathlib 63,4 %, backend 87,7 % компилятора, импортные оси |
| [[Rattle Borrow Checking and Lifetimes]] | linear/Drop/Copy, moves и займы, witnesses вместо trait solving |
| [[Rattle Effects and Totality]] | proof obligations операторов, abort, потоки, pin/async, SIMD и границы total |

## Concepts (4)

| Заметка | О чём |
|---|---|
| [[MIR]] | представление, формальная семантика, граница доверия |
| [[Contract and Triple]] | предикат на запуск, `partial`/`total`, `spec` |
| [[Backend Refinement]] | соответствие MIR-запусков машинным |
| [[Trusted Base]] | trusted / verified / tested и цена каждого |

## Indexes (10)

| Заметка | О чём |
|---|---|
| [[Code Index]] | 59 147 записей, разрезы по проектам, расширениям, корзинам |
| [[Subsystem Map]] | каталоги и их назначения |
| [[Rattle Module Map]] | 25 модулей компилятора и размер |
| [[AnTT Crate Map]] | 26 пакетов, 52 внутренних ребра, граница ядра |
| [[Logic Library Map]] | 24 каталога `logic`, от семантики до checker'а |
| [[Test Map]] | 4 333 ожидания AnTT, 935 `#[test]`, 302 `theorem_test` |
| [[AST Index]] | 38 217 `.antt` / 112,5 млн узлов; 1 604 `.rs`; 7 643 `.rt`; парсеры и границы |
| [[AST Deep Index]] | hotspots: Mathlib 63,4 %, backend 87,7 %, `antt-elab` 46,6 %, тесты 34,3 % |
| [[Rattle Function Index]] | 76 426 тел: медиана 9 строк, 76 ≥100 строк, плотность requires/ensures |
| [[AST Graph Index]] | 563 671 call-выражение, совпадение имён 79,5 % / уникально 10,1 %; impl-топология |

## Research (9)

| Заметка | О чём |
|---|---|
| [[Method and Evidence]] | как получены числа, что не проверялось, как повторить |
| [[Karpathy LLM Wiki Interpretation]] | три слоя LLM Wiki и их отображение на Rattle |
| [[Open Questions and Limits]] | открытые вопросы, статический характер, ограничения |
| [[Press Coverage and Parser Bugs]] | новостной пересказ, три дефекта грамматики и граница «parser ≡ spec» |
| [[Rattle Architecture Source Audit]] | первоисточники, матрица заявлений и границы целей/результатов |
| [[Second Pass Review]] | что нашла финальная проверка и что исправлено |
| [[Rattle to TurboTensor]] | перенос решений в Noema и границы гарантий |
| [[Deeper Pass Review]] | исправление escape-сканера и новые span-индексы функций |
| [[Function Span Correction]] | поправка: requires-блок был принят за тело; 76 895 → 76 426 тел |

## Как найти заметки по исходнику

Откройте `.workflow/rattle-architecture/citation-index.json`. Первый ключ — путь от корня снимка, второй — буквальный фрагмент кода из цитаты. Например, по `rattle/compiler/engine/src/update.rt` и `check_reads` можно найти разбор проверки зависимостей. Список хранит каждое упоминание. При смене снимка проверьте выводы в этих заметках. Индекс охватывает явные цитаты, поэтому отсутствие записи не исключает других зависимостей.

## Машинные артефакты

`Language/rattle/.workflow/rattle-architecture/`:
`code-index.json`, `module-index.json`, `crate-index.json`,
`test-index.json`, `source-manifest.sha256`, `note-stats.json`,
`validation-report.json`; AST-слой — `ast-index.json`, `ast-deep.json`;
глубокий слой — `index_deep.py`, `deep-index.json`, `deep-functions.json`;
графовый Rust-слой — `index_graph.py`, `ast-graph-index.json`;
скрипты `index_code.py`, `index_ast.py`, `build_index.py`,
`validate_kb.py`, `build_ast_env.sh`; план — `note-plan.md`.

## Связи

- [[index]] — сгенерированный индекс всех заметок.
- [[AGENTS]] — контракт для следующего ИИ-агента.
- [[Log]] — хронология.
- [[Method and Evidence]] — как читать цифры и citations.
