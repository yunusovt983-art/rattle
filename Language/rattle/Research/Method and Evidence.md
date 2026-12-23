---
title: "Method and Evidence"
aliases:
  - "Rattle research method"
tags:
  - rattle
  - research
  - meta
type: research
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "Как собран этот «второй мозг»: неизменный снимок, детерминированный индекс, ручное чтение источников, Mermaid-контракт и SHA-256; что не проверялось."
---

# Method and Evidence

> **TL;DR.** Исследование статическое. Снимок
> `reference_Language/rattle-main` не изменялся; `index_code.py` посчитал
> 59 147 записей (57 870 файлов + 1 277 symlink), 684,9 МБ и записал
> SHA-256-манифест. Затем я читал README/docs/manifests и сверял ключевые
> утверждения с исходниками. Ни компилятор Rattle, ни AnTT, ни тесты не
> запускались: для этого нужен x86-64 Linux, Rust-toolchain и часы сборки.
> Поэтому вики различает **измеренное**, **прочитанное в коде** и
> **сказанное документацией**.

## Шаги

1. **Инвентаризация.** `index_code.py` обходит дерево без следования
   symlink-ам, исключая `.DS_Store`; хеширует каждый обычный файл и строку
   цели симлинка. Результат: `code-index.json`, `module-index.json`,
   `crate-index.json`, `test-index.json`, выгрузка `source-manifest.sha256`.
2. **Ориентация.** Прочитаны три корневых README, ключевые
   `docs/`, `compiler/*/README.md`, `logic/README.md`, `bootstrap/README.md`,
   `bootstrap/BACKEND.md`, `antt/docs/{overview,elaborator,kernel,parallelism}`,
   `x86-model` README/CLAIM.
3. **Сверка с кодом.** Для каждого архитектурного утверждения — ссылка
   `[source:путь::Символ]` на реально существующий текст файла. Числа — из
   JSON-индексов, а не из памяти. Спорные места фиксируются как
   документация vs измерение.
4. **Синтез.** Заметки разнесены по типам: Architecture (карта и решения),
   Deep Dives (механика), Concepts (термины), Indexes (числа), Research
   (метод и границы). Связи — wikilinks, не только иерархия каталогов.
5. **Проверка.** `validate_kb.py`: frontmatter, дубли стемов, wikilinks,
   цитаты, четыре части Фейнмана под каждой Mermaid-диаграммой, рендер
   через `mmdc`; опционально — пересчёт SHA-256.
6. **AST-проход (2026-12-19).** `index_ast.py` разбирает `.antt` штатной
   tree-sitter-грамматикой и `.rs` через tree-sitter-rust; для `.rt`
   применяется структурный token-сканер, потому что грамматики Rattle в
   снимке нет. Это отдельный слой формы, а не semantic call graph: см.
   [[AST Index]] и [[AST Deep Index]].
7. **Глубокий span-проход (2026-12-23).** После исправления escape-aware
   token-сканера `index_ast.py` даёт 9 879 742 `.rt`-токена и 78 915 `fn`.
   `index_deep.py` пропускает сбалансированные блоки `requires`/`ensures`
   и берёт первое оставшееся `{ … }` за тело → `deep-functions.json`
   (**76 426** записей) и `deep-index.json`. Первый вариант ошибочно считал
   контрактный блок телом; поправка — [[Function Span Correction]].
   Это syntactic span-слой, не call graph: см. [[Rattle Function Index]] и
   [[Deeper Pass Review]].
8. **Графовый AST-проход (2026-12-23).** `index_graph.py` парсит Rust-хост
   AnTT тем же tree-sitter-rust: считает формы `call_expression`, но
   **не** объявляет совпадение имён ребром (из 562 350 имён только 10,1 %
   указывают на единственное локальное определение), а также 3 702
   `impl`-блока и файловую экспозицию контекст-типов. Выход —
   `ast-graph-index.json`; разбор — [[AST Graph Index]].

```mermaid
flowchart LR
  RAW["reference_Language/rattle-main\nнеизменяемый снимок"] --> IDX["index_code.py\ncode/module/crate/test JSON"]
  IDX --> MAN["source-manifest.sha256"]
  IDX --> READ["чтение docs и исходников"]
  READ --> NOTES["заметки + Mermaid"]
  NOTES --> LINT["validate_kb.py\nfrontmatter, links, citations"]
  NOTES --> RENDER["mmdc\nреальный рендер"]
  MAN --> LINT
  LINT --> REPORT["validation-report.json"]
  RENDER --> REPORT
```

