---
title: "Test Map"
aliases:
  - "Rattle test map"
tags:
  - rattle
  - index
  - tests
type: index
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "Какие проверки есть в снимке: 4 333 ожидания AnTT, 935 #[test] в 158 .rt-файлах, 302 theorem_test и 23 семейства тестов Rattle; прогонов не было."
---

# Test Map

> **Важно.** Это **инвентарь объявленных проверок**, а не отчёт о
> прохождении. В снимке нет результатов запуска; мы не собирали и не
> исполняли Rattle/AnTT. Числа получены регулярным обходом файлов
> `index_code.py` → `test-index.json`.

## AnTT: фикстуры с ожидаемым вердиктом

- **4 333** файла `.antt` под `antt/fixtures/` содержат строку `-- expect:`.
- **2 406** ожиданий начинаются с `accept` (включая `accept-with-holes` и
  `accept-with-axioms`); **1 927** — с `reject`.
- Сырые каталоги: `fixtures/accept` — 1 209 файлов, `fixtures/reject` — 1 177,
  `fixtures/matches` — 3 125, `fixtures/surface` — 2 384,
  `fixtures/calls` — 128, `fixtures/native` — 100.

`docs/overview.md` в этом же снимке упоминает 2 423 accept и 1 928 reject.
Это расхождение не объяснено в документации: мой счёт — строки
`-- expect:` в файлах, а не число тестовых правил Bazel или строк отчёта.
Для вики используется **измеренное** 2 406 / 1 927 с указанной методикой.

## Rattle: где живут проверки

| Семейство под `rattle/tests/` | Файлов | Что проверяет |
|---|---:|---|
| `programs` | 863 | программы с контрактами, stdout/stderr/status |
| `library` | 757 | stdlib и контракты |
| `errors` | 573 | диагностика и отказы |
| `language` | 561 | синтаксис/типы/язык |
| `dialect` | 447 | Rust-диалект без полных контрактов |
| `prover` | 311 | цели, тактики, proof terms |
| `ffi` | 90 | foreign functions и границы аксиом |
| `first_programs` | 79 | маленькие вводные примеры |
| `arrays`, `runner`, `files`, `random` | 40–37 | отдельные группы проверок |
| `config`, `unproved`, `alignment` | 24–14 | конфигурации, отрицательные сборки, выравнивание |
| остальные (`buffer_lists`, `expansion`, `generate`, `deep`, `outside`, `main`, `rules`, `panic`) | 2–10 | узкие сценарии |

- **935** вхождений атрибута `#[test]` в **158** `.rt`-файлах.
- **325** `BUILD.bazel` в `rattle/` содержат хотя бы один тестовый макрос.
- **302** `theorem_test`, **76** `rattle_test`, **15** `sh_test` в
  `BUILD.bazel`. Важно: это вхождения макросов, а не раскрытые цели Bazel.
- В `rattle/tests` есть 754 `.stdout`, 445 `.stderr`, 97 `.status`,
  13 `.stdin` — ожидаемые потоки ввода-вывода для программных тестов.

## Примеры как большие доказательства

Пять каталогов `rattle/examples`: `exprc`, `zlib`, `ray_tracer`,
`rounding`, `chunks` — от 393 до 37 814 code-строк. Это не unit-тесты, а
полноценные проверенные программы; `exprc` и `ray_tracer` имеют README с
описанием теорем. В снимке также 60 `bench`-файлов AnTT, но бенчмарки не
являются проверками корректности.

## Как это проверяется вручную

- `antt`: `antt check DIR` (с кешем) и `antt-core` для отдельного прогона
  kernel'а; `docs/devloop.sh` описывает локальный gate. Эти команды требуют
  Rust-toolchain/сеть и x86-64 Linux для части тестов; мы их не запускали.
- `rattle`: `bazel test --define checked=off //...` для непроверенных тестов
  и `bazel test //compiler:proved //compiler:verdicts` для доказательств
  компилятора. README оценивает время в 90 и 45 минут на 12 ядрах.
- По README, один только bootstrap занимает 4–6 часов, 32 ГиБ RAM и до
  100 GiB диска для тестов; это причина, по которой снимок исследован
  статически.

## Связи

- [[Home]] · [[Code Index]] · [[Method and Evidence]]
- [[Open Questions and Limits]] · [[Build System and Bazel Architecture]]

Для разбора границ проверки CLI и исполняемого файла см. [[Exprc Proof Boundary]].
