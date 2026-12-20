---
title: "Rattle · LSP Navigation"
created: 2026-12-19
type: architecture
tags: [rattle, lsp, architecture]
source: "/Volumes/Kingston/Wiki_Arch/reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
---

# Rattle · LSP Navigation

Одна схема о двух фронтах навигации: уже работающий `antt lsp` для
`.antt` и проектный `rattle lsp` для `.rt`. Подробности, API-швы и фазы —
в [LSP and Code Navigation](../../Language/rattle/Architecture/LSP%20and%20Code%20Navigation.md).

**Статус.** Реализовано: `antt lsp --stdio` — диагностика, semantic tokens,
hover, definition, форматирование для `.antt`/`.core.antt`. Для `.rt`
сервера пока нет; запланированы `rattle info --json` и `rattle lsp` поверх
`antt_ide`-подобного `rattle_ide::Analysis`, `driver::Session` и
новых таблиц definition/hover. Сборка и LSP-прогоны в снимке не
запускались.

## Один сервер — два frontend-а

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

> **Что происходит.** `antt lsp` уже отдаёт редактору ответы AnTT через
> `antt_ide::FrontEnd`: диагностику, токены, hover и definition. **Почему
> так.** Протокол и язык разделены: сервер оперирует байтовыми span'ами и
> не знает AnTT. **Аналогия.** Это переводчик с общего LSP-языка на язык
> конкретной теории. **Привязка к коду.**
> [antt/crates/antt-lsp/src/lib.rs](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/crates/antt-lsp/src/lib.rs)
> и [antt/crates/antt-ide/src/lib.rs](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/crates/antt-ide/src/lib.rs).
> **Реализовано:** `antt lsp` для `.antt`. **Запланировано:** `rattle lsp`
> для `.rt` поверх живого `Session` и query-движка `Key → Value`.
