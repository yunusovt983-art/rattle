---
title: "AGENTS"
aliases:
  - "Rattle vault contract"
tags:
  - rattle
  - meta
type: meta
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "Контракт Language/rattle для ИИ-агента: как читать, писать, обновлять и проверять эту Obsidian-вики."
---

# AGENTS

> **TL;DR.** Это LLM-вики по снимку Rattle:  
> [[Home]] → [[index]] → заметка → `[source:путь::Символ]`. Исходники в
> `reference_Language/rattle-main` только читаются. Все числа — из
> `.workflow/rattle-architecture/*.json`, а не из памяти. Новые
> диаграммы — Mermaid с четырёхчастным объяснением; новая заметка — в
> `note-plan.md`, `Home` и `Log`.

## Что лежит здесь

| Путь | Содержимое |
|---|---|
| `Architecture/` | 12 заметок: обзор, pipeline, контракты, backend, MIR, bootstrap, TCB, AnTT, x86, build, LSP |
| `Deep Dives/` | 14 заметок: инкрементальные запросы, exprc, frontend, proof generation, кодоген, AnTT kernel, кеш/потоки, x86 runner, x86 examples, три AST-вертикали, borrow checking и effects/totality |
| `Concepts/` | 4 заметки: MIR, Contract and Triple, Backend Refinement, Trusted Base |
| `Indexes/` | 10 индексов: Code Index, Subsystem Map, module/crate/logic/test maps, AST Index, AST Deep Index, Rattle Function Index, AST Graph Index |
| `Research/` | 9 заметок: метод, LLM Wiki, границы, пресса/парсер, аудит источников, второй проход, перенос в Noema, deeper pass review, function span correction |
| `index.md` | генерируется `build_index.py`; не править руками |
| `.workflow/rattle-architecture/` | скрипты, JSON, manifest, отчёт, план заметок |

## Как читать

1. [[Home]] — маршрут и все ссылки.
2. [[Rattle HLD]] — 12 решений и форма системы.
3. [[Compilation Pipeline]] → [[Contracts and Proof Architecture]] →
   [[Verified Backend and Refinement]].
4. При необходимости: [[Code Index]], [[Rattle Module Map]],
   [[AnTT Crate Map]], [[Method and Evidence]]; для формы AST —
   [[AST Index]] → [[AST Deep Index]]; для навигации —
   [[LSP and Code Navigation]].
5. Для проверки утверждения идите по `[source:...]` в исходник. Если
   цитата устарела — это дефект вики.

## Контракт заметки

- **Frontmatter** обязателен: `title`, `aliases`, `tags`, `type`, `source`,
  `version`, `created`, `summary`. `title` совпадает с именем файла и
  текстом wikilink. Пробелы в именах, не подчёркивания.
- **Типы** — `MOC|overview|architecture|deepdive|concept|index|meta|research`.
- **Ссылки** — только на существующие стемы; внутри этого vault имена
  уникальны. После переименования файла исправить все `[[...]]`.
- **Mermaid** — в fenced-блоке с меткой `mermaid`. В `flowchart` подписи
  узлов — в двойных кавычках; переносы — `\n`; рёбра — `|"..."|`.
  В `sequenceDiagram` не использовать `ACTOR`/`LOOP` как ID участника.
  Каждая схема рендерится `mmdc`; ошибка = дефект заметки.
- **Под каждой диаграммой сразу** — blockquote из четырёх частей:
  **Что происходит** → **Почему так** → **Аналогия** → **Привязка к
  коду**; не меньше 400 букв. «Почему так» объясняет причину, а не
  пересказывает схему. «Аналогия» не должна повторять соседние.
- **Провенанс** — `[source:rattle/...::Symbol]` без backticks вокруг
  citations; символ должен буквально присутствовать в файле. Для чисел
  ссылайтесь на `.workflow/rattle-architecture/*.json` и
  [[Code Index]].
