---
title: "Proof Generation and Checking"
aliases:
  - "Rattle proof generation"
tags:
  - rattle
  - deepdive
  - verification
type: deepdive
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "Derivation выбирает правила владения, proof-terms строит цели NAME-needs, автор пишет proof terms, AnTT проверяет, а contracts связывают крейты в IsVerified."
---

# Proof Generation and Checking

> **TL;DR.** `proving` не ищет доказательство за автора и не является
> доверенным. Он превращает ответ borrow checker'а в derivation, из неё — в
> именованные цели (`NAME-needs`, `NAME-GOAL-goal`) и в терм, который
> ссылается на леммы `logic/typing`. Автор заполняет эти цели в `proofs/`
> (тактикой или вручную), AnTT проверяет получившийся терм, а `contracts`
> и `guarantees` связывают проверенные функции в теорему `IsVerified`.

## Кто участвует

| Компонент | Вход | Выход | Доверие |
|---|---|---|---|
| `derivation` | типизированное тело + ответ `borrowck` | правила владения с именами целей | нет |
| `proof-terms` | derivation + ответы на цели | терм `NAME-lemma` и цели `NAME-needs` | нет |
| `logic/checker` | derivation | проверка вычислением; ownership-часть | в логике |
| `logic/typing`, `sep`, `ownership` | формулы | правила и леммы | определения — TCB |
| `proofs/*.antt` | цели | терм нужного типа | проверяется |
| AnTT kernel | терм + тип | yes/no/limit | да, TCB |
| `contracts` | леммы функций | linking и adequacy | проверяется |
| `guarantees` | связанная программа | `IsVerified` | определение TCB |

`derivation` «выбирает правила типизации, которые доказывают тело, и
называет их цели» — [source:rattle/compiler/proving/derivation/src/lib.rt::Chooses the typing rules].
`proof-terms` «строит цели функции и терм, который доказывает функцию из
них» — [source:rattle/compiler/proving/proof-terms/src/lib.rt::Builds a function's goals].
AnTT проверяет результат, поэтому ни `derivation`, ни `proof-terms` не
доверяются.

## От тела к доказанной лемме

```mermaid
flowchart TD
  BODY["typed body + ответ borrowck"] --> DER["derivation\nправила владения"]
  DER --> GOALS["proof-terms\nNAME-needs / NAME-GOAL-goal"]
  GOALS --> AUTHOR["proofs/*.antt\nтактика или ручной терм"]
  AUTHOR --> TERM["NAME-lemma\nтерм типа needs"]
  TERM --> KERNEL["AnTT kernel"]
  KERNEL --> CHECKED["проверенная лемма функции"]
  DER --> CHECKER["logic/checker\nвычисление ownership"]
  CHECKER --> CHECKED
  CHECKED --> LINK["contracts: linking + adequacy"]
  LINK --> VER["IsVerified"]
  MAIN["Claim для main"] --> VER
```

> **Объяснение по Фейнману.**
> **Что происходит.** Из тела и разбора займов derivation выбирает, какое
> правило логики применимо на каждом шаге. `proof-terms` собирает из этого
> запись целей: одна цель требует, например, «результат удовлетворяет
> `ensures`», другая — «индекс < длины». Автор даёт доказательство в
> `proofs/`, обычно через `grind_qf`/`omega` или готовую лемму. AnTT
> проверяет тип получившегося терма. Затем `contracts` связывает
> проверенные леммы: вызов может использовать контракт вызываемого, но не
> его тело. **Почему так.** Если бы генератор целей был доверенным, он мог
> бы пропустить самую трудную цель; если бы тело было видно при каждом
> вызове, доказательства пришлось бы перепроверять по всему графу вызовов.
> Отдельные цели и отдельные леммы дают и проверяемость, и модульность.
> **Аналогия.** Учёный обязан заполнить заранее выданный бланк с вопросами;
> коллеги могут ссылаться на его опубликованный результат, но не обязаны
> воспроизводить весь эксперимент. **Привязка к коду.** `prover` —
> [source:rattle/compiler/proving/prover/src/lib.rt::Has antt check a program];
> `NAME-needs` — [source:rattle/compiler/proving/proof-terms/README.md::NAME-needs];
> главная теорема — [source:rattle/logic/guarantees/src/Verified.antt::IsVerified].

## Ответы и тактики

`proofs/Lib.antt` может задать `default_tactic = auto`; без этого никакая
тактика не запускается сама. Ответом может быть:

- вся функция `pub f {𝓁} : f-needs {𝓁}`;
- одна цель `pub f-GOAL {𝓁} : f-GOAL-goal {𝓁}`;
- `f-by_hand : goals.f` для ручного separation-logic доказательства;
- `?` в незаполненной части: компилятор печатает цель и контекст.

Отдельные конструкции имеют собственные имена целей: `loop-i-smaller`,
`loop-i-finite`, `overflow_add-sum`, `nonzero_div-q`, `in_bounds-a`.
Инвариант и measure кладутся в `proofs/Invariants.antt`; `prove! { ... }`
добавляет цель, видимую последующим проверкам. См. `derivation/README.md`,
раздел «Goals».

## Проверка крейтов и программы

`prover` проходит шаги: **Contracts** проверяет заголовки и `specs/`;
**Theorem** — тела и `proofs/` против контрактов; **Typing** — что MIR
проходит type checker; **Verdict** — что теоремы крейтов сходятся и `main`
соблюдает claim. Только контракты переходят от одного крейта к другому,
поэтому изменение тела/доказательства требует перепроверки этого крейта, а
не всех его потребителей. Это масштабирование — не косметика: оно
опирается на явную границу `contracts`/`guarantees`.

## Что остаётся на потом

- Цели бывают очень большими; proof terms режутся на `let` и cite-ы, но
  автоматика не обязана их решить.
- Не все утверждения о программе выражаются одним `IsVerified`: `asm fn` и
  foreign code имеют отдельные формы, а `typing` крейта и `verdict` — разные
  шаги.
- Кеш и переиспользование доказательств обсуждаются отдельно в
  [[AnTT Cache and Parallel Checking]]; сказанное там относится к AnTT, а
  не к тактикам Rattle.

## Связи

- [[Home]] · [[Contracts and Proof Architecture]] · [[MIR Semantics and Program Logic]]
- [[AnTT Architecture]] · [[Trusted Base and Threat Model]]
