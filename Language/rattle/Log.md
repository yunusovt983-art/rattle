---
title: "Log"
aliases:
  - "Rattle research log"
tags:
  - rattle
  - log
type: meta
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "Журнал архитектурного исследования Rattle: ingest, индексы, заметки, проверки. Дописывать только в конец."
---

# Log

Хронология `Language/rattle`. Формат записи: `## [YYYY-MM-DD] тип | объект`.
Записи только дописываются в конец; история не переписывается.

## [2026-12-19] ingest | reference_Language/rattle-main

Зафиксирован статический снимок: 59 147 записей (57 870 файлов и 1 277
symlink), 684 907 791 байт, 13 218 788 текстовых строк; `.git` отсутствует.
Снимок не изменялся. Созданы `index_code.py`, `code-index.json`,
`module-index.json`, `crate-index.json`, `test-index.json` и
`source-manifest.sha256`.

## [2026-12-19] index | структура Rattle

Посчитаны три проекта: `rattle` — 33 725 файлов / 210,4 МБ; `antt` —
24 028 файлов / 463,3 МБ; `x86-model` — 1 384 файла / 11,1 МБ. AnTT:
26 Cargo-пакетов и 52 внутренних ребра. Rattle: 25 модулей компилятора,
2 046 `BUILD.bazel`. Зафиксированы 4 333 ожидания `-- expect:` в фикстурах
AnTT и 935 `#[test]` в 158 `.rt`-файлах.

## [2026-12-19] research | архитектурные заметки

Созданы Architecture (11), Deep Dives (6), Concepts (4), Indexes (6) и
Research (4) заметки. Прочитаны README, compiler/logic docs, AnTT overview
и parallelism, x86-model CLAIM/THEOREMS; ключевые утверждения привязаны к
`[source:path::Symbol]`. Созданы `Home`, `AGENTS`, `note-plan.md`,
`build_index.py` и `validate_kb.py`.

## [2026-12-19] validation | первый прогон

Запуск проверки ссылок, цитат и Mermaid. Результат фиксируется в
`validation-report.json`; после исправления ошибок — см. [[Second Pass Review]].

## [2026-12-19] validation | второй проход

`validate_kb.py --check-manifest --mmdc …`: 35 Markdown-файлов, 0 ошибок,
0 предупреждений; 24/24 Mermaid отрендерены; 126 цитат и 351 wikilink-
вхождения разрешены; 59 147 строк SHA-256-манифеста совпали, 0 missing,
0 extra. `note-stats.json`: 31 содержательная заметка, 24 диаграммы,
126 цитат, 245 wikilinks. Исправлены неверные символы цитат, `.rt`→`.rs`
для AnTT-крейтов, счётчик `BUILD.bazel` (2046), строка `x86-examples` (889)
и два заголовка Фейнмана. Расхождение docs 2 423/1 928 против измеренного
2 406/1 927 зафиксировано в [[Test Map]].

## [2026-12-19] pointers | Wiki_Arch

В `Wiki/README.md` добавлена строка Rattle, ведущая на `Language/rattle/Home.md`;
в корневой `README.md` — строка таблицы проектов с версией research preview
(snapshot 2026-12-17). Снимок `reference_Language/rattle-main` не изменялся.

## [2026-12-19] skills | rattle / rattle-wiki

Созданы `skills/rattle/SKILL.md` — архитектурный навигатор по Rattle — и
`skills/rattle-wiki/SKILL.md` — обслуживание этой вики (ingest, query, lint,
перегенерация индексов, SHA-256). Строки добавлены в таблицу скиллов
`README.md`; `skills/wiki-arch/SKILL.md` дополнен Rattle в эталонах и
«Связанных скиллах». Оба новых скилла и обновлённый `wiki-arch` скопированы
в `~/.dsh/skills/`; загрузка каталога подтверждена. Счётчики вики не менялись.

## [2026-12-19] ingest | OpenNET и три ошибки грамматики

Добавлена заметка [[Press Coverage and Parser Bugs]]: сверка новостного
пересказа OpenNET с кодом и разбор трёх контрпримеров Modestas Valauskas
к грамматике Rattle (hint перед char-литералом, супертрейт с именем `spec`,
target clause после bounds). Подтверждено, что «verified parser» означает
`parser ≡ grammar spec`, а не `spec ≡ замысел`; сборка и контрпримеры нами
не воспроизводились. Исправлена формулировка «эталонная реализация на Rust»:
компилятор Rattle написан на Rattle, Rust — хост AnTT. Числа вики
пересчитаны: 32 содержательные заметки, 25 Mermaid, 134 цитаты,
257 wikilinks; обновлены Home, AGENTS, note-plan, `index.md`, скиллы и README.

## [2026-12-19] ingest | официальный AnTT README

