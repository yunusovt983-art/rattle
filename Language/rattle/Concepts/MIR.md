---
title: "MIR"
aliases:
  - "Rattle MIR"
tags:
  - rattle
  - concept
type: concept
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "MIR — промежуточное представление Rattle с формальной семантикой, граница доверия фронтенда, предмет теорем и вход верифицированного backend."
---

# MIR

> **TL;DR.** MIR — не «ещё один IR» где-то внутри оптимизатора, а
> смысловая граница Rattle: фронтенд доверенно производит MIR, контракты
> доказываются о MIR, backend доказывает перенос свойств MIR на ELF.
> Формальная семантика MIR лежит в `logic/semantics` на AnTT, а не в коде
> компилятора.

## Что это

MIR — набор представлений, которые компилятор хранит между frontend и
backend: `Body`, `Statement`, `Place`, `Operand`, `Rvalue`, `Term`, `Ty`,
`Declaration`, `Function`, `Static`. В `compiler/mir/src/lib.rt` body —
это последовательность statements, а `Place` — путь с проекциями; значения
и типы индексируются таблицами. См.
[source:rattle/compiler/mir/src/lib.rt::Body].

Но MIR — не только структура данных. `logic/semantics` определяет:

- что значит тип, значение и layout (`language/src/Syntax.antt`, `Types.antt`);
- как состояние памяти и указатели соотносятся с блоками (`Memory.antt`);
- как операция превращается в дерево исходов (`denotation`);
- как потокá, история обращений, `World` и честность образуют `State`
  (`machine/src/Machine.antt`);
- когда запуск удовлетворяет контракту (`guarantees`).

## Место в системе

```mermaid
flowchart LR
  SRC["Rattle source"] --> FE["Frontend\n(доверенная граница до MIR)"]
  FE --> MIR["MIR\nBody / Statement / Term"]
  MIR --> SEM["logic/semantics\nTree, Memory, World, Machine"]
  SEM --> VER["IsVerified\nконтракт main"]
  MIR --> BACK["Backend\npasses → codegen → link"]
  BACK --> EXE["ELF x86-64 Linux"]
  VER --> REF["IsCompiledFrom"]
  EXE --> REF
```

> **Объяснение по Фейнману.**
> **Что происходит.** Фронтенд переводит человеческий исходник в MIR.
> После этого о MIR можно говорить строго: его семантика — дерево выборов,
> операций и вызовов, машина ведёт память и потоки, а `IsVerified`
> утверждает контракт `main` на всех запусках. Бэкенд берёт тот же MIR и
> доказывает, что ELF сохраняет эти запуски. **Почему так.** Если доказать
> контракт о Python-подобном AST, его нельзя перенести на машину без
> доверия ко всему фронтенду и оптимизатору. MIR — достаточно низкий и
> формальный уровень, чтобы о нём можно было доказывать, и достаточно
> высокий, чтобы не тащить в доказательство байты вручную. **Аналогия.** Это
> язык бухгалтерской проводки: его можно проверить по формальным правилам,
> и он остаётся одним и тем же при разных способах печати документов.
> **Привязка к коду.** `Term` — [source:rattle/logic/semantics/language/src/Syntax.antt::Term];
> `State` — [source:rattle/logic/semantics/machine/src/Machine.antt::State];
> `IsVerified` — [source:rattle/logic/guarantees/src/Verified.antt::IsVerified];
> граница доверия — [source:rattle/docs/THREAT_MODEL.md::The front end].

## Что MIR *не* делает

- Не содержит lifetimes, drop, closures, `Box`, allocator и `join` — это
  библиотеки и elaborated-код над MIR.
- Не гарантирует отсутствие fault по построению: fault — это undefined
  behavior, а abort — определённый исход с причиной.
- Не является LLVM IR; у него свой backend, проходы и доказательства.
- Не обязан совпадать с исходной программой буквально: frontend может
  оптимизировать, менять порядок drop, строить временные. Доказательство
  относится к тому MIR, который получился.

## Связи

- [[Home]] · [[Compilation Pipeline]] · [[MIR Semantics and Program Logic]]
- [[From Source to MIR]] · [[Contract and Triple]] · [[Backend Refinement]]
