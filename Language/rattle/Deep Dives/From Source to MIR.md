---
title: "From Source to MIR"
aliases:
  - "Rattle frontend pipeline"
tags:
  - rattle
  - deepdive
  - compiler
type: deepdive
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "Как Rattle-фронтенд превращает .rt-функцию в MIR: парсер, имена, типы, elaboration с явными drops, borrow checker и lowering; границы доказанного."
---

# From Source to MIR

> **TL;DR.** Фронтенд устроен как серия всё более явных представлений.
> `syntax` даёт монотонную грамматику, `resolve` — определения и области имён,
> `types`/`typeck` — типы и witness-ы, `elaborate` — типизированное тело с
> явными drops и временными, `borrowck` только проверяет его, `lower` пишет
> MIR. Компилятор проверяет, что lowering даёт MIR; но сам фронтенд в целом
> остаётся доверенным.

## Что именно происходит с функцией

1. **Синтаксис.** `parse_file` читает элементы, а тело функции оставляет как
   текст; `parse_body` разбирает его позже. Грамматика не откатывается
   (no backtracking), поэтому у входа не более одного дерева. Узлы — единый
   packed-массив с типизированными view; рекурсии нет, вложенность
   обрабатывается стеком в heap. См.
   [source:rattle/compiler/syntax/README.md::The grammar is a function from its input to abstract syntax].
2. **Имена.** `resolve_crate` превращает заголовки, модули и импорты в
   `Definitions`; заголовки разрешаются параллельно, а имена в теле — через
   `BodyScope`. `Interface` — то, что видят другие крейты.
3. **Типы.** Тип — индекс в таблице (`TypeRef`); типы, bounds и witness-ы
   имеют одну форму. Unification не учитывает lifetimes и уровни, их
   выводят позже borrow checker и prover. Trait solver ищет witness, а не
   «строит доказательство».
4. **Проверка.** `typeck` проверяет выражения, coercions и цели: что тип
   допустим, index в границе, арифметика не выйдет за диапазон и т. п.
   Часть таких целей становятся логическими, часть — доказанными в
   elaboration.
5. **Elaboration.** Каждая временная, reborrow, coercion, каст и drop
   становятся отдельным утверждением. У drop есть флаг: запись его
   устанавливает, move сбрасывает, а drop проверяет. Это делает MIR
   пригодным для доказательства: позже не нужно угадывать, где был drop.
   См. [source:rattle/compiler/body/README.md::Every temporary, reborrow and coercion is a statement].
6. **Borrow checking.** Первый проход считает, что заём живёт на каждом
   пути (быстро); только неудачные займы разбираются путь за путём. Функция
   ничего не меняет и не рекурсирует: стек обходов — в heap. Это не
   доказательство, а фильтр MIR; его ответы проверяет логика. См.
   [source:rattle/compiler/borrowck/README.md::A borrow may be returned on one path].
7. **Lowering.** `lower` принимает только admitted items и типизированные
   тела; `specs/Lowers.antt` утверждает, что результат — MIR по семантике
   `logic/semantics`. См. [source:rattle/compiler/lower/src/lib.rt::Lowered].

## Поток представлений

```mermaid
flowchart LR
  TEXT["*.rt"] --> PARSE["syntax: ParsedFile"]
  PARSE --> RES["resolve: Definitions + BodyScope"]
  RES --> TY["types: TypeRef / Inference"]
  TY --> CHECK["typeck: проверенные тела и цели"]
  CHECK --> ELAB["elaborate: явные drops / moves / witnesses"]
  ELAB --> LOAN["borrowck: loans, lifetimes, moves"]
  LOAN --> LOWER["lower: MIR"]
  LOWER --> MIR["mir::Body / Statement / Term"]
  DRIVER["driver: Session / Key"] -.-> RES
  DRIVER -.-> ELAB
  DRIVER -.-> MIR
```

> **Объяснение по Фейнману.**
> **Что происходит.** Исходник сначала становится деревом, затем набором
> определений и типов, потом типизированным телом без скрытых временных и
> drop-ов. Borrow checker проверяет займы на этом теле, не переписывая его,
> и только после этого lowering строит MIR. **Почему так.** Доказательство
> должно работать с маленьким и однозначным представлением. Чем раньше
> исчезнут синтаксический сахар, неявные drop и вывод типов, тем меньше
> правил должен знать логический слой. При этом проверка заимствований не
> может сама менять программу: иначе ошибка в ней меняла бы смысл
> доказанного MIR. **Аналогия.** Это как перевод черновика в нотариальную
> опись: секретарь раскрывает сокращения и вписывает каждое действие, но
> нотариус только проверяет готовую опись, не редактируя её. **Привязка к
> коду.** `ParsedFile` — [source:rattle/compiler/syntax/src/lib.rt::ParsedFile];
> `Definitions` — [source:rattle/compiler/resolve/src/lib.rt::Definitions];
> `Inference` — [source:rattle/compiler/types/src/inference.rt::Inference];
> `Elaborated` — [source:rattle/compiler/elaborate/src/lib.rt::Elaborated];
> MIR-тело — [source:rattle/compiler/mir/src/lib.rt::Body].

## Где доказательства соприкасаются с фронтендом

- `syntax` доказывает соответствие парсера грамматике
  `specs/Grammar.antt`; но диагностика и восстановление после ошибок
  тестируются, а не доказываются.
- `body/specs/Lowering.antt` описывает, как statements тела превращаются в
  MIR; `lower/specs/Lowers.antt` доказывает для lowering соответствующий
  результат.
- `borrowck/specs` — описание правил, но сам `borrowck` не проверен: его
  результаты становятся целями доказательства.
- Elaboration и чтение контрактов входят в доверенный фронтенд: ошибка там
  меняет доказываемое утверждение.

Именно поэтому `IsVerified` говорит о MIR, а не о «том, что вы имели в
виду». [[Trusted Base and Threat Model]] содержит полный список
доверенных частей, а [[Proof Generation and Checking]] — что происходит с
целями после MIR.

## Связи

- [[Home]] · [[Compilation Pipeline]] · [[MIR]]
- [[Proof Generation and Checking]] · [[Trusted Base and Threat Model]]
- [[Rattle Borrow Checking and Lifetimes]] — moves, займы, lifetimes и почему borrow checker не в TCB.
