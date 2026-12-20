---
title: "Compilation Pipeline"
aliases:
  - "Rattle compilation pipeline"
tags:
  - rattle
  - architecture
  - compiler
type: architecture
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "Путь Rattle-функции через syntax → resolve → types/typeck → elaborate → borrowck → lower: где создаётся MIR и где начинаются доказательства."
---

# Compilation Pipeline

> **TL;DR.** Компилятор Rattle — это последовательность представлений:
> исходный файл → дерево разбора → определения и тела → типизированное тело с
> явными drops и move → MIR. После MIR поток раздваивается: `proving` и AnTT
> проверяют контракты, `backend` строит x86-64 ELF и доказывает перенос
> семантики. Frontend считает, backend доказывает; это разные контуры доверия.

## Шаги и единицы

| Шаг | Каталог | Вход → выход | Роль |
|---|---|---|---|
| Разбор | `compiler/syntax` | текст → `ParsedFile` | грамматика, AST, AnTT-фрагменты, макросы |
| Имена | `compiler/resolve` | модули + интерфейсы → `Definitions` | импорты, заголовки, области видимости |
| Типы | `compiler/types` | элементы → типы, bounds, witnesses | единая таблица типов, unification, trait solver |
| Проверка | `compiler/typeck` | типы + тела → проверенные тела | проверка выражений, целей, coercions |
| Elaboration | `compiler/elaborate` | проверенные тела → типизированное тело | все временные, reborrow, drop и witness становятся явными |
| Borrow check | `compiler/borrowck` | типизированное тело → вердикт | moves, loans, lifetimes, mutability; тело не меняет |
| Lowering | `compiler/lower` | типизированные элементы → MIR | MIR как единственное представление для proof и backend |
| Драйвер | `compiler/driver`, `compiler/engine` | `Key` → значение | квери-граф и инкрементальный пересчёт |

Числа по `module-index.json` (физические строки): `backend` — 2 335 170,
`proving` — 261 282, `lower` — 81 866, `resolve` — 81 140, `types` —
64 793, `elaborate` — 59 096, `borrowck` — 51 239, `syntax` — 50 228,
`typeck` — 36 218, `driver` — 30 988. Полная таблица — [[Rattle Module Map]].

## Поток

```mermaid
flowchart TB
  RT["*.rt + specs/ + proofs/"] --> PARSE["syntax\nParsedFile"]
  PARSE --> RES["resolve\nDefinitions / BodyScope"]
  RES --> TYPES["types + typeck\nтипы, bounds, witnesses"]
  TYPES --> ELAB["elaborate\nтипизированное тело"]
  ELAB --> LOAN["borrowck\nmoves / loans / lifetimes"]
  LOAN --> LOWER["lower\nMIR"]
  LOWER --> DRIVER["driver: Session / query Key"]
  DRIVER --> PROV["proving\nцели и proof terms"]
  PROV --> ANTT["compiler/antt + AnTT"]
  DRIVER --> BACK["backend\npasses → codegen → link"]
  BACK --> ELF["ELF x86-64 Linux"]
  ANTT --> VERDICT["verdict / IsVerified"]
```

> **Объяснение по Фейнману.**
> **Что происходит.** Сначала компилятор разбирает `.rt`, раскладывает имена по
> модулям и интерфейсам, выводит типы и witnesses. Затем `elaborate` превращает
> источниковые сокращения в явное типизированное тело: временные значения,
> reborrow и места каждого drop. Borrow checker только проверяет это тело и не
> переписывает его. `lower` выпускает MIR; от этой точки драйвер умеет отдать
> MIR как доказательствам, так и бэкенду.
> **Почему так.** Чем раньше исчезают неявные правила, тем меньше зависит
> доказательство от позднейшей семантики: после lowering MIR можно проверить
> AnTT и сопоставить с x86. Borrow checker при этом не обязан быть верным
> преобразователем — он ничего не меняет, поэтому ошибка в нём может только
> отвергнуть хорошую программу или пропустить цель, но не подменить MIR.
> **Аналогия.** Это как перевод с естественного языка на нотариальный протокол:
> сначала раскрывают все сокращения в полные предложения, затем нотариус лишь
> проверяет готовый текст, а не переписывает его. **Привязка к коду.**
> `ParsedFile` — [source:rattle/compiler/syntax/src/lib.rt::ParsedFile];
> `resolve_crate` — [source:rattle/compiler/resolve/src/lib.rt::resolve_crate];
> `Inference` — [source:rattle/compiler/types/src/inference.rt::Inference];
> `check_borrows` — [source:rattle/compiler/driver/src/passes/borrows.rt::check_borrows];
> MIR-хранилище — [source:rattle/compiler/mir/src/lib.rt::Body];
> граф запросов — [source:rattle/compiler/driver/src/query.rt::Key].

## Где стоит доказательство

`IsVerified` связывает именно MIR с семантикой машины, а не исходный текст.
`IsCompiledFrom` связывает MIR с ELF через доказательство бэкенда. Поэтому
рядом с каждым крупным шагом есть проба корректности:

- `compiler/syntax/specs/Grammar.antt` — грамматика как функция;
- `compiler/body/specs/Lowering.antt` — что означает типизированное тело;
- `compiler/lower/specs/Lowers.antt` — что тело превращается в MIR;
- `logic/semantics` — что этот MIR исполняет.

Подробности — [[From Source to MIR]], [[Proof Generation and Checking]] и
[[Verified Backend and Refinement]].

## Как это считается инкрементально

Драйвер хранит `Session`; его запросы описаны перечислением `Key`
(`Batch`, `Text`, `Mir`, `Code`, `Layout`, `Header`, …). `Value` содержит
результат запроса, а изменение входа помечает зависимые запросы. Это не
«инкрементальный build по файлам»: файловая гранулярность остаётся у Bazel,
а здесь внутри одного крейта и его зависимостей переиспользуются значения
запросов. Устройство движка — [[AnTT Architecture]] и
[[AnTT Cache and Parallel Checking]] (там кеш другой, не путать).

## Связи

- [[Home]] · [[Rattle HLD]] · [[From Source to MIR]]
- [[Proof Generation and Checking]] · [[Backend Presets and Code Generation]]
