---
title: "AnTT Kernel and Elaboration"
aliases:
  - "AnTT kernel"
tags:
  - rattle
  - deepdive
  - antt
type: deepdive
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "Elaboration строит готовый терм из surface-текста, а kernel судит его: forced solutions, blanks, conversion, тактики и независимое доказанное ядро."
---

# AnTT Kernel and Elaboration

> **TL;DR.** AnTT разделяет «собрать терм» и «судить терм». Elaborator
> проходит `bytes → tokens → layout → CST → scope → AST → kernel terms`,
> решает метапеременные только вынужденно (forced solutions), использует
> values с метапеременными, тактики и отдельный matching-компилятор. Kernel
> получает законченный терм без метапеременных и отвечает yes/no/limit.
> Второе, «доказанное» ядро проверяет те же законченные термы отдельным
> контуром через `antt-core`.

## Теория и поверхность

AnTT реализует предикативную Cartesian cubical type theory: Π, n-арные
records с η, пути и extension types, `coe`/`hcom`, univalence с
вычислительным содержанием, indexed и higher inductive types, опциональные
классические аксиомы. В языке есть `data`, `record`, `mutual`, mixfix-
операторы, модули, `use`/`from` и тактики `rw`, `simp`, `omega`, `cc`,
`grind`. Нет `Prop`/irrelevance, K/UIP, cumulativity и tactic scripts как
отдельного языка. См. [source:antt/docs/overview.md::What AnTT has].

Поверхностный синтаксис — не «синтаксический сахар ради удобства»: модули,
импорты, опциональные implicits и instance-поиск описаны как часть
спецификации elaborator'а. Принципы (например, «решать blank только когда
решение вынуждено», «не угадывать вне тактики», «ждать, а не повторять»)
нужны для предсказуемости и кешируемости. См.
[source:antt/docs/elaborator/README.md::Forced solutions only].

## Стадии

```mermaid
flowchart TB
  SRC["surface .antt"] --> LEX["antt-elab: bytes → tokens → layout → CST"]
  LEX --> SCOPE["scope + fixity: AST"]
  SCOPE --> REF["antt-refiner: правила elaboration"]
  REF --> VAL["antt-values: blanks, unification, conversion"]
  REF --> TAC["antt-tactics: rw, simp, omega, cc, grind"]
  REF --> MATCH["antt-matches: clauses → eliminators"]
  VAL --> TERM["готовый kernel term"]
  TAC --> TERM
  MATCH --> TERM
  TERM --> JUDGE["antt-judge: основной kernel"]
  TERM --> PROVED["antt-core + antt-proved"]
  JUDGE --> REPORT["yes / no / limit"]
  PROVED --> REPORT2["независимый вердикт"]
```

> **Объяснение по Фейнману.**
> **Что происходит.** Текст разбирается в CST с учётом layout, затем
> раскрывается в имена и AST. Elaborator применяет правила вывода:
> где-то тип задан, где-то его надо вывести, где-то оставлена метапеременная.
> `antt-values` хранит вычисления с blank-ами и проверяет конверсию;
> тактики возвращают термы, `antt-matches` переводит сопоставление с
> образцом в eliminator'ы. Полученный терм без метапеременных идёт в ядро.
> **Почему так.** Если не отделить метапеременные и эвристику от судьи,
> доказательство будет зависеть от порядка поиска и от кешей. Ядро должно
> проверять конкретный терм по фиксированным правилам; поэтому blanks и
> tactics живут снаружи, а их результат всегда можно перепроверить.
> **Аналогия.** Автор может пользоваться калькулятором и подсказками, но
> экзаменационная работа оценивается по готовому ответу и явным правилам.
> **Привязка к коду.** `antt-elab` объявляет фазы и спецификацию —
> [source:antt/crates/antt-elab/src/lib.rs::antt's surface language];
> `antt-refiner` — [source:antt/crates/antt-refiner/src/lib.rs::The core of the elaborator];
> `antt-values` — [source:antt/crates/antt-values/src/lib.rs::The values of the elaborator];
> kernel — [source:antt/kernels/judge/src/lib.rs::A kernel for finished terms].

## Ядро: почему оно маленькое

`antt-judge` не печатает термы, не имеет метапеременных, не знает о
surface-языке и не зависит от других пакетов AnTT. Его задача —
типизированная конверсия и проверка завершённого терма по правилам теории.
Для ускорения в ядре есть bytecode-компилятор и интерпретатор, а также
несколько кеширующих/оптимизационных устройств; `docs/kernel/judge.md`
перечисляет их и говорит, что «обычный путь» должен согласовываться с
выключенными устройствами. Это важная архитектурная мысль: оптимизация
ядра сама является объектом проверки и не должна менять вердикт.

Рядом живёт независимая реализация правил, `antt-proved`. Её теорема (по
словам документации, не опубликованная) говорит о непротиворечивости
подмножества, а не о том, что этот конкретный binary корректен: драйвер,
перевод и предпосылки описаны отдельно. Поэтому «два ядра» — это доверие к
одной реализации плюс свидетельство другой, а не автоматическое повышение
надёжности. См. [[Trusted Base and Threat Model]].

## Как устроена практическая проверка

- `antt check` проверяет surface-файл и печатает отчёт по каждому
  объявлению; ошибки и цели — структурированные данные.
- `antt-core` принимает core-текст или проверенные файлы и может запускать
  доказанное ядро без elaborator'а.
- `antt-lsp` использует `antt-ide` как seam между frontend'ом и JSON-RPC.
- `antt-export` отдаёт внешним checker'ам сообщения с хешами, чтобы те
  могли проверить, что терм не изменился.

## Связи

- [[Home]] · [[AnTT Architecture]] · [[AnTT Crate Map]]
- [[AnTT Cache and Parallel Checking]] · [[Trusted Base and Threat Model]]
