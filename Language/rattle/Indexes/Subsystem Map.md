---
title: "Subsystem Map"
aliases:
  - "Rattle subsystem map"
tags:
  - rattle
  - index
type: index
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "Карта каталогов rattle-main по назначению: где компилятор, где доказательства, где библиотеки, тесты, модели и привнесённые переводы."
---

# Subsystem Map

Числа — из `code-index.json` (физические строки; файлы включают symlink).
Здесь **каталог**, а не обязательно единица сборки: у Rattle единица —
крейт/Bazel-цель, у AnTT — Cargo-пакет, у x86-model — Lean-пакет и AnTT-модуль.

| Каталог | Файлов | Текстовых строк | Назначение |
|---|---:|---:|---|
| `rattle/compiler` | 21 603 | 3 246 506 | компилятор, proofs, MIR, backend, 25 module-каталогов |
| `rattle/library` | 3 726 | 586 297 | `core`, `std`, `alloc`, `heap`, `os`, `arena`, `bump`, `access`, `global`, `third_party` |
| `rattle/logic` | 2 148 | 389 244 | семантика MIR и программа-логика (24 каталога) |
| `rattle/examples` | 808 | 79 975 | `exprc`, `zlib`, `ray_tracer`, `rounding`, `chunks` |
| `rattle/tests` | 3 946 | 150 353 | 23 верхних тестовых семейства и фикстуры |
| `rattle/bootstrap` | 254 | 47 759 | AnTT-реализация stage 1 и bootstrap backend |
| `rattle/reference` | 437 | 16 111 | reference frontend: source → MIR |
| `rattle/tools` | 134 | 11 639 | formatter, tracer, profiler и др. |
| `rattle/docs` | 6 | 1 809 | GUIDE, REFERENCE, THREAT_MODEL, MACROS, BY_HAND |
| `rattle/third_party` | 622 | 74 912 | портированный код и лицензии |
| `antt/crates` | 1 740 | 1 224 804 | 20 библиотечных/CLI-пакетов поверх surface-языка и kernel |
| `antt/kernels` | 126 | 46 820 | `judge`, `proved` и три path-пакета доказанного ядра |
| `antt/lib` | 302 | 35 547 | стандартная библиотека AnTT (35 тыс. строк) |
| `antt/port` | 633 | 26 989 | портированные/адаптированные библиотеки |
| `antt/mathlib` | 11 489 | 6 577 373 | перевод почти всего Mathlib; 380,3 МБ |
| `antt/fixtures` | 8 124 | 236 399 | accept/reject/matches/native/surface фикстуры |
| `antt/third_party` | 701 | 106 023 | cubical, redtt, agda и др. |
| `antt/tools` | 605 | 88 557 | agda2antt, paste-back, генераторы и др. |
| `antt/docs` | 229 | 28 854 | спецификации, primer, kernel/elaborator docs |
| `antt/bench` | 60 | 3 080 | бенчмарки |
| `x86-model/x86` | 894 | 152 413 | ISA, decoder, memory, paging, interrupts, VMX/SVM |
| `x86-model/x86-user` | 244 | 49 735 | Linux-процессы над моделью процессора |
| `x86-model/x86-run` | 52 | 8 201 | исполнение и boot на модели |
| `x86-model/x86-demo` | 35 | 4 481 | проверенный compiler выражений |
| `x86-model/x86-examples` | 50 | 889 | скрипты-сценарии на машине |
| `x86-model/third_party` | 102 | 17 243 | XED и др. |

`x86-examples` — почти целиком оболочка и скрипты; 889 строк включают README
и shell-обёртки, а не модель.

## Как читать карту

- **Хочешь понять компилятор** — `rattle/compiler/*`, начни с
  [[Rattle Module Map]], затем [[Compilation Pipeline]].
- **Хочешь понять доказательства** — `rattle/logic/*` + `rattle/compiler/proving`
  + `rattle/library/*/specs`, `proofs`; см. [[Logic Library Map]] и
  [[Contracts and Proof Architecture]].
- **Хочешь понять trust boundary** — `rattle/docs/THREAT_MODEL.md`,
  `rattle/compiler/backend/refinement`, `rattle/bootstrap`, `antt/kernels`;
  см. [[Trusted Base and Threat Model]].
- **Хочешь понять AnTT** — `antt/crates`, `antt/kernels`, `antt/docs`; см.
  [[AnTT Crate Map]] и [[AnTT Architecture]].
- **Хочешь понять модель x86** — `x86-model/*`; см.
  [[x86 Model Architecture]].

## Оговорки

1. Каталог `third_party` включает ряд внешних или портированных файлов;
   он не входит в «first-party и тесты» в [[Code Index]].
2. Симлинки в `antt/third_party` и Rattle-логике указывают на те же файлы;
   записи считаются файлами, но это не независимые исходники.
3. `antt/mathlib` — перевод, а не библиотека, написанная для AnTT; его
   миллионы строк нельзя приписать авторству ядра.

## Связи

- [[Home]] · [[Code Index]] · [[Rattle Module Map]] · [[AnTT Crate Map]]
- [[Logic Library Map]] · [[Test Map]] · [[Method and Evidence]]
