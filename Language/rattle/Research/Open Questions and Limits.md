---
title: "Open Questions and Limits"
aliases:
  - "Rattle limits"
tags:
  - rattle
  - research
  - limits
type: research
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "Что не доказано и не проверено в снимке Rattle: доверие к фронтенду, дыры кеша, модель железа, границы IO/ресурсов и статический характер исследования."
---

# Open Questions and Limits

> **TL;DR.** Rattle — **research preview**, а не production-система; сам
> README предупреждает, что она не проходила security audit. В этой вики не
> запускались сборка и тесты. Главные вопросы архитектуры: доверенный
> фронтенд без формальной семантики surface-языка, дыры кеша/аксиом,
> тестируемая, а не доказанная модель x86/Linux, нерешённые ресурсы, IO,
> FFI, multi-target и масштабирование proofs.

## Ограничения этого исследования

1. **Статический срез, без запусков.** `bazel test`, `bootstrap.sh`,
   `antt check`, `lake build` не выполнялись. На macOS нет нужной
   x86-64 Linux-среды; README оценивает bootstrap в 4–6 часов на 12 ядрах,
   32 GiB RAM и десятки GiB диска. Значит, все утверждения о результате
   команд — это обещания документации, а не наши наблюдения.
2. **Нет `.git`.** Неизвестен коммит и авторство изменений; снимок —
   папка `rattle-main` с mtime 2026-12-17. SHA-256-манифест фиксирует
   содержимое, но не происхождение.
3. **Разные единицы счёта.** `code-index` считает файлы/строки; `crate-index`
   и `module-index` считают `.rs`/модульные каталоги; `test-index` считает
   вхождения макросов. Сравнивать их без подписи нельзя.
4. **Документация может опережать/отставать.** Например, `docs/overview.md`
   AnTT упоминает 2 423 accept и 1 928 reject, тогда как регулярный счёт
   `-- expect:` даёт 2 406 / 1 927. Вики явно выбирает измеренное значение.
   Подобные расхождения возможны и в других местах.

## Что архитектура сама объявляет открытым

| Тема | Состояние в снимке | Источник |
|---|---|---|
| Семантика surface-языка | не определена; фронтенд `source → MIR` доверен | [source:rattle/README.md::The front end] |
| Известные ошибки frontend | «best effort», бывают silent miscompiles | [source:rattle/docs/THREAT_MODEL.md::Known bugs in the front end] |
| IO-контракты | `io`-классы объявлены placeholder-дизайном; порядок вызовов ограничен | `logic/README.md`, раздел Limits |
| Ресурсы | переполнение стека/кучи допускается; нет языка для верхних границ | [source:README.md::Effects] |
| Foreign code | контракт — аксиома; одна ложная аксиома ломает всё | [source:rattle/docs/THREAT_MODEL.md::With foreign code] |
| `asm fn` | отдельная теорема, а не общий `IsVerified` | [source:rattle/docs/THREAT_MODEL.md::What a verified build guarantees] |
| Модель чипа | `CLAIM.md`: tested, not proved; side channels не описаны | [source:x86-model/x86/docs/CLAIM.md::Tested, not proved] |
| Кеш AnTT | является TCB; известны stale yes и путь через аксиомы | [source:antt/docs/parallelism.md::the cache is trusted] |
| Proved kernel | доказательство не опубликовано; драйвер/предпосылки описаны словами | [source:antt/docs/overview.md::What a verdict rests on] |
| Multi-target | только x86-64 Linux; остальное — open question | [source:README.md::More targets] |

## Вопросы, которые стоит держать в голове

- **Что именно считается «семантикой исходника»?** Rattle определяет MIR,
  но не surface-язык. Как сделать, чтобы контракт, который видит автор,
  совпадал с доказанным MIR-утверждением при ошибке frontend'а?
- **Можно ли доверять кешу?** Где граница между ускорением и
  сертификатом? Что должно стоить в TCB, если кеш shared?
- **Как масштабировать доказательства?** Число Mathlib-строк показывает
  масштаб проверки AnTT, но не масштаб Rattle-программ и не автоматизацию
  proofs.
- **Как интегрировать IO и effects?** В README Rattle — явный открытый
  вопрос; `io`-классы показывают, что язык описания эффектов ещё меняется.
- **Как доказать ресурсные границы?** Пока total-программа может упасть по
  стеку; стек-переполнение разрешено теоремой.
- **Как переносить доказательства между языками и таргетами?** FFI-контракт
  как аксиома и только x86-64 Linux — явные ограничения, не детали.

## Чего в вики намеренно нет

- **DDD-раздела.** Rattle — компилятор и proof assistant, а не доменная
  бизнес-система; доменная линза здесь больше запутает, чем объяснит.
- **LSP для `.rt`.** Для AnTT уже есть `antt lsp`, для Rattle — только
  проект `rattle lsp`. AST-слой и [[Rattle Function Index]] дают форму,
  размеры и имена, но не type-aware граф; живого LSP-индекса для `.rt`
  в снимке нет.
- **Вывода о соответствии железу.** Это открытый вопрос самой модели.

## Связи

- [[Home]] · [[Method and Evidence]] · [[Trusted Base and Threat Model]]
- [[Second Pass Review]] · [[Karpathy LLM Wiki Interpretation]]
