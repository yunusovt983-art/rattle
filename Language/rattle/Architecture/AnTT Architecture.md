---
title: "AnTT Architecture"
aliases:
  - "AnTT architecture"
tags:
  - rattle
  - architecture
  - antt
type: architecture
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "AnTT — кубический proof assistant с двумя ядрами: elaborator строит термы, kernel судит, tactics ищет доказательства, кеш и потоки ускоряют проверку."
---

# AnTT Architecture

> **TL;DR.** AnTT — самостоятельный proof assistant для предикативной
> Cartesian cubical type theory: пути, extension types, V-типы, HIT, univalence
> и опциональная классика. Его 26 Cargo-пакетов разделяют поверхностный
> elaborator (огромный `antt-elab`), общие термы и таблицы, быстрый kernel
> `antt-judge` и отдельный proved-kernel. Ядро проверяет **готовый** терм;
> тактики, unifier и elaborator могут ошибаться, но не могут протащить
> неверный терм через kernel.

## Слои

| Слой | Пакеты | Работа |
|---|---|---|
| Поверхность | `antt-elab`, `antt-refiner`, `antt-tactics`, `antt-matches`, `antt-tree`, `antt-values` | токены, раскладка, CST, scope, elaboration, blanks, тактики, ветвление, values |
| Термы | `antt-terms`, `antt-appendvec`, `antt-bytes`, `antt-text` | уровни, синтаксис термов, таблицы, arena, сериализация |
| Ядра | `antt-judge`; `antt-proved`, `antt-proved-kernel`, `antt-proved-store`, `antt-proved-wide` | вердикт «терм имеет тип» и его перепроверка |
| Драйвер | `antt`, `antt-cli`, `antt-core`, `antt-lsp`, `antt-ide`, `antt-formats`, `antt-export` | CLI, LSP, кеш, core-checker, экспорт |
| Поддержка | `antt-meter`, `antt-process-sys`, `antt-native` | лимит памяти, syscall, nat/char/string |

В инвентаре 26 Cargo-пакетов и 52 внутренних ребра зависимостей. Самая
крупная точка входа — `antt-elab` (575 `.rs`, 649 872 строки). Он зависит
от 11 внутренних пакетов; главный kernel `antt-judge` не зависит ни от
одного пакета AnTT. Это намеренная асимметрия: elaborator можно менять,
ядро — нет. См. [[AnTT Crate Map]].

Официальное описание добавляет важную мотивацию: AnTT рассчитан на
крупные проекты верификации с преимущественно агентским кодом, поэтому
implicit- и instance-решатели выбирают предсказуемость ценой лишних
аннотаций. Определения по умолчанию opaque; раскрытие контролируется
`unfolding`/`unfold ... in`, а не эвристикой нормализатора.
[source:antt/README.md::designed for large-scale verification projects]
[source:antt/README.md::controlled unfolding]

## Поток от текста к вердикту

```mermaid
flowchart TB
  SRC[".antt: surface-текст"] --> LEX["antt-elab\nbytes → tokens → layout → CST"]
  LEX --> SCOPE["antt-elab\nscope и имена"]
  SCOPE --> ELAB["antt-refiner + antt-values\n elaboration, blanks, conversion"]
  ELAB --> TACT["antt-tactics / antt-matches\nтактики и eliminators"]
  TACT --> TERMS["antt-terms\nготовые термы"]
  ELAB --> TERMS
  TERMS --> JUDGE["antt-judge\nmain kernel"]
  TERMS --> PROVED["antt-proved stack\nproved kernel"]
  JUDGE --> RESULT["antt check: yes / no / limit"]
  PROVED --> CORE["antt-core: отдельная перепроверка"]
  CACHE["кеш групп и записанные чтения"] -.-> ELAB
  CACHE -.-> JUDGE
```

