---
name: rattle-wiki
description: "Используй при поддержке и расширении вики Rattle в /Volumes/Kingston/Wiki_Arch/Language/rattle — 49 содержательных заметок, 50 Mermaid, 266 цитат, 59 147-записный манифест: добавление заметок, ingest нового снимка, query по вики, lint (frontmatter, wikilinks, source-цитаты, Фейнман-контракт, mmdc), перегенерация index.md / code-index.json / module-index.json / crate-index.json / test-index.json и проверка SHA-256. Публичный сайт RATTLE ARCH (rattle_arch): категории, статические заметки, SEO-слой."
---

# rattle-wiki — обслуживание «второго мозга» Rattle

Вики `/Volumes/Kingston/Wiki_Arch/Language/rattle` построена по **LLM Wiki**
(А. Карпати): неизменяемый снимок → машинный индекс → связанные заметки с
Mermaid и Фейнманом → MOC/лог → повторная проверка.

> **Не путать.** `rattle` — архитектурный навигатор по коду; этот скилл —
> поддержка вики; `wiki-arch` — общая методология. Исходники в
> `reference_Language/rattle-main` **read-only**.

## Сейчас в базе

- **53 Markdown-файла** вики: 49 содержательных заметок + `Home`, `AGENTS`,
  `Log`, `index`. Ещё `note-plan.md` лежит в `.workflow/` и не считается
  заметкой.
- **50 Mermaid**, **266 source-цитат**, **609 wikilink-вхождений** по всем 53
  файлам. На 49 содержательных заметок приходятся **441** wikilink и
  **30 789** слов (`note-stats.json`).
- **0 ошибок / 0 предупреждений**; **50/50** диаграмм рендерятся `mmdc`;
  **59 147/59 147** SHA-256 совпали с `source-manifest.sha256`.
- Состав: Architecture — 12, Deep Dives — 14, Concepts — 4, Indexes — 10,
  Research — 9.
- Снимок: 59 147 записей (57 870 файлов + 1 277 symlink), 684,9 МБ,
  13 218 788 текстовых строк; `.git` нет.

Числа — из `note-stats.json` и `validation-report.json`; после изменений
пересчитывать, не копировать из этого абзаца на память.

## Публичный сайт RATTLE ARCH

- Live: <https://yunusovt983-art.github.io/rattle_arch/> · repo:
  `yunusovt983-art/rattle_arch` · локальная рабочая копия:
  `Language/rattle_arch_site/` (отдельный git-репозиторий; перед правкой — `git fetch`).
- 61 HTML-файл: 59 канонических (5 основных, 5 категорий, 49 заметок) в
  `sitemap.xml`, плюс `note.html` и `404.html` с `noindex`. У 60 страниц
  один JSON-LD `@graph`; у 49 заметок — статические `note-<slug>.html`.
- Категории: `categories/architecture/`, `deep-dives/`, `concepts/`,
  `indexes/`, `research/`; хаб — `atlas.html#categories`.
- Сборка: `python3 Language/rattle_arch_site/build_site.py` (источник —
  эта вики). `build_site.py` — источник правды для SEO: `page_head`,
  `jsonld_graph`, `item_list_node`, `write_sitemap`, content-hash `vurl`.
  Не правь сгенерированные HTML руками: шаблоны в `src/`, CSS/JS в
  `assets/`, светлая тема — `assets/theme-light.css`.
- После изменений вики пересобери сайт; проверь `sitemap.xml`, JSON-LD,
  внутренние ссылки и что старые `note.html?id=` остаются `noindex`.
  SEO-стандарт — скилл `harness3d-seo`.

## Слои и каталог

| Слой | Где | Правило |
|---|---|---|
| Raw | `/Volumes/Kingston/Wiki_Arch/reference_Language/rattle-main/` | read-only, не редактировать |
| Wiki | `/Volumes/Kingston/Wiki_Arch/Language/rattle/` | Markdown, который пишет LLM |
| Schema | `AGENTS.md`, `.workflow/rattle-architecture/` | контракт, скрипты, индексы |
| Central pointers | `Wiki/README.md`, корневой `README.md`, таблица скиллов | ссылка и регистрация |

