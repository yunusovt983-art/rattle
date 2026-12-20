---
title: "Build System and Bazel Architecture"
aliases:
  - "Rattle build architecture"
tags:
  - rattle
  - architecture
  - build
type: architecture
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "Rattle собирает Bazel по крейтам и функциям, AnTT — Cargo-workspace из 26 пакетов, x86-model — Lake и AnTT; общий интерфейс задаёт контракт межфайловой инкрементальности."
---

# Build System and Bazel Architecture

> **TL;DR.** У трёх артефактов разные хозяева сборки: Rattle — Bazel,
> AnTT — Cargo-workspace, x86-model — Lake (Lean) и AnTT. Rattle-сборка
> описана 2 046 `BUILD.bazel`; в них 971 вызов `rattle_library`, 87
> `rattle_binary`, 302 `theorem_test` и 76 `rattle_test`. Один `rattle_library`
> даёт не только объектный код, но и интерфейс, MIR, тела и доказательные
> цели; поэтому гранулярность сборки — крейт и функция, а не каталог.

## Один крейт — несколько выходов

`CrateInfo` в `bazel/rules.bzl` описывает пакет как набор файлов:
`interface` (сигнатуры для проверки зависимостей), `codegen_interface`
(раскладки и inline-функции), `mir`, `bodies`, `exports`, `objects`,
`unoptimized_objects`, `dev_objects`, `o3_objects`, `whole_program_object`,
`test_list`. Это прямо отражает устройство компилятора: зависимому крейту
нужен не только `.o`, но и типизированный интерфейс, MIR для инлайна,
экспорт generic-тел и условия доказательства. См.
[source:rattle/bazel/rules.bzl::CrateInfo].

| Макрос / правило | Вхождений в `BUILD.bazel` | Что даёт |
|---|---:|---|
| `rattle_library` | 971 | крейт: интерфейс, тела, MIR, объекты, экспорт |
| `rattle_binary` | 87 | приложение, связанные крейты, proof goals и исполняемый файл |
| `theorem_test` | 302 | проверка теоремы/доказательства для цели |
| `rattle_test` | 76 | тесты компилятора/языка |
| `rattle_logic` | 11 | сборка AnTT-логики, на которой стоят доказательства |
| `sh_test` | 15 | shell-проверки, например примеры и runner |

Это число **вхождений макросов** в тексте 2 046 `BUILD.bazel` (файл
`rattle/bazel/antt.BUILD.bazel` не считается `BUILD.bazel`), а не
разрешённых Bazel-целей после макросов. Индекс — `test-index.json`.

## Как сходятся три сборки

```mermaid
flowchart TD
  SRC["Rattle .rt / .antt / BUILD.bazel"] --> BAZEL["Bazel: 2 046 BUILD.bazel"]
  BAZEL --> RL["rattle_library ×971"]
  BAZEL --> RB["rattle_binary ×87"]
  BAZEL --> TT["theorem_test ×302 / rattle_test ×76"]
  RL --> ART["interface, MIR, bodies, exports, objects"]
  RB --> ELF["ELF x86-64 Linux"]
  TT --> VERD["proof / verdict"]
  CARGO["Cargo workspace: 26 packages"] --> ANTT["antt + antt-core"]
  ANTT -->|"bazel/antt.BUILD.bazel"| BAZEL
  LAKE["Lake: x86-model"] --> X86L["Lean: x86, x86-user, x86-run, x86-demo"]
  X86L -->|"AnTT-копия модели"| BAZEL
  LAKE --> X86R["x86-run на x86-64 Linux"]
  ELF --> VERD
```

> **Объяснение по Фейнману.**
> **Что происходит.** Bazel владеет межфайловой инкрементальностью Rattle:
> каждый `rattle_library` выпускает несколько артефактов, а `theorem_test`
> проверяет получившиеся доказательства. AnTT собирается своим Cargo и
> подключается к Rattle через отдельное правило; x86-model собирается Lake,
> причём Lean-runner существует только на x86-64 Linux. **Почему так.**
> Один файл Rattle-крейта не является единицей компиляции: для зависимого
> пакета нужны интерфейс, MIR, generic-тела и доказательные условия. Если
> хранить только объектники, нельзя будет доказать, что инлайн из чужого
> тела сохраняет контракт. Cargo и Lake уместны для независимых проектов,
> но общую границу доказательств удерживает один Bazel-граф. **Аналогия.**
> Это конвейер с разными цехами: детали можно делать на разных станках, но
> на сборку они приходят с одинаковыми чертежами и бирками. **Привязка к коду.**
> `CrateInfo` — [source:rattle/bazel/rules.bzl::CrateInfo];
> `rattle_library` — [source:rattle/bazel/rules.bzl::def rattle_library];
> `theorem_test` — [source:rattle/tests/defs.bzl::def theorem_test];
> корневой модуль Rattle — [source:rattle/MODULE.bazel::module(name = "rattle")];
> Lake-манифест — [source:x86-model/lakefile.lean::package «x86-model»].

## Инкрементальность: кто за что отвечает

- **Bazel** — единицы между файлами и крейтами: какие интерфейсы изменились,
  какие крейты пересобрать, какие proof-цели запустить. `--define checked=off`
  и `unproved` тропы дают сборку без части доказательств — её нельзя считать
  verified.
- **AnTT** — собственный кеш групп объявлений и записей о прочитанных
  интерфейсах/телах (см. [[AnTT Cache and Parallel Checking]]). Этот кеш
  уменьшает работу внутри повторной проверки, но **не заменяет** Bazel.
- **Rattle driver** — квери-граф `Key → Value` внутри одного крейта; он
  переиспользует уже посчитанные MIR, layout и заголовки после правки.
- **Cargo** — сборка AnTT-пакетов; `bazel/antt.BUILD.bazel` упаковывает их
  в форму, понятную Rattle. Точная версия Rust закреплена в `MODULE.bazel`
  (`nightly/2026-08-15`), а AnTT — в `rust-toolchain.toml`.

## Где доверие проходит через сборку

Threat model включает в TCB Bazel, его правила, кеши и SHA-256. Если
разрешить Bazel брать prechecked proofs, доверие расширяется до всего, что
их породило. `rattle_library` умеет не только собирать, но и проверять
доказательства; это не «ускоритель», а место, где доказательство становится
частью артефакта. В [[Bootstrap Chain]] видно, почему **отсутствие**
непроверенной сборки важно для воспроизводимости.

## Связи

- [[Home]] · [[Rattle HLD]] · [[Compilation Pipeline]]
- [[Bootstrap Chain]] · [[AnTT Architecture]] · [[Test Map]]
