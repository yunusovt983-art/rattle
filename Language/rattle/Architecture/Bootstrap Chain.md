---
title: "Bootstrap Chain"
aliases:
  - "Rattle bootstrap"
tags:
  - rattle
  - architecture
  - bootstrap
type: architecture
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "AnTT собирает stage 1, затем компилятор пересобирает себя до двух совпадающих O3-сборок; отдельно можно перепроверить доказательства без Rattle-бинарника."
---

# Bootstrap Chain

> **TL;DR.** Rattle компилирует себя сам, но первый компилятор строит AnTT:
> маленький Rattle-компилятор написан на AnTT, у него доверенный reference
> frontend и доказанный bootstrap backend. Затем идут полная сборка, dev,
> два O3-билда и побайтовое сравнение. Финальный `rattle` statically links
> AnTT и **не** проверяется теоремой; для доказательств можно отдельно
> перепроверить файлы через `antt-core` и bootstrap backend.

## Пять стадий

| Стадия | Кто собирает | Что получается |
|---|---|---|
| 0 | Cargo | Rust-бинарник AnTT |
| 1 | AnTT | медленный компилятор без prover: reference frontend + bootstrap backend |
| 2 | stage 1 | полный компилятор |
| 3 | stage 2 | dev-сборка, достаточно быстрая для запуска O3 |
| 4 | stage 3 | O3-сборка |
| 5 | stage 4 | ещё одна O3-сборка; обязана совпасть со stage 4 байт в байт |

Финальный артефакт — `build/rattle` из stage 4/5. Скрипт проверяет
`diff --recursive --brief build/stage4 build/stage5`, затем устанавливает
`build/rattle` и печатает SHA-256. См.
[source:rattle/bootstrap.sh::compile_with_antt],
[source:rattle/bootstrap.sh::compile_with_prover],
[source:rattle/bootstrap.sh::diff --recursive --brief].

## Путь сборки

```mermaid
sequenceDiagram
  participant C as Cargo
  participant A as AnTT
  participant S1 as Stage 1
  participant S2 as Stage 2
  participant S3 as Stage 3
  participant S4 as Stage 4
  participant S5 as Stage 5
  C->>A: собрать antt
  A->>S1: reference frontend + bootstrap backend
  S1->>S2: полный компилятор
  S2->>S3: dev build
  S3->>S4: O3 build
  S4->>S5: ещё один O3 build
  S4-->>S5: сравнить байты
  S5->>S5: установить build/rattle
```

> **Объяснение по Фейнману.**
> **Что происходит.** Cargo даёт Rust-реализацию AnTT. AnTT исполняет
> reference frontend — компилятор, написанный на самом AnTT, — и создаёт
> stage 1. Здоровый компилятор stage 1 собирает полную версию; она
> компилирует dev-сборку, затем O3-сборку, затем ещё одну O3-сборку.
> Совпадение двух последних файлов — проверка воспроизводимости, а не
> доказательство корректности. **Почему так.** Начинать с доверия к
> непроверенному бинарнику было бы проще, но тогда нельзя было бы утверждать,
> что компилятор построен из исходников. AnTT же уже является trust root для
> доказательств Rattle, поэтому bootstrap переиспользует его как «загрузчик».
> Эта же цепочка объясняет, почему сам `rattle` не входит в формальную
> гарантию: он статически линкует AnTT и собран как обычный процесс.
> **Аналогия.** Это как строить мастерскую с помощью уже имеющегося
> инструмента, а потом проверять, что двое новых инструментов дают одинаково
> работающие копии; одинаковый результат не доказывает, что инструмент верен,
> но показывает, что цепочка замкнулась. **Привязка к коду.**
> Порядок стадий и проверка равенства — в [source:rattle/bootstrap.sh::Stages 4 and 5 are equal]
> и [source:rattle/bootstrap/README.md::Stage 1]; теорема bootstrap backend —
> [source:rattle/bootstrap/BACKEND.md::IsCompiledFrom]. Отдельный контур
> перепроверки — [[Proof Generation and Checking]] и `bootstrap/recheck`.

## Доверие и отдельная перепроверка

Bootstrap не «доказывает, что компилятор верен». В доверенную базу входят:

- AnTT и Rust-тулчейн, который его собрал;
- reference frontend (он не проверяется);
- семантика MIR и модель x86/Linux;
- сами скрипты `bootstrap.sh` и `steps.sh`.

Bootstrap backend доказан в AnTT против той же `IsCompiledFrom`-теоремы, что и
основной бэкенд, но он компилирует MIR reference frontend, а не MIR
пользовательской программы. Для программ без `async`, `asm fn` и foreign
code можно взять обычный `rattle`-бинарник, перепроверить его доказательства
одним AnTT и скомпилировать тем же bootstrap backend — тогда Rattle-бинарник
не должен проверять самого себя.

## Что это меняет для архитектуры

Bootstrap — не отдельная система сборки, а **ещё один контур доказательства**:
он соединяет AnTT, reference frontend, семантику MIR и backend. Поэтому
`rattle` обязан уметь компилировать свой исходный код без оптимизаторов,
которые ещё не проверены; отсюда же ограничение по размеру и составу
bootstrap-языка. Полный trust boundary см. в
[[Trusted Base and Threat Model]].

## Связи

- [[Home]] · [[Rattle HLD]] · [[Trusted Base and Threat Model]]
- [[Verified Backend and Refinement]] · [[AnTT Architecture]]
