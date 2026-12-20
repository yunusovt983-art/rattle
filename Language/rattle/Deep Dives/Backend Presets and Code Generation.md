---
title: "Backend Presets and Code Generation"
aliases:
  - "Rattle codegen"
tags:
  - rattle
  - deepdive
  - backend
type: deepdive
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "Dev, O3 и baseline: какие проходы идут, чем отличаются quick/optimizing/baseline и как один ABI и одна теорема удерживают три генератора."
---

# Backend Presets and Code Generation

> **TL;DR.** Бэкенд выбирает не «правильный» оптимизатор, а пресет из
> `Level`: Dev, O3 или Baseline. Dev специализирует и компилирует быстро,
> O3 проходит prune → optimize → mid/low IR → x86, Baseline — один простой
> генератор для bootstrap и отладки. У всех один ABI, линкер и общий
> контракт `IsBuiltFrom`; оптимизация может отказаться от функции и передать
> её более простому генератору.

## Пресеты

`Level` объявлен как `Dev`, `O3`, `Baseline` в
[source:rattle/compiler/cli/src/arguments.rt::enum Level].
`build` — [source:rattle/compiler/backend/build/src/lib.rt::build] — принимает
`Config`; `config.give_up` при неудачной оптимизации пробует следующий,
более простой путь.

| Пресет | MIR → MIR | Кодогенерация | Когда |
|---|---|---|---|
| Dev (default) | quick-specialize; для verdict — O3-переписывание library | `codegen/quick` | быстрый цикл, инкрементальная сборка |
| O3 | prune, optimize (rewrite, fold, recursion-loops, specialize) | `codegen/optimizing` через два промежуточных IR | быстрый бинарник; отдельные крейты или whole program |
| Baseline | prune | `codegen/baseline` | bootstrap и тестирование компилятора |

`Config::baseline` — не «выключить оптимизации» в одном флаге, а отдельный
набор проходов и генератор. В Dev `quick` может отдать функцию, которую не
берёт, в `baseline`; O3 — тоже. Все три генератора обязаны доказать один
контракт; поэтому переключение пути не создаёт «дырявую» сборку.

## Конвейер

```mermaid
flowchart LR
  MIR["MIR"] -->|Dev| QP["quick-specialize"]
  MIR -->|O3| PR["prune"]
  MIR -->|Baseline| B0["prune"]
  QP --> Q["codegen/quick"]
  PR --> OPT["optimize: rewrite, loops, prune"]
  OPT --> OPTIR["optimizing IR: mid → low"]
  OPTIR --> O["codegen/optimizing"]
  Q -. "не берёт функцию" .-> B["codegen/baseline"]
  O -. "не берёт функцию" .-> B
  B0 --> B
  Q --> LINK["один ABI / object / link / runtime"]
  O --> LINK
  B --> LINK
  LINK --> ELF["ELF x86-64 Linux"]
```

> **Объяснение по Фейнману.**
> **Что происходит.** Dev сразу специализирует MIR и отдаёт его быстрому
> генератору. O3 сначала чистит ненужные элементы, переписывает и
> сворачивает код, затем идёт через промежуточные представления к x86.
> Baseline делает самое простое преобразование. Если оптимизатор не может
> обработать функцию, её берёт более консервативный генератор. Все пути
> заканчиваются общим ABI и линкером. **Почему так.** Ускорять сборку и
> ускорять исполнение — разные цели; если бы у них была одна реализация,
> быстрая сборка страдала бы от O3, а O3 — от необходимости быть простой
> для bootstrap. Отдельные пресеты позволяют выбирать компромисс, не меняя
> семантику. Единый контракт позволяет доказывать корректность один раз.
> **Аналогия.** Это три маршрута доставки: курьер, обычная почта и
> экспедитор; каждый может передать посылку другому, но все обязаны
> доставить один и тот же запечатанный груз. **Привязка к коду.**
> Условия пресетов — [source:rattle/compiler/backend/build/README.md::Building an executable];
> точка входа — [source:rattle/compiler/backend/build/src/lib.rt::build];
> порог — [source:rattle/compiler/backend/codegen/specs/Program.antt::IsBuiltFrom].

## Где что живёт

- `compiler/backend/passes` — 2 641 файл, 431 862 строки; большие
  подкаталоги: `optimize` (764 файла, 4,6 МБ), `quick-specialize` (1 224,
  10,3 МБ), `prune` (146, 1,0 МБ).
- `compiler/backend/codegen` — 8 969 файлов, 1 551 591 строка;
  `optimizing` — 5 483 файла, 40,4 МБ, `quick` — 2 056 файлов, 19,4 МБ,
  `baseline` — 704 файла, 6,5 МБ, `common` — 525 файлов, 4,7 МБ.
- `backend/x86` — 226 файлов, 29 602 строки: инструкции, байты и ассемблер.
- `backend/abi` — 612 файлов, 89 598 строк: layouts, таблицы generic-кода,
  foreign calls.
- `backend/refinement` — 649 файлов, 149 408 строк: доказательство
  `IsCompiledFrom` и леммы о модели.

Эти данные получены из `module-index.json` и `code-index.json`.

## Границы

- `rattle build --unproved` не проверяет доказательства; README прямо
  предупреждает, что даже safe-код может испортить память. Не называйте такой
  бинарник verified.
- Сборка объекта/линковка без verdict не покрывается общей теоремой. Теорема
  `build` относится к целой программе с verdict.
- Переполнение стека допускается; оптимизация может ухудшить глубину
  стека, поэтому она не должна быть доверенной и проверяется сравнением.
- `whole_program` и `o3` дают разные степени оптимизации, но не разную
  семантику: `IsBuiltFrom` утверждает результат для любого выбора стадий.
- `asm fn` и foreign code требуют других форм теорем; см.
  [[Trusted Base and Threat Model]].

## Связи

- [[Home]] · [[Verified Backend and Refinement]] · [[Compilation Pipeline]]
- [[Trusted Base and Threat Model]] · [[AnTT Architecture]]