> **Объяснение по Фейнману.**
> **Что происходит.** Сначала фиксируется материальный носитель: какие
> файлы есть, сколько в них строк, какой у каждого SHA-256. Потом строится
> сеть утверждений: число берётся из индекса, архитектурное утверждение — из
> конкретного файла и строки/символа. Диаграмма и текст проверяются
> автоматически, а не «на глаз». **Почему так.** Иначе вики быстро
> превращается в пересказ README и теряет опору. Если завтра источник
> изменят, манифест и инвентарь покажут, что именно; если число в заметке
> разойдётся с JSON, это дефект вики, а не «примерно верно». **Аналогия.**
> Это протокол лабораторной работы: сначала фиксируют приборы и образцы,
> потом записывают измерения, а в конце подписывают журнал и прикладывают
> сырые данные. **Привязка к коду.** Индекс — `index_code.py` и
> `.workflow/rattle-architecture/code-index.json`; проверка —
> `validate_kb.py` и `validation-report.json`; манифест —
> `source-manifest.sha256`.

## Границы и что не доказано

- **Не запускались** `bazel test`, `rattle build`, `antt check`, `lake build`
  и `cargo metadata` (последний потребовал синхронизации pinned nightly и
  упёрся в ограничение доступа к `~/.rustup`). Поведение во время
  исполнения не измерялось.
- **Нет `.git`**: точный commit неизвестен; снимок датирован по mtime
  файлов (2026-12-17), а не по истории.
- **Документация — свидетельство, но не первичный код.** Там, где README
  обещает больше, чем видно в исходниках, это отмечено; где число из docs
  расходится с измеримым (например, счётчики AnTT), вики использует
  измеренное и явно говорит об этом.
- **Снимок содержит** `third_party`, Mathlib-перевод и фикстуры; их строки
  включены в общий итог, но вынесены в отдельные корзины. Сравнивать
  «LOC компилятора» с общим итогом нельзя.
- **Физические строки** включают комментарии, тесты и доказательства;
  это не чистый код и не сложность в смысле cyclomatic.
- **AST — синтаксис, не семантика.** `.rt`-счётчики получены сканером,
  а не парсером компилятора; для `.rs` не строился type-aware граф вызовов
  (rust-analyzer/LSP). 51 `.antt` и 4 `.rs` вне корректного разбора;
  счётчики включают тесты, если не сказано обратное.
- **Манифест** фиксирует снимок, но не гарантирует его происхождение: у него
  нет подписи и нет внешней доверенной точки.

## Воспроизвести

```sh
cd /Volumes/Kingston/Wiki_Arch
python3 Language/rattle/.workflow/rattle-architecture/index_code.py
python3 Language/rattle/.workflow/rattle-architecture/build_index.py
python3 Language/rattle/.workflow/rattle-architecture/validate_kb.py \
  --check-manifest \
  --mmdc /opt/homebrew/bin/mmdc \
  --chrome "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PYTHONPATH=.tmp/rattle-ast/pylib python3 \
  Language/rattle/.workflow/rattle-architecture/index_ast.py
PYTHONPATH=.tmp/rattle-ast/pylib python3 \
  Language/rattle/.workflow/rattle-architecture/index_deep.py
PYTHONPATH=.tmp/rattle-ast/pylib python3 \
  Language/rattle/.workflow/rattle-architecture/index_graph.py
```

AST-парсеры собираются один раз командой
`sh Language/rattle/.workflow/rattle-architecture/build_ast_env.sh` (pip и
npm; временное дерево `.tmp/rattle-ast`).

Первый запуск перезапишет индексы и манифест; он рассчитан на неизменный
снимок. Для обновления снимка меняйте `--source` и фиксируйте новую
`version` заметок — не подменяйте историю молча. См. [[Open Questions and Limits]]
и [[Second Pass Review]].

## Связи

- [[Home]] · [[Code Index]] · [[Karpathy LLM Wiki Interpretation]]
- [[Open Questions and Limits]] · [[Trusted Base and Threat Model]]
