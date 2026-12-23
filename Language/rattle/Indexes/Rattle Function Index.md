---
title: "Rattle Function Index"
aliases:
  - "Rattle function index"
  - "Индекс функций Rattle"
  - "Глубокий индекс функций Rattle"
tags:
  - rattle
  - index
  - functions
  - ast
type: index
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-23
summary: "Исправленный span-слой .rt: 76 426 тел функций, медиана 9 строк, 76 функций ≥100 строк; топ op/render/pair, плотность requires/ensures по группам."
---

# Rattle Function Index

> **TL;DR.** `index_ast.py` считает токены и объявления; этот слой
> восстанавливает **границы тел**: контрактные блоки `requires`/`ensures`
> пропускаются, тело — первый оставшийся `{` на нулевой глубине.
> Получается **76 426 тел** из 78 915 `fn`-токенов. Медиана — 9 строк,
> 31,85 % тел ≤5 строк, а 76 функций имеют 100 строк и больше.
> Самые длинные production-функции — `op` (282), `render` (236), `pair`
> (210), `whole` (208), `go_on` (192) и `layer_theorem` (184).
> Это всё ещё сканер, не semantic call graph.

## Как получен слой

`index_deep.py` читает комментарий- и строко-осознанный поток токенов
`index_ast.rattle_tokens`. После `fn NAME` блоки, введённые
`requires { … }` и `ensures { … }`, сбалансированно пропускаются; первый
оставшийся `{` на нулевой глубине — тело, баланс скобок даёт его конец.
`;` на этой глубине означает объявление без тела (trait method и т. п.).
Исправление первого «наивного» прохода см. в
[[Function Span Correction]]. Результаты:

| Величина | Значение |
|---|---:|
| `.rt`-файлов / токенов | 7 643 / 9 879 742 |
| `fn`-токенов с именем | 78 915 |
| найдено тел с `{}` | 76 426 |
| объявлений без тела | 2 488 |
| несбалансированный тест (`tests/errors/syntax.rt::unclosed`) | 1 |
| токенов в телах | 5 284 324 |
| строк в телах | 890 705 |
| медиана строк / среднее | 9 / 11,65 |
| медиана токенов тела | 41 |
| функций ≤5 строк | 24 343 (31,85 %) |
| функций ≥50 / ≥100 строк | 825 (1,08 %) / 76 (0,10 %) |

По путям: production — 51 012 тел (66,7 %), tests — 19 259 (25,2 %),
third_party — 5 554 (7,3 %), examples — 601 (0,8 %). Тела с контрактными
словами — 33 899 (44,36 %). Строки включают пустые строки и комментарии
между первым и последним токеном; это не LOC и не сложность.

```mermaid
flowchart LR
  RT[".rt source"] --> TOK["rattle_tokens\nкомментарии и строки вырезаны"]
  TOK --> FN["fn NAME"]
  FN --> Q{"requires / ensures?"}
  Q -->|"да"| SK["пропустить сбалансированный\nконтрактный блок"]
  SK --> Q
  Q -->|"нет: первый оставшийся {"| BAL["баланс {} → конец тела"]
  BAL --> DF["deep-functions.json\n76 426 записей"]
  DF --> DI["deep-index.json\nby_group · top_functions · contract_by_group"]
  DI --> NOTE["эта заметка"]
```

> **Объяснение по Фейнману.**
> **Что происходит.** Из потока токенов выбирается объявление `fn`;
> блоки после `requires`/`ensures` пропускаются как контрактная прелюдия,
> затем первый оставшийся `{` открывает тело, а парная `}` его закрывает.
> Получается распределение размеров по настоящим телам. **Почему так.**
> Число `fn`-токенов не говорит, какая функция маленькая и где живёт
> основная логика, а прежний «первый `{`» у функций с контрактом
> заканчивался на `requires`; теперь граница тела определяется верно.
> **Аналогия.** Это как считать главу книги до следующей главы, а не до
> первой сноски: пропускаешь сноску и читаешь дальше. **Привязка к
> коду.** Проход — `index_deep.py`; он использует `rattle_tokens` из
> `index_ast.py`. Полные записи — `deep-functions.json`, сводка —
> `deep-index.json`; один намеренно незакрытый тест — в `unmatched`.

