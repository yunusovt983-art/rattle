---
title: "index"
aliases: ["Индекс Rattle", "Rattle index"]
tags: [rattle, index, meta]
type: index
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-23
summary: "Сгенерированный индекс всех заметок Language/rattle с числом слов, Mermaid-диаграмм, цитат и ссылок."
---

# index

Сгенерировано `build_index.py` по frontmatter. Заметок: 49; Mermaid-диаграмм: 50; цитат `source`: 266; wikilinks: 441.

Начни с [[Home]] и [[Rattle HLD]]. Машинные числа лежат в `.workflow/rattle-architecture/code-index.json`; происхождение и границы — в [[Method and Evidence]].

## Architecture (12)

| Заметка | Тип | Слов | Диагр. | Цитат | О чём |
|---|---|---:|---:|---:|---|
| [[AnTT Architecture]] | architecture | 747 | 1 | 9 | AnTT — кубический proof assistant с двумя ядрами: elaborator строит термы, kernel судит, tactics ищет доказательства, кеш и потоки ускоряют проверку. |
| [[Bootstrap Chain]] | architecture | 493 | 1 | 6 | AnTT собирает stage 1, затем компилятор пересобирает себя до двух совпадающих O3-сборок; отдельно можно перепроверить доказательства без Rattle-бинарника. |
| [[Build System and Bazel Architecture]] | architecture | 501 | 1 | 6 | Rattle собирает Bazel по крейтам и функциям, AnTT — Cargo-workspace из 26 пакетов, x86-model — Lake и AnTT; общий интерфейс задаёт контракт межфайловой инкрементальности. |
| [[Compilation Pipeline]] | architecture | 490 | 1 | 6 | Путь Rattle-функции через syntax → resolve → types/typeck → elaborate → borrowck → lower: где создаётся MIR и где начинаются доказательства. |
| [[Contracts and Proof Architecture]] | architecture | 539 | 1 | 5 | Контракт — предикат на запуск MIR; генератор целей и тактики предлагают доказательство, а AnTT проверяет его; IsVerified гарантирует поведение main. |
| [[LSP and Code Navigation]] | architecture | 1135 | 1 | 5 | Навигация по Rattle через LSP: готовый antt lsp для .antt, его FrontEnd-шов, чего не хватает для rattle lsp, и проект на query-движке Session. |
| [[MIR Semantics and Program Logic]] | architecture | 525 | 1 | 9 | MIR как дерево выборов, операций и вызовов; история и world моделируют потоки и гонки; triple и separation logic доказывают контракты. |
| [[Rattle HLD]] | overview | 677 | 1 | 4 | Двенадцать решений, которые объясняют форму Rattle: контракты в AnTT, доверенный фронтенд, верифицированный бэкенд и bootstrap. |
| [[System Overview and Three Artifacts]] | architecture | 526 | 1 | 3 | rattle, antt и x86-model — три самостоятельных проекта, связанные контрактом AnTT, общей моделью машины и bootstrap-цепочкой. |
| [[Trusted Base and Threat Model]] | architecture | 535 | 1 | 5 | Что Rattle доказывает при корректной TCB, что в неё входит, почему borrow checker и prover не доверяются и где заканчиваются гарантии. |
| [[Verified Backend and Refinement]] | architecture | 517 | 1 | 5 | Три кодогенератора и три пресета под одной теоремой IsBuiltFrom; IsCompiledFrom переносит контракты MIR на ELF и модель x86/Linux. |
| [[x86 Model Architecture]] | architecture | 790 | 1 | 12 | x86-model — двойная Lean/AnTT модель процессора, Linux-процессов, исполняемый runner и demo-компилятор с теоремой CompilerCorrect. |

## Deep Dives (14)

