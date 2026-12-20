---
title: "Backend Refinement"
aliases:
  - "Rattle backend refinement"
tags:
  - rattle
  - concept
  - backend
type: concept
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "Refinement в Rattle — теорема о соответствии MIR-запусков запускам ELF на модели x86/Linux; она переносит IsVerified на машинный код, но не доказывает совпадение модели с железом."
---

# Backend Refinement

> **TL;DR.** Refinement — это отношение «у каждого корректного запуска
> машинного кода есть соответствующий запуск MIR с теми же наблюдаемыми
> системными вызовами, ответами и исходом». Оно формулируется как
> `IsCompiledFrom` и применяется через `IsBuiltFrom`: если `IsVerified` даёт
> claim для MIR и MIR не может fault, тот же claim выполняется для ELF.
> Refinement **не** говорит, что модель x86/Linux адекватна реальному
> железу, и не отменяет исключений про стек, сигналы и foreign code.

## Формула в словах

Для `program`, `main`, `file` запись `IsCompiledFrom defaults program main file`
содержит условия:

- target — `x86_64`, системные вызовы — таблица Linux;
- `main` имеет сигнатуру `fn main() -> u8`;
- `file` — исполняемый ELF x86-64 без writable+executable сегментов;
- если программа `IsSafe` и запуск соответствует `IsHost`/`IsStart`, то
  исполнение `file` (`RunsAs`) соответствует запуску MIR (`launched ...`)
  на Linux-модели.

`IsBuiltFrom` связывает это с MIR-утверждением: `meets` говорит, что
`IsVerified` переносится на `file_of bytes`; `is_compiled` — что при
`Closed.IsClosed` (MIR не может fault) верно `IsCompiledFrom`.
См. [source:rattle/compiler/backend/codegen/specs/Program.antt::IsBuiltFrom],
[source:rattle/compiler/backend/refinement/linux/specs/Executable.antt::IsCompiledFrom].

## Куда ведёт соответствие

```mermaid
flowchart TB
  MIRRUN["MIR run: Tree, State, History"] --> CLAIM["Claim / IsVerified"]
  CLAIM --> BUILT["IsBuiltFrom"]
  BACK["backend passes + codegen + link"] --> BUILT
  BUILT --> COMP["IsCompiledFrom"]
  COMP --> EXERUN["ELF + Linux on x86-model: RunsAs"]
  EXERUN --> REAL["реальный Linux + чип"]
  MODEL["x86-model/CLAIM.md"] -. "tested, not proved" .-> REAL
  COMP --> LIMITS["limits: stack, signals, foreign code, memory, time"]
```

> **Объяснение по Фейнману.**
> **Что происходит.** Утверждение о MIR — «все его запуски безопасны и
> удовлетворяют контракту». Refinement добавляет мостик: каждый корректный
> машинный запуск соответствует одному из таких MIR-запусков, с теми же
> syscall-событиями и исходом. Поэтому свойство MIR переносится на ELF.
> **Почему так.** Без такого мостика доказательство остановилось бы на
> абстрактной машине; с ним оно покрывает байты при условии, что модель
> процессора и Linux верна. Refinement не должен быть двусторонним:
> реальный чип может делать больше, чем модель, и это безопасно для
> переноса свойств. **Аналогия.** Если инструкция на производстве гласит
> «изделие соответствует чертежу», то чертёж доказывает свойства изделия;
> отдельная документированная оговорка объясняет, что сам чертёж проверен
> на испытаниях, а не выведен из законов природы. **Привязка к коду.**
> [source:rattle/compiler/backend/refinement/linux/specs/Executable.antt::IsCompiledFrom];
> [source:rattle/compiler/backend/codegen/specs/Program.antt::IsBuiltFrom];
> [source:rattle/logic/guarantees/src/Verified.antt::IsVerified].

## Что refinement не утверждает

- Не утверждает, что `file` завершится: переполнение стека разрешено
  теоремой; `Total`/`ensures` должны это учитывать.
- Не покрывает `asm fn` и foreign code в общем случае — там нужны
  `IsVerifiedWith`/`IsVerifiedBeside` и дополнительные аксиомы.
- Не говорит о реальном времени, потреблении памяти и side channels.
- Не доказывает правильность оптимизатора как отдельного преобразования:
  у него свой `IsRewrite`/`Applies`, а окончательное сравнение — часть
  `build`.
- Не означает, что *любой* build Rattle попадает под теорему: объектные
  шаги без verdict и unproved-сборки вне неё.

## Связи

- [[Home]] · [[Verified Backend and Refinement]] · [[Backend Presets and Code Generation]]
- [[MIR Semantics and Program Logic]] · [[Trusted Base and Threat Model]]
- [[x86 Model Architecture]]