## Где функции длинные

Самые длинные **production**-функции по числу строк (и их токены тела):

| Строк | Функция | Файл | Токенов |
|---:|---|---|---:|
| 282 | `op` | `compiler/backend/codegen/optimizing/x86/target/src/rename.rt:78` | 1 895 |
| 236 | `render` | `compiler/cli/rattle/src/sources.rt:109` | 1 329 |
| 210 | `pair` | `compiler/backend/codegen/optimizing/x86/target/src/long.rt:210` | 1 026 |
| 208 | `whole` | `compiler/backend/codegen/quick/src/encode/vectors.rt:40` | 1 141 |
| 192 | `go_on` | `compiler/typeck/src/checker/steps.rt:449` | 1 824 |
| 184 | `layer_theorem` | `compiler/proving/prover/src/link.rt:107` | 1 374 |
| 178 | `placed` | `compiler/backend/codegen/optimizing/x86/layout/src/lower_inst.rt:181` | 986 |
| 177 | `decode` | `compiler/types/src/lang.rt:437` | 1 921 |
| 176 | `encode` | `compiler/types/src/lang.rt:259` | 1 898 |
| 175 | `outline` | `compiler/types/lang_items/src/expected.rt:9` | 644 |

По токенам впереди — `decode` (1 921), `encode` (1 898), `op` (1 895),
`go_on` (1 824), `find_op_parts` (1 494), `step` (1 417),
`layer_theorem` (1 374), `render` (1 329), `rvalue` (1 322) и
`show_need` (1 228). Это не только «печать ошибок»: верхушку держат
разбор типов, x86-оптимизация, type checker и вывод proof terms. Самый
населённый файл по телам — `library/std/src/os/linux.rt` (293), затем
`compiler/antt/src/facade.rt` (141) и `compiler/types/src/definition.rt`
(90).

```mermaid
flowchart TB
  L["Самые длинные production-функции"] --- OP["op · 282"]
  L --- R["render · 236"]
  L --- PA["pair · 210"]
  L --- WH["whole · 208"]
  L --- GO["go_on · 192"]
  L --- LT["layer_theorem · 184"]
```

> **Объяснение по Фейнману.**
> **Что происходит.** Среди 51 012 production-тел 825 ≥50 строк и 76 ≥100
> (68 из них production). Верхушка — `op`, `render`, `pair`, `whole`,
> `go_on` и `layer_theorem`. **Почему так.** Большие тела — длинные
> разборы представлений и состояний: кодирование/декодирование типов,
> x86-оптимизация, type-checker и proof terms; kernel и проверяющие
> части при этом написаны короткими функциями. **Аналогия.** Как
> сортировочный узел: самая длинная лента не у диспетчера, а на
> обработке потока. **Привязка к коду.** Примеры — `fn decode`/`fn encode`
> в [source:rattle/compiler/types/src/lang.rt::fn decode] и
> [source:rattle/compiler/types/src/lang.rt::fn encode],
> `fn layer_theorem` — в
> [source:rattle/compiler/proving/prover/src/link.rt::fn layer_theorem],
> `fn render` — в
> [source:rattle/compiler/cli/rattle/src/sources.rt::fn render].
> Рейтинг — `deep-index.json#top_production_functions_by_lines`.

## Плотность контрактных слов по группам