```
Language/rattle/
├── Home.md                 # MOC; 49 содержательных заметок, маршруты чтения
├── AGENTS.md               # контракт для следующего агента
├── index.md                # генерируется build_index.py
├── Log.md                  # append-only хронология
├── Architecture/           # 12
├── Deep Dives/             # 14
├── Concepts/               # 4
├── Indexes/                # 10 (Code Index, Subsystem Map, …, Rattle Function Index, AST Graph Index)
├── Research/               # 9 (Method, Karpathy, Limits, Press/Parser, Source Audit, Second Pass, Deeper Pass, TurboTensor, Function Span Correction)
└── .workflow/rattle-architecture/
    ├── index_code.py             # снимок → code/module/crate/test JSON + manifest
    ├── index_ast.py              # .antt/.rs tree-sitter + .rt token scan → ast-index.json / ast-deep.json
    ├── index_deep.py             # .rt function spans → deep-functions.json / deep-index.json
    ├── index_graph.py            # AnTT Rust call-name census + impl topology → ast-graph-index.json
    ├── build_ast_env.sh          # временные AST-парсеры в .tmp/rattle-ast (pip+npm)
    ├── build_index.py            # заметки → index.md + note-stats.json
    ├── validate_kb.py            # frontmatter, links, citations, Feynman, mmdc, manifest
    ├── note-plan.md              # канон стемов
    ├── code-index.json           # 59 147 записей, корзины, расширения, компоненты
    ├── module-index.json         # компилятор, logic, library, backend, x86 Lean
    ├── crate-index.json          # 26 Cargo-пакетов, 52 внутренних ребра
    ├── test-index.json           # поверхностные числа тестов (не результаты)
    ├── snapshot.json             # компактная сводка
    ├── ast-index.json            # AST-сводка: .antt 112,5 млн узлов, .rs 15,3 млн, .rt токены
    ├── ast-deep.json             # per-file AST-строки (11 МБ)
    ├── deep-index.json           # 76 426 тел функций: размеры, топы, contract_by_group
    ├── deep-functions.json       # 76 426 записей: path, lines, body_tokens, requires/ensures
    ├── ast-graph-index.json      # 563 671 call_expression, name matches, impl owner spread
    ├── source-manifest.sha256    # 59 147 строк (~7,7 МБ)
    ├── note-stats.json           # слова/диаграммы/цитаты/ссылки по 49 заметкам
    └── validation-report.json    # результат последнего validate_kb.py
```

## Глубокий `.rt`-слой (2026-12-23)

- `index_deep.py` берёт `.rt`-токены из `index_ast.py`, пропускает
  сбалансированные блоки после `requires` / `ensures` и берёт первое
  оставшееся `{` на нулевой глубине за начало тела; `;` означает
  объявление без тела. Выходы: `deep-functions.json` (76 426 записей:
  path, name, line/end_line, lines, body_tokens, pub, kind, requires,
  ensures, ghost) и `deep-index.json`. **Не** останавливаться на первом
  `{`: это может быть контрактный блок (см. [[Function Span Correction]];
  первый наивный проход давал 76 895 и медиану 3).
- **78 915 `fn`-токенов ≠ 76 426 тел:** 2 488 объявлений без тела; один
  намеренно незакрытый тест `rattle/tests/errors/syntax.rt::unclosed`
  лежит в `unmatched`.
- Медиана 9 строк; 31,85 % тел ≤5 строк; 76 тел ≥100 строк; production
  51 012, test 19 259, third_party 5 554, example 601. Топ production по
  строкам: `op` 282, `render` 236, `pair` 210, `whole` 208, `go_on` 192,
  `layer_theorem` 184.
