---
name: rattle
description: "Используй при чтении, объяснении или ревью кода Rattle в reference_Language/rattle-main (research preview: 59 147 записей, 684,9 МБ): Rust-подобный язык с контрактами на AnTT, формальной семантикой MIR, verified backend до x86-64 Linux, proof assistant AnTT с двумя ядрами и Lean/AnTT моделью x86/Linux. Навигация по вики Language/rattle (49 заметок, 50 Mermaid, 266 цитат): HLD, pipeline, proof architecture, bootstrap, TCB, AnTT-кеш и параллелизм; AST-слой .antt/.rs/.rt и AST Graph Index; LSP-навигация (antt lsp; проект rattle lsp). Публичный сайт RATTLE ARCH (rattle_arch): категории, статические заметки, JSON-LD/OG, живой граф."
---

# Rattle — язык с контрактами, MIR, AnTT и моделью x86/Linux

Rattle — research preview Anthropic (2026): Rust-подобный системный язык, где
`requires`/`ensures` пишутся на AnTT, смысл программы закреплён на MIR, а
доказанный backend переносит контракт до ELF x86-64 Linux.

- Снимок (read-only): `/Volumes/Kingston/Wiki_Arch/reference_Language/rattle-main`
- Вики: `/Volumes/Kingston/Wiki_Arch/Language/rattle/Home.md`
- Точка чтения: `Architecture/Rattle HLD.md` → `Architecture/Compilation Pipeline.md`
  → `Architecture/Contracts and Proof Architecture.md` →
  `Architecture/Verified Backend and Refinement.md` → `Architecture/Trusted Base and Threat Model.md`.
- Граница знания: снимок без `.git`, сборка и тесты **не запускались**;
  датировка — по mtime (2026-12-17).
- Публичный сайт: <https://yunusovt983-art.github.io/rattle_arch/> · repo:
  `yunusovt983-art/rattle_arch` · локальная копия: `Language/rattle_arch_site/`.
  Карта — `atlas.html`, пять категорий и 47 статических `note-<slug>.html`.
  Сборка: `python3 Language/rattle_arch_site/build_site.py`; тема — `assets/theme-light.css`.

## Когда использовать

- Объяснить, что такое Rattle и чем он отличается от Rust/Verus/Lean.
- Найти, где в компиляторе идёт syntax → resolve → types/typeck → elaborate →
  borrowck → lower → MIR и кто отвечает за каждый шаг.
- Разобрать, как контракт превращается в цель, кто генерирует proof terms,
  что проверяет AnTT и почему borrow checker/prover не входят в TCB.
- Понять, как `IsVerified` переносится на ELF через `IsBuiltFrom` /
  `IsCompiledFrom`, и что именно говорит эта теорема.
- Найти архитектуру AnTT, его два ядра, кеш и параллельную проверку.
- Объяснить модель x86/Linux, `UserMachine`, `World`, `x86-run`, `x86-demo`.
- Проверить число, граф модулей/крейтов, утверждение README или границу
  гарантии по `[source:...]`.
- Посмотреть форму кода по AST: `.antt` 112,5 млн узлов, `.rs` 15,3 млн
  узлов, `.rt` 9,88 млн токенов; см. `Indexes/AST Index.md` и
  `Indexes/AST Deep Index.md` и `Indexes/Rattle Function Index.md`.
- Понять LSP-навигацию: `antt lsp` уже работает для `.antt`; для `.rt`
  сервера нет — проект поверх `Session` и `Key → Value` описан в
  `Architecture/LSP and Code Navigation.md`.

Не использовать для: **написания/исправления кода Rattle и AnTT** — сначала
читайте языковые skills самого снимка:
`reference_Language/rattle-main/skills/rattle/SKILL.md` и
`reference_Language/rattle-main/skills/antt/SKILL.md`. Этот скилл —
архитектурный навигатор. Обслуживание вики — `rattle-wiki`; общая
методология — `wiki-arch`.