- **Язык** — русский; имена типов, функций, файлов — в оригинале.
  Утверждения об отсутствии доказываются grep-ом, а не догадкой.
- **Интерпретация** помечается как интерпретация. DDD-линзы здесь нет
  намеренно; не добавляйте её без прямого запроса.

## Как обновлять

```sh
cd /Volumes/Kingston/Wiki_Arch
python3 Language/rattle/.workflow/rattle-architecture/index_code.py
python3 Language/rattle/.workflow/rattle-architecture/build_index.py
python3 Language/rattle/.workflow/rattle-architecture/validate_kb.py \
  --check-manifest \
  --mmdc /opt/homebrew/bin/mmdc \
  --chrome "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
```

- **AST-слой (отдельная зависимость):** один раз
  `sh Language/rattle/.workflow/rattle-architecture/build_ast_env.sh`, затем
  `PYTHONPATH=.tmp/rattle-ast/pylib python3
  Language/rattle/.workflow/rattle-architecture/index_ast.py`.
  Он даёт `ast-index.json` / `ast-deep.json`; `build_index.py` его не
  запускает.
- **Глубокий слой:** после `index_ast.py` запустить
  `PYTHONPATH=.tmp/rattle-ast/pylib python3
  Language/rattle/.workflow/rattle-architecture/index_deep.py`.
  Он даёт `deep-index.json` и `deep-functions.json` (границы `.rt`-функций,
  размеры, плотность contract-слов). Важно: после `fn` сначала идут
  блоки `requires`/`ensures`; скрипт обязан их пропускать, а не считать
  первым телом. См. [[Rattle Function Index]], [[Function Span Correction]]
  и [[Deeper Pass Review]].
- **Графовый AST-слой:** после `index_ast.py` запустить
  `PYTHONPATH=.tmp/rattle-ast/pylib python3
  Language/rattle/.workflow/rattle-architecture/index_graph.py`.
  Он даёт `ast-graph-index.json`: call-name census Rust-хоста AnTT и
  `impl`-топологию. Это не resolve-граф: совпадение имени не является
  ребром. См. [[AST Graph Index]].

- **Не редактируйте исходники в `reference_Language/rattle-main`.** Снимок
  неизменяем; для нового снимка меняйте `source`/`version` во всех
  заметках и пересчитывайте индексы.
- **Сначала индекс, потом текст.** Новое число — сначала в `code-index.json`
  (или явный расчёт в скрипте), затем в заметке.
- **Новая заметка:** добавьте стем в
  `.workflow/rattle-architecture/note-plan.md`, ссылку в [[Home]],
  затем `build_index.py`. `validate_kb.py` должен дать 0 ошибок.
- **Журнал:** только дописывать в конец [[Log]] строкой
  `## [YYYY-MM-DD] тип | объект`.
- **Не удаляйте** историю и старые выводы молча; если вывод исправлен,
  добавьте запись в [[Second Pass Review]].

## Инварианты

1. `validate_kb.py --check-manifest` проходит без ошибок.
2. Каждый `[source:...]` указывает на существующий файл и буквальный
   символ; каждая Mermaid-диаграмма имеет все четыре части Фейнмана и
   успешно рендерится.
3. Все wikilinks разрешаются; число диаграмм и цитат совпадает с
   `note-stats.json`.
4. Факты отделены от интерпретации; обещания README не выдаются за
   проверенный результат.
5. `Mathlib`, `third_party`, `fixtures` и `generated` не считаются
   собственным кодом ядра без оговорки.

## Связи

- [[Home]] · [[index]] · [[Log]] · [[Method and Evidence]]
- [[Open Questions and Limits]] · [[Second Pass Review]]
- Внешние скиллы: `skills/rattle` — архитектурный навигатор по коду;
  `skills/rattle-wiki` — обслуживание этой вики; `skills/wiki-arch` — общая
  методология. Для написания кода — skills в самом снимке.