| Заметка | Тип | Слов | Диагр. | Цитат | О чём |
|---|---|---:|---:|---:|---|
| [[AnTT Cache and Parallel Checking]] | deepdive | 739 | 2 | 9 | Как устроены реально построенные кеш групп AnTT и параллельная проверка модулей; что осталось только проектом, включая per-definition verdict cache. |
| [[AnTT Kernel and Elaboration]] | deepdive | 537 | 1 | 6 | Elaboration строит готовый терм из surface-текста, а kernel судит его: forced solutions, blanks, conversion, тактики и независимое доказанное ядро. |
| [[AnTT Proof Corpus Anatomy]] | deepdive | 615 | 1 | 3 | 38 217 non-core .antt, 112,5 млн AST-узлов: Mathlib 63,4 %, backend 87,7 % компилятора, 195 784 signature и 283 091 clause; импортные оси и крупнейшие файлы. |
| [[AnTT Rust Host Hotspots]] | deepdive | 762 | 1 | 6 | AST-карта Rust-хоста AnTT: 15,3 млн узлов, 44 620 функций; antt-elab 46,6 %, тесты 34,3 %, топ-функции — сообщения; Plugin/Tactic — точки расширения. |
| [[Backend Presets and Code Generation]] | deepdive | 514 | 1 | 5 | Dev, O3 и baseline: какие проходы идут, чем отличаются quick/optimizing/baseline и как один ABI и одна теорема удерживают три генератора. |
| [[Exprc Proof Boundary]] | deepdive | 614 | 2 | 17 | Почему контракт compile начинается с дерева Expr, как evaluate и link связывают его с выводом ELF и какие допущения нужны для Prints. |
| [[From Source to MIR]] | deepdive | 605 | 1 | 9 | Как Rattle-фронтенд превращает .rt-функцию в MIR: парсер, имена, типы, elaboration с явными drops, borrow checker и lowering; границы доказанного. |
| [[Incremental Query Engine]] | deepdive | 540 | 1 | 13 | Как журнал чтений и две ревизии позволяют пропустить запрос или остановить распространение изменений после пересчёта. |
| [[Proof Generation and Checking]] | deepdive | 521 | 1 | 5 | Derivation выбирает правила владения, proof-terms строит цели NAME-needs, автор пишет proof terms, AnTT проверяет, а contracts связывают крейты в IsVerified. |
| [[Rattle Borrow Checking and Lifetimes]] | deepdive | 991 | 2 | 6 | Владение и borrow checker Rattle: linear/Drop/Copy, путь-чувствительный поиск только для проваленного займа, lifetimes как flat list и свидетели вместо trait solving. |
| [[Rattle Compiler AST Anatomy]] | deepdive | 822 | 1 | 3 | AST-анатомия компилятора: .rt-функции, requires/ensures/ghost, unsafe по фазам и 24 млн .antt-узлов доказательств; backend — 87,7 % proof-массы. |
| [[Rattle Effects and Totality]] | deepdive | 1057 | 3 | 14 | Что доказывает Rattle про операторы, панику, потоки, async/pin и SIMD; чем ограничены total-гарантии и почему FFI, asm, ресурсы и side channels остаются вне вердикта. |
| [[x86 Examples and Evidence]] | deepdive | 821 | 1 | 10 | Восемь сценариев x86-examples — Linux, KVM, Doom, GCC, Java, Lean, nginx, Python: сколько шагов модели, что доказывается достижимостью и почему это слабые тесты правил. |
| [[x86 User Machine and Runner]] | deepdive | 548 | 1 | 4 | UserMachine — семантика многопоточного Linux-процесса над x86; World и Allocator закрывают окружение, x86-run исполняет ELF, x86-demo доказывает CompilerCorrect. |

## Concepts (4)

| Заметка | Тип | Слов | Диагр. | Цитат | О чём |
|---|---|---:|---:|---:|---|
| [[Backend Refinement]] | concept | 379 | 1 | 5 | Refinement в Rattle — теорема о соответствии MIR-запусков запускам ELF на модели x86/Linux; она переносит IsVerified на машинный код, но не доказывает совпадение модели с железом. |
| [[Contract and Triple]] | concept | 391 | 1 | 6 | Контракт Rattle — один предикат на запуск MIR; triple соединяет предпосылку, разрешённые эффекты и постусловие, а requires/ensures — его синтаксический сахар. |
| [[MIR]] | concept | 357 | 1 | 5 | MIR — промежуточное представление Rattle с формальной семантикой, граница доверия фронтенда, предмет теорем и вход верифицированного backend. |
| [[Trusted Base]] | concept | 407 | 0 | 1 | Trusted computing base — то, что принимается без доказательства; в Rattle это фронтенд, определения, AnTT, модель машины, драйвер, сборка и бинарник. |

## Indexes (10)