## Архитектура за минуту

```
Rattle source (.rt, specs/, proofs/)
        │  syntax → resolve → types/typeck → elaborate → borrowck → lower
        ▼
       MIR ───────────────► IsVerified (claim для main)
        │                         │
        │ passes → codegen → link ▼
        └────────────────────► ELF x86-64 Linux
                                   │
                         IsCompiledFrom (теорема бэкенда)
                                   │
                        x86-model: Lean/AnTT модель x86 и Linux
```

Три независимых артефакта в одном снимке:

| Артефакт | Масштаб | Роль |
|---|---:|---|
| `rattle/` | 33 725 файлов, 210,4 МБ | язык, компилятор, программа-логика, stdlib, примеры |
| `antt/` | 24 028 файлов, 463,3 МБ | AnTT: elaborator, terms, два ядра, тактики, кеш |
| `x86-model/` | 1 384 файла, 11,1 МБ | модели x86 и Linux-процессов в Lean и AnTT, runner и demo |

Всего: **59 147 записей** (57 870 файлов + 1 277 symlink), **684,9 МБ**,
**13 218 788** текстовых строк. В `antt/mathlib` — 11 489 файлов / 380,3 МБ
перевода Mathlib; это не ядро proof assistant.

## Ключевые опоры

| Тема | Начать здесь | Что помнить |
|---|---|---|
| HLD | `Language/rattle/Architecture/Rattle HLD.md` | 12 решений: контракт-предикат, MIR как граница, proof-checked backend, bootstrap, TCB |
| Pipeline | `Architecture/Compilation Pipeline.md`; `rattle/compiler/driver/src/query.rt::Key` | драйвер — квери-граф `Key → Value`; frontend доверен до MIR |
| Контракты | `Architecture/Contracts and Proof Architecture.md`; `rattle/compiler/proving/statements/README.md` | `requires`/`ensures` — сахар над `Spec`; `partial`/`total`; цели `NAME-needs` |
| MIR | `Architecture/MIR Semantics and Program Logic.md`; `rattle/logic/semantics` | функция = дерево выборов/операций/вызовов; машина, `History`, `World`, fairness |
| Владение | `Deep Dives/Rattle Borrow Checking and Lifetimes.md`; `rattle/compiler/borrowck/README.md` | linear по умолчанию; Drop affine, Copy; путь-чувствителен только проваленный заём; lifetimes — flat list + witnesses; без рекурсии; borrowck не доверяется |
| Эффекты | `Deep Dives/Rattle Effects and Totality.md`; `rattle/docs/THREAT_MODEL.md` | операторы → proof obligations; abort без unwind; Mutex<T, Leveled>; pin/async; SIMD; total — только при fair run и ответах Linux |
| Backend | `Architecture/Verified Backend and Refinement.md`; `compiler/backend` | `Dev`/`O3`/`Baseline`; quick/optimizing/baseline; `IsBuiltFrom`; object-сборки вне теоремы |
| Bootstrap | `Architecture/Bootstrap Chain.md`; `rattle/bootstrap.sh` | 0 Cargo → 1 AnTT → 2 полный → 3 dev → 4 O3 → 5 O3; stage 4 = stage 5 байт в байт |
| TCB | `Architecture/Trusted Base and Threat Model.md`; `rattle/docs/THREAT_MODEL.md` | trust boundary; известные holes; foreign code = аксиома; frontend доверен |
| AnTT | `Architecture/AnTT Architecture.md`; `antt/crates`, `antt/kernels` | 26 пакетов, 52 ребра; `antt-elab` доминирует; `antt-judge` — отдельное ядро; есть proved-ядро |
| Кеш AnTT | `Deep Dives/AnTT Cache and Parallel Checking.md`; `antt/docs/parallelism.md` | реален кеш **групп объявлений**; per-definition verdict cache — проект, не построен |
| x86 | `Architecture/x86 Model Architecture.md`, `Deep Dives/x86 User Machine and Runner.md` | `UserMachine`, `World`, `Allocator`, `Reached`, `CompilerCorrect`; claim tested, not proved |
| Сборка | `Architecture/Build System and Bazel Architecture.md` | У Rattle 2 046 `BUILD.bazel`; 971 `rattle_library`, 87 `rattle_binary`, 302 `theorem_test`; AnTT — Cargo, x86 — Lake |
| Навигация | `Architecture/LSP and Code Navigation.md` | `antt lsp --stdio` для `.antt`/`.core.antt`; для `.rt` — проект `rattle_ide::Analysis` + `Session`; LSP вне TCB |

