---
title: "Contract and Triple"
aliases:
  - "Rattle contract"
  - "Rattle triple"
tags:
  - rattle
  - concept
  - verification
type: concept
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "Контракт Rattle — один предикат на запуск MIR; triple соединяет предпосылку, разрешённые эффекты и постусловие, а requires/ensures — его синтаксический сахар."
---

# Contract and Triple

> **TL;DR.** Контракт — не набор проверок времени исполнения, а
> математическое утверждение о запуске. `requires` задаёт предусловие,
> `ensures` — постусловие, `#[total]` добавляет завершение, `#[never_panics]`
> — отсутствие паники. Внутри всё это сворачивается в `Spec` — предикат на
> запуск; один из его конъюнктов и есть triple.

## Анатомия triple

Тройка `partial allows pre run post` означает:

- из `pre` (предусловия) следует, что запуск не делает undefined behavior;
- он делает только операции, разрешённые `allows` (паника, syscall, spawn,
  allocation и т. д.);
- если он возвращается, результат удовлетворяет `post`.

`total` добавляет завершение (при fair run и возвращающихся системных
вызовах), `total_if` — завершение при дополнительном условии. В одной
`Spec` может быть несколько triple'ов: вызов выбирает нужный ghost-аргументом
`triple`. `requires`/`ensures` — сахар для частного случая, а
`#[total]`/`#[never_panics]`/`#[unconfined]` — для частых сочетаний.

Определения: `Contract` — [source:rattle/logic/specs/src/Forms/Picking.antt::Contract];
`Claim` программы — [source:rattle/logic/guarantees/src/Guarantee.antt::Claim];
`IsVerified` — [source:rattle/logic/guarantees/src/Verified.antt::IsVerified].

## Как это связано с телом

```mermaid
flowchart LR
  PRE["requires\nпредусловие"] --> TR["triple\npartial / total"]
  ALLOW["allowed effects\npanic, io, spawn…"] --> TR
  POST["ensures\nпостусловие"] --> TR
  TR --> SPEC["Spec: предикат на run"]
  SPEC --> OBL["цели доказательства\nдля тела и вызовов"]
  OBL --> TERM["AnTT proof term"]
  TERM --> KERNEL["kernel check"]
  KERNEL --> USE["caller может использовать post"]
```

> **Объяснение по Фейнману.**
> **Что происходит.** Автор пишет `requires`/`ensures` или полный `spec`.
> Компилятор превращает это в предикат на запуск: при соблюдении
> предусловия запуск безопасен, укладывается в разрешённые эффекты и при
> возврате даёт обещанный результат. Для тела функции возникают цели; если
> они доказаны, вызывающий может считать `ensures` истинным, не видя тела.
> **Почему так.** Контракт должен быть одним объектом, не зависящим от
> способа его записи: иначе `caller` и `callee` спорили бы о том, что
> доказано. Явное `allows` не даёт доказательству «просочиться» через
> панику или системный вызов. **Аналогия.** Это договор подряда: перечислены
> входные условия, что исполнитель вправе делать и что обязан сдать; заказчик
> проверяет соответствие договору, а не весь процесс работы. **Привязка к
> коду.** Сахарная форма — [source:rattle/compiler/proving/statements/README.md::The other clauses are sugar for one];
> форма triple — [source:rattle/compiler/proving/statements/README.md::partial allows pre run post];
> `IsVerified` — [source:rattle/logic/guarantees/src/Verified.antt::IsVerified].

## Некоторые следствия

- `requires` и `ensures` не существуют в runtime; нарушение предусловия
  проверяется доказательством у вызывающего, а не ветвью в коде.
- `#[total]` не означает «любой вызов безопасен»: системный вызов может
  блокироваться, поэтому total-код не делает IO. Абсолютное завершение не
  доказано для программ с внешними вызовами.
- Контракт может быть `false`-подобным и всё равно выполняться, если тело
  недостижимо: логика допускает «из лжи следует что угодно». Proof обязан
  доказать и достижимость/безопасность в пределах спецификации.
- `#[unconfined]` ослабляет ограничения: такая функция может выходить и
  делать IO; её main claim описывает обращения, а не конечный результат.
- `prove!`, loop invariant и measure не меняют runtime-поведение, но
  добавляют факты для доказательства.

## Связи

- [[Home]] · [[Contracts and Proof Architecture]] · [[MIR]]
- [[Proof Generation and Checking]] · [[Trusted Base and Threat Model]]