> **Объяснение по Фейнману.**
> **Что происходит.** Текст `.antt` разбирается в CST с учётом layout,
> раскрывается в области имён и обрабатывается правилами двунаправленной
> элаборации. Неизвестные термы и метапеременные решаются в
> `antt-refiner`/`antt-values`; тактики и матчинг добавляют конструкторы
> вывода. Готовый терм подаётся в `antt-judge`, который отвечает только
> «да/нет/лимит». `antt-core` умеет независимо перепроверить завершённые
> термы доказанным ядром. **Почему так.** Если доверять elaborator, доказательство
> означает не то, что написано: эвристика может выбрать другой экземпляр
> или переписать цель. Маленькое ядро с проверкой готовых термов отделяет
> «что автор имел в виду» от «что действительно доказано». Два ядра дают
> независимую проверку: быстрое — для повседневной работы, медленное
> доказанное — для важных теорем. **Аналогия.** Редактор может подсказывать
> формулировку и подбирать леммы, но печать диплома ставит только печать,
> после которой текст уже нельзя менять. **Привязка к коду.** `antt-judge`
> описан в [source:antt/docs/kernel/judge.md::antt-judge]; поток описан в
> [source:antt/docs/elaborator/README.md::The AnTT elaborator]; границы ядра —
> [source:antt/kernels/judge/src/lib.rs::A kernel for finished terms].

## Два ядра — две гарантии

- **`antt-judge`** — основное ядро, которым `antt check` выносит вердикты.
  Оно работает с завершёнными термами, не печатает их и не имеет
  метапеременных; его типизированная конверсия — часть теории.
  Ссылка: [source:antt/kernels/judge/src/lib.rs::A kernel for finished terms].
- **`antt-proved`** — обвязка вокруг другого ядра: правила переведены в Lean
  через Charon/Aeneas. Заявлена теорема: набор определений, принятый этим
  ядром без аксиом и доверия, имеет модель, а значит не доказывает `⊥`.
  Однако доказательство не опубликовано, драйвер и предпосылки теоремы
  описаны словами; это отдельный программный продукт, а не бесплатный
  бонус к основному ядру. См. [source:antt/docs/overview.md::What a verdict rests on].

## Проверка, кеш и масштаб

- **Проверка по объявлениям**, а не только по файлам. На уровне elaborator
  записывается ключ группы объявлений (SHA-256 исходника, опции, область
  имён) и множество прочитанных интерфейсов/тел. Кеш переиспользует только
  запись, все чтения которой всё ещё совпадают. Это фактически построено;
  предложенный в дизайне per-definition кеш вердиктов ядра — нет.
  См. [[AnTT Cache and Parallel Checking]].
- **Параллелизм** — по модулям: `antt check DIR -j N` разворачивает модули,
  чьи импорты готовы, а длинные проверки тел могут отдавать задачи в пул.
  Верификация не должна зависеть от числа потоков — с перечисленными
  исключениями лимитов и порядка сообщений.
- **`antt-matches`** превращает сопоставление с образцом в eliminator'ы,
  оставаясь generic по семантике и не имея права читать core term. Это
  пример границы, проверяемой типами и зависимостями.
- **Числа и экспорт**: `antt-export` отдаёт термы внешним проверяющим,
  `antt-text` пишет core-формат, `antt-bytes` кодирует сообщения и хеши.
- **Официальный масштаб (preliminary)**: холодная проверка перевода почти
  всего Mathlib — около шести минут на 16 ядрах; сборка — примерно 15 минут
  и 9 GiB; тестировалась в основном x86-64 Linux. Это оценка README, не наш
  прогон. [source:antt/README.md::in about six minutes on 16 cores]
- **Встраивание**: AnTT поставляется Rust-библиотекой, и хост может
  добавлять модули, синтаксис и тактики. Для такого хоста существенно
  собирать AnTT с `overflow-checks = true`, иначе переполнение арифметики
  может дать доказательство `⊥`.
  [source:antt/README.md::overflow-checks = true]

## Где AnTT остаётся недоверенным

AnTT — слишком крупная система, чтобы «просто доверять ей всё». Внутри
проверка разделена: elaborator и тактики считаются недоверенными, kernel —
доверенным; кеш и загрузка интерфейсов добавляют собственные риски.
`docs/overview.md` перечисляет открытые способы получить ложное утверждение
через аксиомы, кеш и пути. Поэтому для окончательного вердикта
рекомендуется пустой кеш или `--no-cache`, а для сильных теорем —
`antt-core` с доказанным ядром.

## Связи

- [[Home]] · [[Rattle HLD]] · [[AnTT Crate Map]]
- [[AnTT Kernel and Elaboration]] · [[AnTT Cache and Parallel Checking]]
- [[Trusted Base and Threat Model]] · [[x86 Model Architecture]]