## Что именно доказано — формулировать точно

- **`IsVerified`** (`rattle/logic/guarantees/src/Verified.antt`) — утверждение
  о **MIR**: типы, загрузка, `IsCorrectForAllInputs`, контракт `main`.
- **`IsBuiltFrom`** (`rattle/compiler/backend/codegen/specs/Program.antt`) —
  связывает `IsVerified` с байтами: `meets` переносит claim, а `is_compiled`
  при `Closed.IsClosed` даёт `IsCompiledFrom`.
- **`IsCompiledFrom`** (`rattle/compiler/backend/refinement/linux/specs/Executable.antt`) —
  ELF x86-64 Linux ведёт себя как MIR на модели машины.
- **В TCB**: AnTT, frontend до MIR, определения логики, `x86-model`, драйвер,
  Bazel/кеш, `rattle`-бинарник. Borrow checker, proof generator, тактики и
  оптимизатор не доверяются: их вывод проверяется.
- **Оговорки**: переполнение стека/кучи допускается; время, память и
  side-channels вне claim; `#[total]` требует fair run и возвращающихся
  syscall; только x86-64 Linux; `unproved`-сборка и object-шаги без verdict
  не покрываются общей теоремой; `asm fn`/foreign code имеют отдельные формы.
- **Кеш AnTT — доверенная часть**; для чистой проверки — пустой кеш или
  `--no-cache`; `antt-core` может отдельно перепроверить proved-ядром.
- **Frontend** известен silent miscompiles; доказательство относится к тому
  MIR, который он выдал, а не к авторскому намерению.

- **Архитектура ≠ обратная функция.** `IsVerified`/`IsCompiledFrom` доказывают
  refinement до MIR/ELF, а не обратимость `AST/UML → исходник`. Генерация
  из контракта — синтез с доказательством; «обратное» к абстракции — секция
  `R(G(a))=a` лишь для канонического подмножества, не `G(R(c))=c`. См.
  `skills/wiki-arch`, раздел «Архитектура ↔ код: обратимость и её границы».

## Числа и ловушки

| Показатель | Значение |
|---|---:|
| записей / файлов / symlink | 59 147 / 57 870 / 1 277 |
| байт | 684 907 791 |
| текстовых строк | 13 218 788 |
| code-строк по расширениям | 12 340 213 |
| AnTT Cargo-пакеты / внутренние рёбра | 26 / 52 |
| `.antt` / `.rs` / `.rt` / `.lean` файлов | 41 355 / 2 057 / 8 002 / 689 |
| `.rt` токенов / `fn`-токенов / тел с `{}` | 9 879 742 / 78 915 / 76 426 |

- `code_lines` включает комментарии, tests, proofs, `mathlib`, fixtures и
  `third_party`; это не «LOC ядра».
- **Не путайте**: `compiler/backend` — 2,3 млн строк (включая `.antt`
  доказательства), `antt-elab` — 649 872 Rust-строки, `antt-judge` — 23 174.
  Разные границы и языки.
- **Документация vs измерение**: `antt/docs/overview.md` пишет 2 423 accept
  и 1 928 reject, а подсчёт `-- expect:` в фикстурах — 2 406 accept и
  1 927 reject. В вики зафиксировано измеренное значение; 4 333 строки
  `-- expect:` — не результат прогона.
