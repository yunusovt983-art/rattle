---
title: "LSP and Code Navigation"
aliases:
  - "Rattle LSP"
  - "LSP navigation"
tags:
  - rattle
  - architecture
  - lsp
type: architecture
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "Навигация по Rattle через LSP: готовый antt lsp для .antt, его FrontEnd-шов, чего не хватает для rattle lsp, и проект на query-движке Session."
---

# LSP and Code Navigation

> **TL;DR.** Для **AnTT** сервер уже есть: `antt lsp --stdio` даёт
> диагностику, semantic tokens, hover, go-to-definition и форматирование.
> Для **Rattle `.rt`** сервера нет. Архитектурно следующий шаг —
> `rattle_ide::Analysis` поверх `compiler::driver::Session`: query-движок
> уже умеет инкрементально пересчитывать MIR, но для навигации нужны
> отдельные таблицы «участок текста → определение/тип». Протокол должен
> остаться тонким адаптером вне доверенной базы; начинать разумно с
> `rattle info FILE:LINE:COL --json`, диагностики, `documentSymbol` и
> `definition`, затем references/hover/semantic tokens.

## Что уже работает: `antt lsp`

`antt lsp` — реальный LSP-сервер в бинарнике `antt`, по stdio, для обоих
форматов AnTT — `.antt` и `.core.antt`. Он умеет:

- full-text document sync, `didOpen`/`didChange`/`didSave`;
- публиковать диагностику при открытии, изменении и перезагрузке;
- **semantic tokens** (full), **hover**, **go-to-definition**, форматирование
  всего документа (`textDocument/formatting`).

Его capabilities прямо перечисляют эти провайдеры; `references`,
`documentSymbol`, `workspace/symbol`, `rename` и code actions в снимке
**не** заявлены. Это важно для ожиданий: «LSP» здесь пока означает
диагностику + переход к определению + подсветку + hover + форматирование,
а не полноценную IDE-платформу.

Устроен он по полезному шву: `antt-lsp` знает JSON-RPC, документы,
UTF-16-позиции и токены, но **ничего не знает о языке** — ответы берут у
`antt_ide::FrontEnd`. Тот возвращает `Analysis`: диагностику со span'ами,
токены, `definition(offset) -> Vec<DefSite>`, `hover(offset)`, другие
места файла и `changed_files`. Это «одна серверная дверь, два frontend'а»:
поверхностный `.antt` и core-формат. Подключение Rattle-сервера разумно
повторить архитектурно: протокол — отдельно, знание о `.rt` — отдельно.

```text
editor ──LSP──▶ antt lsp ──▶ antt_ide::FrontEnd ──▶ antt-elab / antt-text
```

Команда для редактора — `antt lsp --stdio`; Rattle-сервера с такой
командой в снимке нет. `antt lsp` умеет читать AnTT-контракты и
доказательства из `specs/` и `proofs/`, поэтому им уже можно
навигировать по `.antt`-части Rattle, но не по `.rt`-коду.

## Что уже есть в компиляторе Rattle

Rattle не нужно начинать с пустого места. `compiler/driver` — это не
набор отдельных проходов, а **query engine** по ключам `Key → Value`:
`Text(ItemId)`, `Mir(ItemId)`, `Mentions(ItemId)`, `Code(ItemId)`,
`Layout(ItemId)`, `Header(ItemId)`. После правки спрашивание выхода снова
перезапускает только те запросы, которые задела правка. Это ровно та
модель, на которую может опираться долгоживущий сервер.

Что уже может дать LSP-адаптеру:

| Нужно LSP | Что есть в Rattle-компиляторе | Чего не хватает |
|---|---|---|
| Источник документа | `files::Files`; in-memory `Memory`; `Session::load(files, root, &pool)` | Оверлей «несохранённый буфер поверх диска»; текущий `Memory` — самостоятельная файловая система. |
| `publishDiagnostics` | `Session::check` → `Result<Vec<Arc<Unit>>, Vec<Diagnostic>>`; у `Diagnostic` есть `span()`, `name()`, `imports()`, `in_macros()` | Преобразование `Error` в короткий `kind`/`message`; `relatedInformation` сейчас представлена не целиком. |
| `textDocument/documentSymbol` | `Session::items_in(file)` → `(ItemId, KeptItem)`; `KeptItem -> Item` (`span`, `kind`); `Session::written(id)` | Дедупликация inherited methods; иерархия вложенных пунктов; имена по kind. |
| `textDocument/definition` | Резолвер знает `ItemId` имён; `Session::items()`; `Resolved.locations` даёт места объявлений | **Нет готовой таблицы `offset → ItemId` для каждого использования имени.** Её надо записывать в ходе резолва. |
| `textDocument/hover` | Типы есть во время typeck/elaborate; `Session::try_typed_bodies(id)` умеет перечекнуть одно объявление | Сборка **не хранит** typed body; нужен отдельный анализ-след типов. |
| `textDocument/references` | `Key::Mentions(ItemId)` возвращает `Vec<ItemId>` — внешние зависимости MIR-батча | Это **не** обращения в тексте: нет span'ов и обратного индекса. |
| Инкрементальность | `Session` + `Key`; `Session::is_edited()`, `executed()` | Сервер должен держать `Session` живым, а не перезапускать компилятор на каждый запрос. |
| Позиции | все `Span` — байтовые в UTF-8 | Конвертер LSP UTF-16 ↔ байты; `antt-lsp::LineIndex` — хороший образец. |

`Key::Mentions` особенно важно не принять за «references»: это
зависимости **MIR**, а не позиции употреблений имён в исходнике. Для
`textDocument/references` нужен отдельный reverse index — таблица
«объявление → участки текста, где его назвали».

## Предлагаемый контур `rattle lsp`

```mermaid
flowchart TB
  subgraph NOW["сейчас: AnTT"]
    ANE["editor"] --> ALS["antt lsp --stdio"]
    ALS --> AI["antt_ide::FrontEnd"]
    AI --> AE["antt-elab / antt-text"]
  end
  subgraph PLAN["проект: Rattle .rt"]
    RE["editor"] --> RLS["rattle lsp --stdio"]
    RLS --> PR["protocol: JSON-RPC · документы · UTF-16 ↔ байты"]
    PR --> RI["rattle_ide::Analysis"]
    RI --> RS["driver::Session"]
    RS --> RQ["query engine: Key → Value"]
    RI --> RT["resolution trace + types\n(добавить)"]
    RT --> RS
    RS --> RD["Diagnostic { span, error }"]
    RS --> IT["items_in / written / syntax views"]
  end
```

> **Объяснение по Фейнману.**
> **Что происходит.** Редактор говорит с сервером на LSP: присылает текст,
> позицию курсора, запросы `definition`, `hover`, `documentSymbol`,
> `semanticTokens`. Протокольный слой превращает UTF-16-позицию в байтовый
> `Span`, а `rattle_ide::Analysis`, поверх живого `Session`, отвечает:
> «вот диагностика», «имя в этом span'е ведёт к этому `ItemId`», «вот тип
> выражения», «вот символы файла». Компиляторный query-движок при этом
> пересчитывает только затронутые `Key`, а не весь crate. **Почему так.**
> Компилятор уже хранит форму исходника, `ItemId`, MIR и диагностику с
> байтовыми span'ами, но он оптимизирован под выход сборки: он не держит
> готовую карту «место употребления → объявление» и typed body каждого
> выражения. Добавить такую карту как opt-in слой дешевле и честнее, чем
> переизобретать компилятор в редакторе; сам LSP при этом не должен
> становиться частью доказательства. **Аналогия.** Это навигатор по
> библиотеке: каталог и указатели этажей не входят в текст доказательства,
> но без них огромный фонд Proof'ов не отыскать. **Привязка к коду.**
> Протокольный шов AnTT —
> [source:antt/crates/antt-lsp/src/lib.rs::What it serves];
> интерфейс анализа —
> [source:antt/crates/antt-ide/src/lib.rs::pub trait FrontEnd];
> query-ключи —
> [source:rattle/compiler/driver/src/query.rt::pub enum Key];
> диагностика —
> [source:rattle/compiler/driver/src/error.rt::pub struct Diagnostic];
> символовый перечень —
> [source:rattle/compiler/driver/src/inspect.rt::pub fn items_in].
> Инкрементальный контракт: `After an edit, asking for an output again
> reruns only the queries that the edit reaches`
> (rattle/compiler/driver/src/lib.rt). `antt lsp` не обязательно
> переиспользовать как Rust-код; важен сам шов, потому что `.rt`-анализ
> позволяет отвечать на те же вопросы про `ItemId`, типы и контракты.

## Три фазы внедрения

### Фаза 1 — headless-запрос и базовая навигация

Добавить `rattle info FILE:LINE:COL --json` (аналог `antt info`), который
отвечает из того же анализа, что будет использоваться сервером. Это даёт
дешёвые CLI-тесты, пригодные JSON-фикстуры и воспроизводимые баги.