- `contract_by_group` — частотность слов `requires`/`ensures` по файлам,
  **не proof obligations**; 69 162 из 71 055 таких слов лежат внутри
  распознанных тел. Метрика — карта плотности текста, не сила доказательства.
- После правки `index_ast.py`:
  `PYTHONPATH=.tmp/rattle-ast/pylib python3 $W/index_ast.py`, затем
  `index_deep.py`, затем `index_graph.py`, затем `build_index.py`.
  `ast-deep.json` (строки AST по файлам) и `deep-index.json` (тела функций) —
  разные слои; `deep-index` не call graph и не type-aware.

## Графовый AST-слой (2026-12-23)

- `index_graph.py` парсит Rust-хост AnTT (1 604 `.rs`) и пишет
  `ast-graph-index.json`: 44 620 `function_item`, 563 671 `call_expression`,
  формы вызова, совпадения по имени, 3 702 `impl_item` и файловая
  экспозиция inherent-контекстов.
- Ключевой факт: 79,5 % call-сайтов имеют имя, встречающееся среди
  локальных функций, но только **10,1 %** — единственное определение;
  3 750 имён имеют несколько определений (`new` — 337). 10,1 % — не граф:
  `is_none` (2 382 сайта) «уникален» по имени, но это в основном
  `Option::is_none`, а не kernel-функция.
- **Никогда не называть это call graph.** Это census имён и форм;
  type/namespace/trait-resolution не выполняется. См. [[AST Graph Index]].
- `index_graph.py` использует `ia.RUST_PARSER` и тот же `PYTHONPATH`.
  После перезапуска `index_ast.py` перезапускай и `index_deep.py`, и
  `index_graph.py`, затем `build_index.py`.

## Когда использовать

- Добавить, переписать, связать или проверить заметку о Rattle.
- Обновить числа после правки `index_code.py` или нового снимка.
- Исправить broken wikilink, неверную citation, Feynman-блок, Mermaid.
- Ответить на вопрос по вики, а не пересказывать сырой README.
- Проверить LSP-навигацию по Rattle: `Architecture/LSP and Code Navigation.md`; `antt lsp` уже есть для `.antt`, `rattle lsp` — проект.
- Перегенерировать `index.md`, индексы и манифест; проверить, что числа не
  разъехались; найти, где лежит утверждение о коде.

Не использовать для: написания кода Rattle (см. `rattle` и skills в снимке),
изменения исходников, замены общего `wiki-arch`.

## Команды (из корня Wiki_Arch)

```sh
cd /Volumes/Kingston/Wiki_Arch
W=Language/rattle/.workflow/rattle-architecture

python3 $W/index_code.py       # снимок → JSON, test-index, snapshot, manifest
# .antt/.rs/.rt AST; для .rt-тел функций из index_ast.py (PYTHONPATH из .tmp/rattle-ast)
PYTHONPATH=.tmp/rattle-ast/pylib python3 $W/index_ast.py
PYTHONPATH=.tmp/rattle-ast/pylib python3 $W/index_deep.py
PYTHONPATH=.tmp/rattle-ast/pylib python3 $W/index_graph.py
python3 $W/build_index.py      # 49 заметок → index.md + note-stats.json
python3 $W/validate_kb.py \
  --check-manifest \
  --mmdc /opt/homebrew/bin/mmdc \
  --chrome "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
```

- `index_code.py` принимает один позиционный аргумент `source` (по умолчанию
  `reference_Language/rattle-main`); он **перезаписывает** все JSON и
  `source-manifest.sha256`. Запускать только на неизменённом снимке или
  осознанной новой версии.
- `index_ast.py` и `index_deep.py` требуют `PYTHONPATH=.tmp/rattle-ast/pylib`
  (после `build_ast_env.sh`); `index_deep.py` импортирует `rattle_tokens` из
  `index_ast.py`. После перезапуска `index_ast.py` всегда перезапускай
  `index_deep.py`, иначе тела функций и токены разойдутся.
