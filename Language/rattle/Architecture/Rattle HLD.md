---
title: "Rattle HLD"
aliases:
  - "Rattle architecture research"
tags:
  - rattle
  - architecture
  - hld
type: overview
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "Двенадцать решений, которые объясняют форму Rattle: контракты в AnTT, доверенный фронтенд, верифицированный бэкенд и bootstrap."
---

# Rattle HLD

> **TL;DR.** Rattle — не «Rust с доказательствами в придачу», а конвейер, в котором
> контракт живёт в AnTT, смысл программы зафиксирован на MIR, а доказанный бэкенд
> переносит этот смысл на байты x86-64 Linux. Главный водораздел проходит не по
> синтаксису, а по тому, что именно мы доверяем: фронтенду, определениям и
> модели машины. Всё остальное проверяет AnTT.

## Двенадцать решений

1. **Контракт — это предикат на запуск, а не проверка в рантайме.** `requires`,
   `ensures`, `#[total]`, `#[never_panics]` и `spec` — сахар над triple в AnTT.
   Контракт не исполняется; он порождает цель доказательства.
2. **Нижняя точка доверия — MIR, а не исходный Rust-подобный текст.** Семантика
   MIR определена в `logic/semantics`; контракты доказываются именно о MIR.
   Компилятор из исходника в MIR считается доверенным и не проверяется целиком.
3. **Кодогенерация доказывается относительно MIR.** Три генератора и три
   пресета разделяют одну ABI, один линкер и одну теорему `IsBuiltFrom`.
4. **Доказательство доводится до исполняемого файла.** `IsCompiledFrom` говорит,
   что каждый честный запуск ELF соответствует запуску MIR на модели x86-64 и
   Linux, включая системные вызовы и завершение.
5. **Небезопасный код не исключение из правила.** `unsafe` проверяется той же
   логикой; программа без foreign code не имеет undefined behavior при условии
   верной доверенной базы.
6. **Foreign code — граница аксиом.** Контракт C-функции становится аксиомой;
   одна ложная аксиома обнуляет гарантии, а бэкенд для такого кода уже не
   покрывается теоремой.
7. **Границы гарантий сформулированы явно.** Переполнение стека/кучи, время,
   память, side channels и завершение при нечестном планировщике — отдельные
   оговорки, а не «доказано всё».
8. **Синтаксис и типы — часть доверенного фронтенда.** Парсер, разрешение имён,
   вывод типов, проверка заимствований, lowering и чтение контрактов должны
   компилировать тот MIR, о котором потом доказывается теорема.
9. **Проверка отделена от поиска доказательства.** Borrow checker и генератор
   целей не доверяются: их вывод проверяет AnTT. Пользовательские тактики тоже
   не входят в ядро доверия.
10. **AnTT — самостоятельный proof assistant, а не библиотека для одной Rattle.**
    У него два ядра, свой elaborator, тактики, кеш и отдельная модель доверия.
11. **Инкрементальность прошита в несколько слоёв.** Драйвер компилятора —
    query engine по `Key`; AnTT кеширует группы объявлений и читает зависимости
    по записанным чтениям; Bazel владеет межфайловой инкрементальностью.
12. **Bootstrap замыкает доверие на AnTT.** Компилятор написан на Rattle и
    поднимается из AnTT-реализации; четыре стадии self-host и побайтовое
    сравнение двух O3-сборок дают воспроизводимый, но не «доказанный» бинарник.

## Один взгляд на систему

```mermaid
flowchart TB
  SRC["Rattle source: .rt, specs/, proofs/"] --> FE["Frontend: syntax → resolve → types → typeck → elaborate → borrowck → lower"]
  FE --> MIR["MIR: предмет контрактов"]
  MIR --> LOGIC["Rattle logic в AnTT: triple, ownership, separation logic"]
  LOGIC --> VER["IsVerified: контракт main доказан для MIR"]
  MIR --> BE["Verified backend: passes → codegen → link"]
  BE --> ELF["ELF x86-64 Linux"]
  VER --> REF["IsCompiledFrom: файл делает то же, что MIR"]
  ELF --> REF
  REF --> MODEL["x86-model: Lean и AnTT семантика x86 и Linux"]
  ANTT["AnTT: kernel, elaborator, tactics"] --> LOGIC
  BOOT["AnTT → stage 1 → четыре self-host"] -.-> FE
```

> **Объяснение по Фейнману.**
> **Что происходит.** Исходник проходит через фронтенд и превращается в MIR.
> Rattle формулирует контракты как предикаты на запуски MIR и получает
> утверждение `IsVerified`. Отдельно бэкенд строит ELF и доказывает
> `IsCompiledFrom`: исполняемый файл ведёт себя не хуже, чем его MIR на модели
> x86 и Linux. AnTT проверяет обе цепочки, а bootstrap поставляет сам компилятор.
> **Почему так.** Если бы контракт доказывался о исходном тексте, любая ошибка
> парсера или lowering меняла бы смысл доказанного. Если бы бэкенд не был связан
> теоремой, доказательство терялось бы при кодогенерации. Поэтому в архитектуре
> два независимых утверждения и одна общая точка — MIR. **Аналогия.** Это
> бухгалтерия с двумя подписями: первая подтверждает, что опись соответствует
> складу, вторая — что отгрузка совпадает с описью; сама опись лежит в середине.
> **Привязка к коду.** `IsVerified` — [source:rattle/logic/guarantees/src/Verified.antt::IsVerified];
> `IsCompiledFrom` — [source:rattle/compiler/backend/refinement/linux/specs/Executable.antt::IsCompiledFrom];
> общий строительный контракт — [source:rattle/compiler/backend/codegen/specs/Program.antt::IsBuiltFrom].
> Вход драйвера — [source:rattle/compiler/driver/src/query.rt::Key].

## Навигация по коду

Для чтения самого контура полезна LSP-навигация: `antt lsp --stdio`
уже работает для AnTT (диагностика, semantic tokens, hover, definition,
formatting). Для `.rt` отдельного сервера нет: его проектная архитектура —
тонкий `rattle lsp` над `rattle_ide::Analysis` и живым `driver::Session`.
LSP остаётся tooling вне trusted base; навигация не подтверждает
корректность программы. Подробно — [[LSP and Code Navigation]].

## Что читать дальше

- [[System Overview and Three Artifacts]] — три проекта одним взглядом.
- [[Compilation Pipeline]] — путь `.rt` до MIR и доказательства.
- [[Contracts and Proof Architecture]] — как контракт становится целью.
- [[Verified Backend and Refinement]] — как MIR становится ELF.
- [[Bootstrap Chain]] — от Cargo до самопересборки.
- [[Trusted Base and Threat Model]] — что именно считается доверенным.
- [[AnTT Architecture]] и [[x86 Model Architecture]] — две опоры.
- [[LSP and Code Navigation]] — `antt lsp` сейчас и проект `rattle lsp`.
- [[Code Index]] — числа и машинные индексы.

## Связи

- [[Home]] — карта контента.
- [[Method and Evidence]] — метод и ограничения снимка.
- [[Rattle Borrow Checking and Lifetimes]] — линейность, Drop/Copy, borrow checker и lifetimes.
- [[Rattle Effects and Totality]] — proof obligations операторов, abort, потоки и границы вердикта.