Сверен `antt/README.md` с вики. В `Architecture/AnTT Architecture.md`
добавлены мотивация для агентского масштаба, controlled unfolding и
opaque-by-default, preliminary-оценка Mathlib (≈6 мин на 16 ядрах), сборка
≈15 мин / 9 GiB и условие `overflow-checks = true` для встраивания.
В `Deep Dives/AnTT Cache and Parallel Checking.md` уточнено: фраза README
«cached at the declaration level» — краткая; фактически построен кеш групп
объявлений, а per-definition verdict cache остаётся проектом. Итог:
139 цитат, 16 289 слов; 32 заметки, 25 Mermaid, 257 wikilinks. Сборка и
Mathlib-бенчмарк не запускались.

## [2026-12-19] ingest | x86-examples README

Добавлена заметка `x86 Examples and Evidence` по официальному
`x86-model/x86-examples/README.md`. Зафиксированы восемь примеров
(Linux, KVM, Doom, GCC, Java, Lean, nginx, Python), их шаги и время, а
также главная оговорка: достижимость состояний ≠ корректность программы;
примеры слабые тесты — сломанные правила модели многие прогоны не замечали;
нет fork/execve, сбойных записей и проверки memory order. Отмечены ранний
fetch и stuck-запуски, `io_uring` у Lean, требования к окружению и 390 МБ /
2,5 ГБ на downloads/work. Числа теперь: 33 заметки, 26 Mermaid,
149 цитат, 269 wikilinks, 17 084 слова. Запуски примеров не выполнялись.

## [2026-12-19] ingest | x86-model README

Сверен верхний `x86-model/README.md`. В `Architecture/x86 Model Architecture.md`
добавлены: Lean/AnTT-двойник vs Lean-only runner/demo, `ANTT_HOME`/`env.sh`/
`./env.sh ./build_all.sh`/`lake build`, требования x86-64 Linux 6.7+, «x86-run —
не sandbox», end-to-end пример `-21`, heavy red-teaming by Claude и fuzz
testing на железе (tested, not proved). В `x86 Examples and Evidence.md`
зафиксировано docs-расхождение: верхний README даёт для `linux/run.sh shell`
5 минут, а x86-examples/README.md — 9 минут для linux; не измерялось.
Итог: 156 цитат, 17 355 слов; 33 заметки, 26 Mermaid, 269 wikilinks.

## [2026-12-19] ast | глубокий AST-проход по Rattle

Построен отдельный AST-слой: `index_ast.py` разобрал 38 217 non-core
`.antt` штатной tree-sitter-грамматикой (112 538 519 узлов; 195 784
`signature`, 283 091 `clause`; 51 файл с parse errors; 2 316 `.core.antt`
исключены), 1 604 `antt/**/*.rs` через tree-sitter-rust (15 306 976 узлов,
44 620 функций, 24 586 методов; 4 файла с ошибками) и 7 643 обычных `.rt`
структурным токен-сканером (9 863 087 токенов, 78 903 `fn` — не парсер
компилятора). Артефакты: `ast-index.json`, `ast-deep.json`,
`build_ast_env.sh`, `ast-requirements.txt` в `.workflow/rattle-architecture/`.

Добавлены [[AST Index]], [[AST Deep Index]] и три вертикали:
[[Rattle Compiler AST Anatomy]], [[AnTT Rust Host Hotspots]],
[[AnTT Proof Corpus Anatomy]]. Главные разрезы: Mathlib — 63,4 % `.antt`-
узлов; backend — 87,7 % узлов компилятора; `antt-elab` — 46,6 % Rust-узлов
и почти половина его узлов в тестах; топ-функции — `word`, `shows`,
`render`, печать. Обновлены Home, AGENTS, note-plan, Method and Evidence,
Second Pass Review, скиллы и таблицы README; схема-пакет лежит в
`Wiki/Rattle/AST Diagrams.md` со строкой в `Wiki/README.md`.

Финальная проверка: 42 Markdown-файла, 31/31 Mermaid, 178 цитат, 445
wikilink-вхождений (38 содержательных заметок, 317 ссылок, 21 319 слов);
59 147 SHA-256-строк без ошибок. Исходники снимка не менялись; сборка,
тесты и semantic call graph не запускались.

## [2026-12-19] research | аудит источников Rattle

Добавлена `Research/Rattle Architecture Source Audit`: сверка OpenNET,
официального GitHub и вторичных публикаций. Подтверждено: main-коммит
`3237c1496b…` (`Initial release`, 2026-12-17) и SHA-256 четырёх README
совпадают со снимком; компилятор написан на Rattle, Rust — хост AnTT;
10× debug и <100 мс — цели, zlib 1.5× — preliminary decompress-бенчмарк,
«сквозная верификация» ограничена trusted base и моделью x86/Linux.
Добавлена матрица «заявление → свидетельство» и список источников;
`Press Coverage and Parser Bugs` ссылается на аудит.

Итог: 39 содержательных заметок, 31 Mermaid, 195 цитат, 333 wikilinks
внутри заметок и 22 817 слов; `validate_kb` по 43 Markdown-файлам — 463
wikilink-вхождения, 0 ошибок. Новых диаграмм и исходников не менялось;
сборка/Rattle-бенчмарки не запускались.