- `index_graph.py` требует только `.tmp/rattle-ast/pylib` (tree-sitter-rust) и
  пишет `ast-graph-index.json`; он не читает Rattle-грамматику. Его имя и
  `impl`-числа не являются semantic call graph.
- `validate_kb.py` без `--mmdc` не рендерит (и перезаписывает
  `validation-report.json` с `"attempted": false`). Перед финалом нужен
  **полный** прогон с `--check-manifest` и `--mmdc`; он занимает ~35–45 сек.
- `validate_kb.py` сам создаёт временный Puppeteer-конфиг с Chrome и
  `--no-sandbox`; отдельный `render_diagrams.py` в этой вики не нужен.
- Не запускать `index_code.py` без причины: меняется `generated_at_utc`, и
  скилл/лог могут разойтись с числами.

## Контракт заметки

- **Frontmatter:** `title`, `aliases`, `tags`, `type`, `source`,
  `version: "research preview (snapshot 2026-12-17)"`, `created`, `summary`.
  `title` = стему файла (и тексту wikilink). `type` ∈
  `MOC|overview|architecture|deepdive|concept|index|meta|research`.
- **Стемы уникальны в вики**; wikilinks только на существующие стемы или
  `[[Note|алиас]]`/`[[Note#раздел]]`.
- **Сразу после каждого Mermaid-блока** — blockquote из четырёх частей:
  **Что происходит** → **Почему так** → **Аналогия** → **Привязка к коду**.
  Валидатор нормализует переносы и требует ≥400 букв и все четыре подписи.
- Mermaid: `flowchart` — метки в кавычках, переносы `\n`, рёбра `|"..."|`;
  в `sequenceDiagram` не использовать `ACTOR`/`LOOP` как ID. Кавычки в
  метках `sequenceDiagram` и `stateDiagram-v2` — известная ловушка: они
  печатаются буквально.
- **Citation:** plain-текст `[source:путь::Символ]`; путь от корня снимка
  (`rattle/…`, `antt/…`, `x86-model/…`, `README.md`), символ должен
  буквально присутствовать в файле. **В inline-коде цитата не считается** —
  валидатор вырезает backticks. Для числа ссылайтесь на
  `.workflow/.../code-index.json` и заметку, а не на память.
- **Каждая новая/изменённая заметка** — в `note-plan.md`, ссылка в `Home.md`
  (по разделу), при необходимости обратные ссылки; в конце — запись в
  `Log.md` (append-only, `## [YYYY-MM-DD] тип | объект`).

## Рабочие циклы

### Добавить заметку

1. Выбери стем (пробелы, не `_`), добавь его в
   `.workflow/rattle-architecture/note-plan.md`.
2. Создай файл с frontmatter и содержанием; проверь claims по исходнику,
   а числа — по JSON.
3. Добавь ссылки в `Home.md` и минимум в одну соседнюю заметку.
4. `python3 $W/build_index.py` → `index.md` и `note-stats.json`.
5. Полный `validate_kb.py --check-manifest --mmdc …`; **0 ошибок**.
6. Допиши запись в `Log.md`; после правки счётчиков перепроверь
   `skills/rattle/SKILL.md`, `skills/rattle-wiki/SKILL.md` и таблицы README.
7. Если менялся AST/.rt-слой: `build_ast_env.sh` → `index_ast.py` →
   `index_deep.py` и `index_graph.py` (все с `PYTHONPATH=.tmp/rattle-ast/pylib`)
   → заново `build_index.py`. `deep-index.json`/`deep-functions.json` и
   `ast-graph-index.json` — часть артефактов, их нельзя оставлять от старого
   `index_ast.py`; `index_deep.py` обязан пропускать `requires`/`ensures`-блоки.

### Обновить снимок

1. Положи новый снимок рядом; не меняй старый.
2. Проверь `--source`: `index_code.py` по умолчанию смотрит на
   `reference_Language/rattle-main`; для нового пути нужен аргумент.