| Заметка | Тип | Слов | Диагр. | Цитат | О чём |
|---|---|---:|---:|---:|---|
| [[AST Deep Index]] | index | 992 | 1 | 7 | Где на самом деле масса AST: Mathlib 63,4 % .antt, backend 87,7 % компилятора, antt-elab 46,6 % Rust-хоста; тесты 34,3 % Rust-узлов, топ-функции — рендер сообщений. |
| [[AST Graph Index]] | index | 762 | 3 | 0 | Что AST Rust-хоста AnTT может сказать о связях: 563 671 call_expression, 44 620 функций, только 10,1 % вызовов попадают в единственное имя; 3 702 impl и контексты El/Machine/Reader, размазанные по десяткам файлов. |
| [[AST Index]] | index | 746 | 1 | 3 | Три AST-прохода по снимку: 38 217 .antt и 112,5 млн узлов, 1 604 .rs и 15,3 млн узлов, 7 643 .rt и 9,88 млн токенов; parsers, покрытие и границы. |
| [[AnTT Crate Map]] | index | 480 | 1 | 3 | 26 Cargo-пакетов AnTT, 52 внутренних ребра и граница между elaborator, общими термами, основным и доказанным ядрами. |
| [[Code Index]] | index | 502 | 0 | 0 | Детерминированный инвентарь снимка: 59 147 записей, 684,9 МБ, 13,2 млн текстовых строк; разрез по проектам, расширениям и происхождению. |
| [[Logic Library Map]] | index | 330 | 0 | 1 | 24 каталога rattle/logic: семантика MIR, ownership, triples, separation logic, typing, guarantees, floats, IO и расширения. |
| [[Rattle Function Index]] | index | 913 | 3 | 4 | Исправленный span-слой .rt: 76 426 тел функций, медиана 9 строк, 76 функций ≥100 строк; топ op/render/pair, плотность requires/ensures по группам. |
| [[Rattle Module Map]] | index | 368 | 0 | 0 | 25 верхнеуровневых модулей компилятора Rattle: роль, размер и связи с pipeline, доказательствами и backend. |
| [[Subsystem Map]] | index | 393 | 0 | 0 | Карта каталогов rattle-main по назначению: где компилятор, где доказательства, где библиотеки, тесты, модели и привнесённые переводы. |
| [[Test Map]] | index | 355 | 0 | 0 | Какие проверки есть в снимке: 4 333 ожидания AnTT, 935 #[test] в 158 .rt-файлах, 302 theorem_test и 23 семейства тестов Rattle; прогонов не было. |

## Research (9)

| Заметка | Тип | Слов | Диагр. | Цитат | О чём |
|---|---|---:|---:|---:|---|
| [[Deeper Pass Review]] | research | 608 | 1 | 2 | Глубокий проход после AST: нашёл и исправил ошибку сканера char-литералов, пересчитал числа .rt и добавил span-индекс функций с границами и контрактной плотностью. |
| [[Function Span Correction]] | research | 701 | 2 | 4 | Поправка к span-проходу: первый top-level { после fn часто был блоком requires/ensures, а не телом. Тела: 76 895 → 76 426; медиана 3 → 9 строк; ≥100 строк: 45 → 76. |
| [[Karpathy LLM Wiki Interpretation]] | research | 490 | 1 | 0 | Language/rattle как LLM Wiki Андрея Карпати: сырьё → поддерживаемая вики → AGENTS-контракт, связанные атомарные заметки, машинные индексы и цикл ingest/lint. |
| [[Method and Evidence]] | research | 671 | 1 | 0 | Как собран этот «второй мозг»: неизменный снимок, детерминированный индекс, ручное чтение источников, Mermaid-контракт и SHA-256; что не проверялось. |
| [[Open Questions and Limits]] | research | 564 | 0 | 9 | Что не доказано и не проверено в снимке Rattle: доверие к фронтенду, дыры кеша, модель железа, границы IO/ресурсов и статический характер исследования. |
| [[Press Coverage and Parser Bugs]] | research | 856 | 1 | 8 | Разбор новостного пересказа Rattle и трёх контрпримеров к грамматике: что подтверждает код, что упрощено и почему «verified parser» не означает «спецификация выражает замысел». |
| [[Rattle Architecture Source Audit]] | research | 1487 | 0 | 17 | Аудит источников и заявлений Rattle: GitHub — первоисточник; 10× и <100 мс — цели, компилятор написан на Rattle, а не Rust; 1,5× zlib — preliminary decompress-бенчмарк; границы verified уточнены. |
| [[Rattle to TurboTensor]] | research | 349 | 1 | 6 | Как связать полный допуск, журнал отказов и зависимости поиска KV с механизмами Rattle. |
| [[Second Pass Review]] | research | 527 | 0 | 0 | Второй проход: 0 ошибок после исправлений, 32/32 Mermaid, 59 147 записей manifest, 40 содержательных заметок и протокол найденных расхождений. |

## Связи

- [[Home]] — карта контента и точка входа.
- [[Method and Evidence]] — как получены числа и что не проверялось.
- [[Log]] — хронология.