## [2026-12-19] architecture | LSP и навигация по коду Rattle

Добавлена `Architecture/LSP and Code Navigation`: `antt lsp --stdio`
уже даёт для `.antt`/`.core.antt` диагностику, semantic tokens, hover,
go-to-definition и форматирование через `antt_ide::FrontEnd`. Для `.rt`
сервера нет; проектная схема — тонкий `rattle lsp` над
`rattle_ide::Analysis` и живым `driver::Session` с query-движком
`Key → Value`, плюс новые таблицы `span → ItemId` и типов. Разобраны
ограничения (`Key::Mentions` не равен references, UTF-16 ↔ байты,
overlay, отмена) и фазы MVP. HLD получил раздел о навигации; пакет
схемы — `Wiki/Rattle/LSP Navigation.md` со строкой в `Wiki/README.md`.
Итог: 40 содержательных заметок, 32 Mermaid, 200 цитат, 346 wikilinks
внутри заметок, 23 994 слова; по 44 Markdown-файлам — 479 ссылок.

## [2026-12-19] skills | Архитектура Rattle: LSP и source audit

Обновлены `skills/rattle/SKILL.md` (LSP-навигация: `antt lsp` для
`.antt`/`.core.antt`, проект `rattle lsp` для `.rt`; новая строка
«Навигация» в ключевых опорах, ссылки на source audit, ловушка
«`Key::Mentions` не references»), `skills/rattle-wiki/SKILL.md` (когда
проверять LSP-навигацию и предупреждение не путать `antt lsp` с
Rattle LSP), `skills/wiki-arch/SKILL.md` и строки README, описывающие
оба скилла. Скиллы синхронизированы в `~/.dsh/skills/`; счётчики вики
не менялись: 40 заметок, 32 Mermaid, 200 цитат, 346 wikilinks внутри
заметок, 23 994 слова; 44 Markdown-файла, 479 ссылок в validate.

## [2026-12-20] ingest | exprc и повторная индексация

Повторный запуск index_code.py дал идентичный SHA-256 манифеста из [[Code Index]]. Сохранён существующий [[AST Index]]. Добавлен [[Exprc Proof Boundary]] с ручной трассировкой вычитания и условиями Prints. Исправлены относительные ссылки [[Home]] на три исходных README. Сборку и исполнение не проводили.

## [2026-12-20] ingest | Индекс снимка и повторное вычисление запросов

Повторный обход дал побайтово тот же манифест из 59 147 записей. В code-index.json изменилась только дата генерации. Сохранены прежние AST-артефакты. В [[Incremental Query Engine]] разобраны журнал чтений, обновление ревизий и пример MIR → Mentions. Связано с [[LSP and Code Navigation]]. Компилятор не запускался.

## [2026-12-20] index | Обратные ссылки на исходники

Скрипт `build_index.py` теперь создаёт `citation-index.json` для поиска затронутых заметок по пути и цитируемому фрагменту. Пример поиска добавлен в Home.

## [2026-12-20] synthesis | Перенос в TurboTensor

В [[Rattle to TurboTensor]] связаны полный допуск, журнал отказов, повторное использование вычислений и границы утверждений с планом RT-11–RT-18. Исходники снимка сохранены. Реализация и результаты проверок ведутся в Wiki проекта TurboTensor.

## [2026-12-23] deep-index | Функции, владение и эффекты Rattle

Исправлен escape-aware token-сканер `index_ast.py`: старый счётчик путал экранированную кавычку в char-литерале с началом новой строки. Пересчитано 9 879 742 `.rt`-токена (+16 655), 78 915 `fn` (+12), 44 297 `ensures` (+7); затронуто 1 196 файлов. Добавлен `index_deep.py` → `deep-index.json` / `deep-functions.json`: 76 895 тел, медиана 3 строки, 45 функций ≥100 строк, плотность requires/ensures по группам. Новые заметки: [[Rattle Borrow Checking and Lifetimes]], [[Rattle Effects and Totality]], [[Rattle Function Index]], [[Deeper Pass Review]]. Сборка и тесты не запускались.

## [2026-12-23] correction | Function Span Correction и AST Graph Index

Обнаружена ошибка в span-экстракторе: первый top-level `{` после `fn` у функций с контрактом был блоком `requires`, а не телом. `index_deep.py` теперь пропускает сбалансированные блоки `requires`/`ensures`; 76 895 → 76 426 тел, медиана 3 → 9, ≥100 строк 45 → 76, 469 trait-деклараций без тела перешли в `bodyless` (2 488). Добавлена [[Function Span Correction]]. Новый AST-графовый слой `index_graph.py` → `ast-graph-index.json`: 563 671 call_expression, 79,5 % имён есть локально, но только 10,1 % однозначны по имени; 3 702 impl, `El` в 69 файлах, `Machine` в 49. Это census, не semantic call graph; заметка — [[AST Graph Index]].
