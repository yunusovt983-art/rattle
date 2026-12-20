---
title: "Verified Backend and Refinement"
aliases:
  - "Rattle verified backend"
tags:
  - rattle
  - architecture
  - backend
type: architecture
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "Три кодогенератора и три пресета под одной теоремой IsBuiltFrom; IsCompiledFrom переносит контракты MIR на ELF и модель x86/Linux."
---

# Verified Backend and Refinement

> **TL;DR.** Бэкенд — 14 080 файлов и 2,3 млн физических строк, большая часть
> которых относится к доказательствам. `dev`, `O3` и `baseline` — разные
> стратегии оптимизации и кодогенерации, а не разные семантики: у трёх
> генераторов одна ABI, один линкер и одна теорема `IsBuiltFrom`.
> `IsCompiledFrom` связывает MIR с ELF через модель x86-64 Linux.

## Три пресета, три генератора

`Step` и `Level` задают режим работы CLI. `Level` имеет три значения: `Dev`,
`O3`, `Baseline` — [source:rattle/compiler/cli/src/arguments.rt::enum Level].
Пресет выбирает проходы и генератор; для каждой функции возможен fallback в
`baseline`.

| Пресет | Что делает | Генератор |
|---|---|---|
| `dev` | минимум проходов; для verdict библиотека может быть переписана O3-оптимизатором | `quick`: значения в регистрах, специализация по ходу |
| `O3` | prune → оптимизация → mid/low IR → x86 | `optimizing`; fallback в baseline |
| `baseline` | один простой проход, медленный код | `baseline`; bootstrap и тесты |

Общий вход — MIR, общий выход — ELF x86-64 Linux. `build` строит программу по
`Config`, а при отказе оптимизации повторяет с меньшими требованиями. Важно:
API `build` покрыт теоремой, а `object`/`link` при отсутствии verdict — нет.
`build` и `Config` — [source:rattle/compiler/backend/build/src/lib.rt::build].

## Поток и общий контракт

```mermaid
flowchart LR
  MIR["MIR"] --> P["passes\nprune, optimize, quick-specialize"]
  P --> Q["quick\nDev"]
  P --> O["optimizing\nO3: mid/low IR → x86"]
  O -. "функция не скомпилировалась" .-> B["baseline"]
  Q --> L["один ABI / object / link / runtime"]
  B --> L
  L --> ELF["ELF x86-64 Linux"]
  VER["IsVerified\nконтракт для MIR"] --> BUILT["IsBuiltFrom\nпрограмма и байты"]
  ELF --> BUILT
  BUILT --> COMP["IsCompiledFrom\nELF ведёт себя как MIR"]
  MODEL["x86-model\nLean / AnTT"] --> COMP
```

> **Объяснение по Фейнману.**
> **Что происходит.** Проходы над MIR упрощают и оптимизируют программу,
> затем выбранный кодогенератор пишет машинный код, линкер собирает ELF.
> Если оптимизация не справилась с функцией, её берёт более простой
> генератор. В конце сравнение вычисляет MIR, который обязан соответствовать
> результату; подсказки и план оптимизации не получают статус доверенных.
> **Почему так.** Разные цели — скорость сборки, скорость кода и bootstrap —
> не должны требовать разных теорем. Поэтому все генераторы доказывают одно
> отношение `IsBuiltFrom`, а `IsCompiledFrom` подключает к нему модель
> процессора и Linux. Тогда «доказано для MIR» не исчезает после кодогенерации.
> **Аналогия.** Три разных переводчика могут переводить рукопись разными
> стилями, но каждый обязан сохранять содержание; общий редактор проверяет,
> что опубликованный текст соответствует рукописи. **Привязка к коду.**
> Порог общего контракта — [source:rattle/compiler/backend/codegen/specs/Program.antt::IsBuiltFrom];
> связь с исполняемым файлом — [source:rattle/compiler/backend/refinement/linux/specs/Executable.antt::IsCompiledFrom];
> точка входа бэкенда — [source:rattle/compiler/backend/build/src/lib.rt::build].

## Что именно говорит refinement

`IsCompiledFrom` — не «компилятор корректен на всех входах». Это отношение:
для каждого корректного запуска ELF существует соответствующий запуск MIR,
с теми же системными вызовами и окончанием, кроме собственных вызовов
runtime; убийство сигналом допускается. Утверждение ограничено:
`IsBuiltFrom` применяет `IsCompiledFrom` только если MIR не может fault, а
для программ с `asm fn` или foreign code есть отдельные формы.

Ограничения честно вынесены в документацию и заметки:

- переполнение стека или кучи может аварийно завершить программу до
  `ensures`; теорема это допускает;
- Linux и процессорные модели — тестируемые допущения, не доказанное
  совпадение с реальным железом;
- время, память, side channels и корректность самого железа не доказываются;
- `IsCompiledFrom` не говорит, что программа не упадёт по сигналу;
- для кода с `asm fn`/foreign code подключаются отдельные теоремы и доверия.

Подробный разбор бэкенда — [[Backend Presets and Code Generation]], модель —
[[x86 Model Architecture]], общие границы — [[Trusted Base and Threat Model]].

## Масштаб бэкенда

| Каталог | Файлов | Строк |
|---|---:|---:|
| `codegen` | 8 969 | 1 551 591 |
| `passes` | 2 641 | 431 862 |
| `refinement` | 649 | 149 408 |
| `abi` | 612 | 89 598 |
| `x86` | 226 | 29 602 |
| `build` | 466 | 26 421 |
| `runtime` | 114 | 22 384 |
| `link` | 164 | 16 069 |
| остальные | 179 | 17 595 |

Эти числа включают спецификации и доказательства в `.antt`, а не только
исполняемый код. Источник — `module-index.json`; методика — [[Code Index]].

## Связи

- [[Home]] · [[Rattle HLD]] · [[Compilation Pipeline]]
- [[Backend Refinement]] · [[MIR Semantics and Program Logic]]
- [[Backend Presets and Code Generation]] · [[x86 Model Architecture]]