- 934 `#[test]`-атрибута (выбранные счётчики `ast-index.json`) и 302
  `theorem_test` — объявления, а не успешные тесты. Сборка/тесты не
  запускались; bootstrap требует 4–6 часов, 32 GiB RAM и x86-64 Linux.
- **Глубокий `.rt`-слой.** 76 426 тел с `{}` из 78 915 `fn`-токенов:
  2 488 объявлений без тела, 1 `unmatched`; медиана 9 строк, 31,85 % тел
  ≤5 строк, 76 ≥100; production 51 012, test 19 259. Топ production по
  строкам: `op` 282, `render` 236, `pair` 210, `whole` 208, `go_on` 192,
  `layer_theorem` 184. **Обязательно** пропустить `requires`/`ensures`-
  блоки перед телом (см. `Research/Function Span Correction.md`); первый
  наивный проход считал их телом и давал 76 895 и медиану 3.
  `Indexes/Rattle Function Index.md` и `deep-index.json` — источник.
- `contract_by_group` — **частотность** слов `requires`/`ensures`, не
  proof obligations; 69 162 из 71 055 лежат внутри распознанных тел.
  Счётчики `.rt` после исправления escape-aware scanner: **9 879 742**
  токена и **78 915** `fn` (было 9 863 087 / 78 903); ранние числа —
  исторический срез, см. `Research/Deeper Pass Review.md`.
- **AST Graph Index** (`ast-graph-index.json`): 563 671 call_expression
  Rust-хоста AnTT; 79,5 % имён есть локально, но только 10,1 % однозначны
  по имени; 3 702 impl-блока у 1 153 inherent-типов, `El` — 69 файлов,
  `Machine` — 49. Это census, **не** semantic call graph; см.
  `Indexes/AST Graph Index.md` и `index_graph.py`.
- `x86-model/x86-examples` — 889 строк, почти всё скрипты/README; не считайте
  его пустым или крупным `antt`-модулем.
- `.DS_Store` исключён; symlink'и не следуются, их 1 277 (manifest хеширует
  цель symlink'а). `antt/mathlib` — отдельная корзина.
- **LSP ≠ верификация.** `antt lsp` поддерживает `.antt`/`.core.antt`; для
  `.rt` сервера в снимке нет. `Key::Mentions` — зависимости MIR, не
  references; AST-индекс не заменяет LSP. См.
  `Architecture/LSP and Code Navigation.md`.

## Куда идти дальше

- Числа и методика: `Language/rattle/Indexes/Code Index.md`,
  `Research/Method and Evidence.md`.
- Глубокий слой: `Indexes/Rattle Function Index.md` (размеры тел, топы,
  плотность контрактных слов), `Deep Dives/Rattle Borrow Checking and Lifetimes.md`,
  `Deep Dives/Rattle Effects and Totality.md`, `Research/Deeper Pass Review.md`,
  `Indexes/AST Graph Index.md` и `Research/Function Span Correction.md`.
- Числа по модулям: `Indexes/Rattle Module Map.md`;
  AnTT-пакеты: `Indexes/AnTT Crate Map.md`;
  логика: `Indexes/Logic Library Map.md`.
- Проверки: `Indexes/Test Map.md`; ограничения:
  `Research/Open Questions and Limits.md`.
- Рабочие артефакты: `Language/rattle/.workflow/rattle-architecture/`
  (`code-index.json`, `validation-report.json`, скрипты).
- Навигация по коду: `Architecture/LSP and Code Navigation.md`; внешние
  источники и проверка целей — `Research/Rattle Architecture Source Audit.md`.
- Правка/расширение вики: скилл `rattle-wiki`.

## Связи

- `rattle-wiki` — поддержка `Language/rattle` и его линтеров.
- `wiki-arch` — общая методология архитектурной вики.
- `hyperframes` — предыдущий проект-эталон того же формата.
- Языковые skills снимка: `reference_Language/rattle-main/skills/rattle/`
  (`.rt`) и `.../skills/antt/` (`.antt`).