3. Прогони `index_code.py`; **посмотри** `snapshot.json` и diff чисел.
4. Обнови `version`/`source` в затронутых заметках; не переписывай историю
   молча — новый раздел в `Log.md`.
5. `build_index.py` → полный `validate_kb.py`.
6. Синхронизируй `skills/rattle` и `skills/rattle-wiki` (счётчики в
   `description` и теле) и `skills/wiki-arch`.
7. Если менялись заметки или числа — пересобери публичный сайт
   `Language/rattle_arch_site` (`python3 .../build_site.py`) и проверь
   инварианты из раздела «Публичный сайт RATTLE ARCH».

### Ответить на вопрос

Сначала `Home.md` → нужный раздел → `index.md` → заметка → citation →
исходник. Для чисел открой JSON или `Code Index.md`. Если ответ рождает
новую устойчивую заметку — добавь её по циклу выше; не вставляй длинное
исследование в чат без сохранения.

## Ловушки и известные расхождения

| Ловушка | Как правильно |
|---|---|
| `docs/overview.md` AnTT: 2 423 accept / 1 928 reject | регулярный счёт `-- expect:` даёт **2 406 / 1 927**; в `Test Map` зафиксировано измеренное и отдельно docs |
| `BUILD.bazel` = 2 047 | считает `Path.name == "BUILD.bazel"`; `bazel/antt.BUILD.bazel` — **не** BUILD-файл → **2 046** |
| `x86-examples` = 0 строк | фактически **889** текстовых строк (в основном скрипты/README) |
| citation в backticks | не считается; пиши `[source:…::…]` plain-текстом |
| перенос заголовка Фейнмана | валидатор нормализует whitespace; всё равно пиши «Привязка к коду» одной фразой |
| `note-stats`: 266 цитат / 441 wikilink | это только 49 содержательных заметок; `validate_kb` по всем 53 даёт 609 wikilink-вхождений (корневые заметки добавляют вхождения) |
| `78 915 fn` = 76 426 функций | нет: 2 488 объявлений без тела и один `unmatched`; см. `deep-index.json` и [[Function Span Correction]] |
| `contract_by_group` = proof obligations | нет: частотность слов `requires`/`ensures`; 69 162 из 71 055 лежат в span-функциях; не метрика доказанной силы |
| `call_expression` = граф вызовов | нет: 563 671 узлов; только 10,1 % имён однозначны, `is_none`/`zip` — контрпримеры; см. [[AST Graph Index]] |
| старые `.rt` 9 863 087 / 78 903 | устарели: escape-aware scanner даёт **9 879 742** токена и **78 915** `fn`; не возвращать старые числа |
| `antt lsp` = Rattle LSP | нет: `antt lsp` обслуживает `.antt`/`.core.antt`; для `.rt` сервера нет — только архитектурный проект `rattle lsp` |
| `code_lines` = LOC ядра | нет: включает mathlib, fixtures, proofs, tests, third_party и `.bazel` |
| «Rattle verified» | только при корректной TCB; stack/heap exhaustion допускается; time/memory/side channels вне claim |
| `antt check --no-cache` | кеш — TCB; per-definition verdict cache в снимке **не построен**, реален кеш групп объявлений |
| нет `.git` | точный коммит неизвестен; датировка по mtime — 2026-12-17 |

## Связи

- `rattle` — архитектурная навигация по коду.
- `wiki-arch` — общая методология «второго мозга».
- `harness3d-seo` — стандарт SEO-слоя; там же эталон RATTLE ARCH.
- Исходные skills самого снимка (для написания `.rt`/`.antt`):
  `reference_Language/rattle-main/skills/rattle/SKILL.md`,
  `reference_Language/rattle-main/skills/antt/SKILL.md`.
- Центральные указатели: `Wiki/README.md` (строка Rattle), `README.md`
  (проект и таблица скиллов).