Если поделить встречающиеся в `.rt` слова `requires` и `ensures` на число
`fn`-токенов группы, получается не «сила доказательства», а **карта
контрактной плотности**. Выше всего у небольших связующих групп:
`compiler/known` — 2,91 пары слов на `fn`, `compiler/body` — 2,41,
`compiler/engine` — 2,10, затем `compiler/lower` 1,76,
`compiler/elaborate` 1,75, `compiler/traits` 1,72,
`compiler/borrowck` 1,66. У больших: `compiler/backend` 1,31,
`compiler/resolve` 1,24, `compiler/typeck` 1,23. А у `compiler/proving`
— 0,17, `compiler/driver` — 0,18, `compiler/cli` — 0,04. Самый большой
абсолютный вклад — 1 168 таких слов в `library/std/src/os/linux.rt`
(586 функций): это описание системных вызовов.

Это не proof obligations: «requires» может встретиться в определении
спецификации или имени; и не все слова привязаны к `fn` (в span-сканере
**69 162 из 71 055** встречаются внутри распознанных тел — остальные
принадлежат объявлениям без тела и отдельным спецификациям). Число
показывает, где **текст контрактов гуще**, а не где больше доказано.

```mermaid
flowchart LR
  HI["высокая плотность"] --> KN["compiler/known 2,91"]
  HI --> BD["compiler/body 2,41"]
  HI --> EN["compiler/engine 2,10"]
  HI --> LO["compiler/lower 1,76"]
  HIGH["средняя/широкая"] --> BK["compiler/borrowck 1,66"]
  HIGH --> BE["compiler/backend 1,31"]
  LOW["низкая"] --> PR["compiler/proving 0,17"]
  LOW --> DR["compiler/driver 0,18"]
  LOW --> CL["compiler/cli 0,04"]
```

> **Объяснение по Фейнману.**
> **Что происходит.** В небольших группах связывания (known, body,
> engine) почти каждую функцию сопровождают `requires` и `ensures`;
> генерирующий доказательства `proving` и драйвер почти не содержат этих
> слов. **Почему так.** Контракты гуще там, где определяется интерфейс
> между проходами и типами; proof generator производит термы, а не
> описывает постусловия, и потому выглядит «пустым» по этой метрике.
> **Аналогия.** Это как соотношение подписей к числу сотрудников: в
> юридическом отделе подписей на человека больше, чем в типографии.
> **Привязка к коду.** Источник — `deep-index.json#contract_by_group`
> (суммы `requires`/`ensures` из `ast-deep.json`). Ограничение —
> частотность слов, не число целей: см. [[AST Index]] и
> [[Rattle Compiler AST Anatomy]].

## Что это добавило к прошлому проходу

- Появился воспроизводимый `deep-functions.json` и агрегат
  `deep-index.json` с границами тел и топами; прошлые заметки описывали
  только числа токенов.
- Исправлен литеральный сканер в `index_ast.py`: старый счётчик
  принимал экранированную `'` внутри символьного литерала за начало
  следующего литерала. После исправления `.rt` имеет **9 879 742**
  токена (было 9 863 087), 78 915 `fn` (было 78 903) и 44 297 `ensures`
  (было 44 290). Доказательные выводы это не меняет, но числа AST-слоя
  стали другими; протокол — в [[Deeper Pass Review]].
- Первый вариант span-прохода останавливался на `requires`-блоке. После
  исправления — 76 426 тел, медиана 9 строк, 76 ≥100 строк; 469
  trait-деклараций без тела вернулись в `bodyless`. Подробности и
  таблица «было → стало» — [[Function Span Correction]].
- Новый слой не является call graph и не разбирает типы: он связывает
  только границы `{}` и token-счётчики. Для функций, объявленных без
  тела, и одного намеренно незакрытого теста запись отсутствует.

## Связи

- [[Home]] · [[AST Index]] · [[AST Deep Index]] · [[Rattle Compiler AST Anatomy]]
- [[Rattle Borrow Checking and Lifetimes]] · [[Rattle Effects and Totality]]
- [[Function Span Correction]] · [[Method and Evidence]] · [[Deeper Pass Review]] · [[Code Index]]
