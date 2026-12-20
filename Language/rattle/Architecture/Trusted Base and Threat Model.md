---
title: "Trusted Base and Threat Model"
aliases:
  - "Rattle threat model"
tags:
  - rattle
  - architecture
  - trust
type: architecture
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "Что Rattle доказывает при корректной TCB, что в неё входит, почему borrow checker и prover не доверяются и где заканчиваются гарантии."
---

# Trusted Base and Threat Model

> **TL;DR.** «Rattle verified» означает: **если** верна доверенная база,
> проверенный исполняемый файл не имеет undefined behavior и выполняет
> контракт `main`. В TCB входят AnTT, фронтенд до MIR, определения логики,
> модель x86/Linux, драйвер и способ сборки. Borrow checker и proof generator
> не доверяются, потому что их работу проверяет AnTT. Гарантия не покрывает
> время, память, side channels, внешние C-функции и ошибки самого железа.

## Что обещает проверенная сборка

При корректной TCB каждый запуск verified executable:

- не имеет undefined behavior при любом входе и любом расписании потоков;
- соблюдает контракт `main`, включая отсутствие паники, если он это обещает;
- завершается, если `main` помечен `#[total]`, нет голодания потоков и Linux
  отвечает на системные вызовы. (Системный вызов может блокироваться.)

Но гарантия не отменяет исчерпание стека, кучи или потоков; бэкенд допускает
переполнение стека на любом вызове. Программа, которая сразу упала по
переполнению, формально удовлетворяет любому `ensures`. Время, объём памяти и
side channels вне утверждения; IO-контракт описывает запросы, а не конечный
эффект файла. См. [source:rattle/docs/THREAT_MODEL.md::What a verified build guarantees].

## Карта доверия

```mermaid
flowchart TB
  subgraph TCB["Доверенная база: нужно принять до доказательства"]
    FE["Фронтенд: source → MIR, чтение контрактов"]
    DEF["Определения: MIR semantics, logic, theorems, stdlib contracts"]
    ANTT["AnTT: kernel, elaborator, cache, интерфейс"]
    MODEL["Модель x86-64 и Linux"]
    DRV["Driver, Bazel, SHA-256, кеш"]
    BIN["rattle + AnTT + musl"]
  end
  subgraph CHECKED["Проверяется, поэтому не в TCB"]
    BC["borrow checker"]
    GEN["proof generator"]
    OPT["backend proofs / оптимизации"]
  end
  FE --> BC
  BC --> GEN
  GEN --> ANTT
  DEF --> ANTT
  ANTT --> VER["IsVerified"]
  VER --> OPT
  OPT --> MODEL
  MODEL --> GUAR["Гарантия исполняемого файла"]
  DRV --> BUILD["сборка и запуск доказательств"]
  BUILD --> GUAR
```

> **Объяснение по Фейнману.**
> **Что происходит.** Верхняя часть схемы — то, чему мы верим без
> доказательства: как исходник превращается в MIR и что означает MIR. AnTT
> проверяет цели, созданные borrow checker и prover. Затем доказанный бэкенд
> связывает MIR с ELF, а модель x86/Linux — с реальной машиной. Если любая
> часть доверенной базы неверна, вся гарантия рушится, даже если все
> превращения термов выглядели корректно. **Почему так.** Чем больше кода
> обязано быть безупречным без проверки, тем меньше смысла в сертификате.
> Поэтому сложные, но проверяемые компоненты (borrow checker, генератор
> доказательств, оптимизатор) вынесены из TCB, а минимально необходимое —
> семантика и ядро — остаётся. **Аналогия.** Это паспортный контроль: подпись
> на документе проверяет отдельный офицер, но само правило, по которому
> документ считается действительным, не проверяется на месте. **Привязка к
> коду.** `IsVerified` — [source:rattle/logic/guarantees/src/Verified.antt::IsVerified];
> его перенос на ELF — [source:rattle/compiler/backend/refinement/linux/specs/Executable.antt::IsCompiledFrom];
> список доверенного — [source:rattle/docs/THREAT_MODEL.md::What is trusted].

## Где именно заканчиваются гарантии

| Ситуация | Что происходит |
|---|---|
| `unsafe` без foreign code | проверяется той же логикой; unsafe не исключение |
| foreign/C-код | контракт становится аксиомой; теорема о бэкенде не покрывает такой код |
| `asm fn` | есть отдельная форма `IsVerifiedWith`; доказанность меняется |
| `#[total]` при блокирующем syscall | total-код не делает IO, иначе контракт не выполняется |
| resource exhaustion | допускается как abort; не считается undefined behavior |
| внешние аксиомы | печатаются; ложная аксиома уничтожает гарантии |
| старая копия proof/caches | известный класс дыр: нужен чистый кеш или `--no-cache` |
| бэкенд без verdict / объектные шаги | отдельная сборка не покрывается общим утверждением |

Ключевой known-hole из README: «The front end's correctness is best effort, and
it silently miscompiles some programs». Это не bug в доказательстве, а честно
названная граница: доказательство относится к MIR, а не к тому, что автор
имел в виду. [source:rattle/docs/THREAT_MODEL.md::Known bugs in the front end]

## Почему это важно для LLM-вики

Термины «verified», «proven» и «tested» здесь не синонимы. В заметках
[[Backend Refinement]] и [[AnTT Architecture]] они разведены: формальная
теорема, проверенный код ядра и проверка на чипах — три разных уровня
свидетельства. Нельзя сокращать это до «Rattle всё доказал»: сама модель
машины, реализация AnTT и bootstrap-бинарник остаются вне математической
гарантии.

## Связи

- [[Home]] · [[Rattle HLD]] · [[Trusted Base]]
- [[MIR Semantics and Program Logic]] · [[Verified Backend and Refinement]]
- [[Bootstrap Chain]] · [[Open Questions and Limits]]