Затем — `rattle lsp --stdio` с full-sync, `publishDiagnostics`,
`documentSymbol` и `definition`:

- документ открывается из оверлея: `Files` читает несохранённый буфер,
  остальное — с диска;
- `Session::load` обновляет модуль, `Session::check` даёт `Diagnostic` с
  байтовым `span`; сервер конвертирует его в UTF-16 range;
- `definition` отвечает по **новой** таблице `span → Vec<ItemId>`,
  записываемой при резолве. У имени может быть несколько кандидатов —
  как у перегруженных конструкторов в AnTT; лучше вернуть все, а не
  выбрать один молча;
- `documentSymbol` строится из `items_in(file)` и `KeptItem -> Item`
  (`span`, `kind`), без обещания полной иерархии; inherited methods
  надо отфильтровать.

### Фаза 2 — hover и references

- `hover`: сохранить в готовом виде только то, что дешево: сигнатуру
  объявления, тип выражения в позиции, при необходимости — раскрытый
  контракт. Для выражений нужен отдельный `try_typed_bodies`-подобный
  запрос одного объявления (текущая сборка не хранит typed bodies).
- `references`: построить обратный индекс по уже записанной таблице
  употреблений; произвольные вычисляемые имена/макросы должны вести к
  ближайшему явному месту.
- `semanticTokens`: нужна классификация токенов из синтаксиса + таблицы
  резолва. Это не делается из одного `Key::Mentions`.

### Фаза 3 — расширение поверхности

`workspace/symbol` по индексу `items()` всех модулей, rename и
code actions (например, вставка `use` по `Diagnostic::imports()`),
затем `callHierarchy`. До появления стабильной таблицы
defined/referenced/resharper-подобные операции лучше не обещать.

## Инженерные ограничения, которые надо заложить сразу

- **UTF-16.** Все внутренние `Span` — байты UTF-8. Нужен конвертер
  позиций (LSP `positionEncoding: utf-16`), с тестами на Unicode,
  включая символы вне BMP и границы строк.
- **Полный и частичный sync.** Существующий `antt lsp` передаёт весь
  текст документа; для первого `rattle lsp` это проще и безопаснее.
  Отдельный `contentChanges` с диапазонами — следующая оптимизация,
  но только после тестов на границы изменения.
- **Живой `Session`.** Один `Session` на crate (или проект) и явный
  инвалидатор при изменении импортов; иначе LSP будет платить полный
  `load` / `check` на каждое нажатие. `Session::is_edited()` помогает
  решить, надо ли что-то пересчитывать.
- **Ошибки не убивают сессию.** В `antt-lsp` паника в frontend ловится
  в `catch_unwind` и превращается в диагностику/`InternalError`; для
  Rattle-сервера нужна такая же граница. Иначе парсер-баг уронит
  редактор.
- **Ограничения и отмена.** `antt-lsp` в снимке однопоточный, анализ
  inline и отвечает по очереди; `$/cancelRequest` им не обрабатывается.
  Это приемлемо для MVP, но для больших `.rt` нужны таймауты, отмена и
  лимиты памяти — как у `antt lsp`.
- **Доверие.** LSP — сервис навигации, а не проверяльщик теорем. Его
  ошибка не должна влиять на вердикт `rattle check` и на проверку
  proof terms; серверный кеш и документы не входят в TCB.

## Что можно использовать прямо сейчас

- Для `.antt`/`.core.antt`: запустите редактор с командой
  `antt lsp --stdio`; будут hover, definition, semantic tokens и
  форматирование.
- Для `.rt`: пока нет LSP-сервера. `ripgrep` по именам и
  [[AST Index]] / [[Code Index]] — это **не** LSP: AST-индекс
  батчевый, не отвечает на позицию и не разрешает тип. Его не следует
  называть «LSP-навигацией».
- Для навигации нужен либо `rattle lsp` (фазы выше), либо временно —
  диагностика и исходники через `rg`; это честный fallback, а не
  полноценная семантика.

## Связи

- [[Incremental Query Engine]] — когда живая сессия может использовать прежний ответ после правки.

- [[Rattle HLD]] · [[Compilation Pipeline]] · [[AnTT Architecture]]
- [[AST Index]] · [[AST Deep Index]] · [[AnTT Cache and Parallel Checking]]
- [[Rattle Module Map]] · [[Code Index]] · [[Method and Evidence]]
