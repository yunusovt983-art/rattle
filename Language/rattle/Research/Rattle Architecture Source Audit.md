---
title: "Rattle Architecture Source Audit"
aliases:
  - "Rattle source audit"
  - "Rattle: проверка источников"
tags:
  - rattle
  - research
  - sources
type: research
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "Аудит источников и заявлений Rattle: GitHub — первоисточник; 10× и <100 мс — цели, компилятор написан на Rattle, а не Rust; 1,5× zlib — preliminary decompress-бенчмарк; границы verified уточнены."
---

# Rattle Architecture Source Audit

> **TL;DR.** Первоисточник — не новость, а [репозиторий anthropics/rattle](https://github.com/anthropics/rattle):
> на 20.12.2026 его `main` — единственный коммит `3237c1496b…` от
> 2026-12-17, а четыре ключевых README побайтно совпадают с нашим
> снимком. [OpenNET](https://www.opennet.ru/opennews/art.shtml?num=66969)
> в целом верно отделяет цели от фактов, но строка «эталонная реализация
> написана на Rust» относится не к компилятору: он **написан на Rattle**;
> Rust — хост AnTT. «10× debug и <100 мс», «LLVM O3» и «1,5× zlib» — это
> соответственно цель, цель и предварительный бенчмарк, а не независимо
> подтверждённые свойства. «Сквозная верификация» действует только внутри
> перечисленной доверенной базы.

## Что именно служит первоисточником

- [README](https://github.com/anthropics/rattle/blob/main/README.md) —
  цели, границы, демо, открытые вопросы; [rattle/README.md](https://github.com/anthropics/rattle/blob/main/rattle/README.md)
  — компилятор, bootstrap, сборка; [antt/README.md](https://github.com/anthropics/rattle/blob/main/antt/README.md)
  — proof assistant; [x86-model/README.md](https://github.com/anthropics/rattle/blob/main/x86-model/README.md)
  — модель CPU/Linux.
- [GitHub API](https://api.github.com/repos/anthropics/rattle): репозиторий
  создан 2026-12-17 15:10 UTC, `main` — `3237c1496bb7566637d2bacf51c67d8c984d4e56`
  (`Initial release`, 18:59 UTC). Скачанные `README.md`,
  `rattle/README.md`, `x86-model/README.md` и `antt/README.md` совпали по
  SHA-256 с локальным снимком. Значит, цитируемые ниже формулировки — не
  пересказ старой версии.
- [Разбор Modestas Valauskas](https://modulovalue.com/blog/bugs-in-a-verified-parser/)
  — независимый тест трёх синтаксических контрпримеров; его addendum сообщает
  о воспроизведении на собранном компиляторе. Мы его не повторяли:
  см. [[Press Coverage and Parser Bugs]].
- [Обсуждение Hacker News](https://news.ycombinator.com/item?id=50953345),
  [TMC Insight](https://insight.tmcnet.com/insight/anthropic-releases-rattle-for-10x-faster-debug-builds-ab26e8),
  [ShiftDelete](https://shiftdelete.net/en/anthropic-rattle-rust-like-language-formally-verified-code),
  [The New Stack](https://thenewstack.io/anthropic-rattle-verified-language/)
  и [36Kr](https://eu.36kr.com/en/p/4118320614428935) — вторичные
  материалы. Они полезны для сверки, но не являются независимыми
  измерениями; HN — мнения, а не свидетельство о коде.

## Матрица «заявление → свидетельство»

| Утверждение | Что устанавливает источник | Что из этого не следует |
|---|---|---|
| Rust-подобные синтаксис, типы, MIR, stdlib и borrow checker | Официальный README: все четыре «follow Rust's», borrow checker «follows Polonius».[^cite1] | Совместимость с Rust или одинаковый компилятор. Rattle — отдельный язык и диалект Rust. |
| «Rattle — dependently-typed язык» | Так формулирует README; зависимые типы работают в AnTT-контрактах и доказательствах.[^cite2] | Что обычные типы значений стали зависимыми; это отдельный слой поверх Rust-подобной системы типов. |
| Компиляция «в 10× быстрее rustc», инкремент «<100 мс» | README: `aims for 10x faster debug builds than Rust` и `less than 100ms from an edit to a binary in incremental mode`.[^cite3] | Опубликованный замер. В README это **цель**; независимой методики и результатов сравнения не видно. |
| «Производительность на уровне LLVM `-O3`» | README: `competitive with LLVM O3` — заявленная цель полностью проверенного self-hosted O3 backend.[^cite4] | Что все программы уже оспаривают LLVM. Отдельные демо (zlib, ray tracer) — ещё не общий бенчмарк. |
| «Эталонная реализация написана на Rust» (OpenNET) | `The compiler is written in Rattle`; bootstrap «from AnTT»; сборка AnTT доверяет production implementation AnTT in Rust.[^cite5] | Что Rust — язык компилятора. Обратное: компилятор Rattle on Rattle; Rust — хост AnTT и шаг сборки. |
| «Сквозная верификация до байтов» | README обещает end-to-end verification при CORRECT trusted base и без foreign code; отдельно перечисляет, что доверено.[^cite6] | Безусловной корректности. В TCB входят AnTT, frontend, определения логики, модель машины, драйвер и сам бинарь bootstrap; surface language не имеет формальной семантики. |
| «Фронтенд не верифицирован» | README: frontend `proven memory safe apart from its calls into AnTT, but we trust it to be correct`; в threat model — «silently miscompiles some programs».[^cite7] | Что его можно выбросить из рассмотрения. Это память безопасна, но правильность перевода source→MIR доверяется — поэтому доказывается MIR, который он выдал, а не замысел исходника. |
| «Используется абстрактная модель CPU x86» | Модель в Lean и AnTT покрывает x86-64, TSO-память, страницы, прерывания, виртуализацию и Linux-процессы; на ней загружались Linux, GCC, Python, Java, nginx и Doom.[^cite8] | Что совпадение модели с железом доказано: `real systems behave as the model says is tested, not proved`. Модель конкретная, но её контракт с реальностью — допущение. |
| «Zlib в 1,5 раза быстрее libdeflate» | Официальный preliminary-бенчмарк: три реализации той же 500-строчной спецификации; held-out decompress 1,51× и 1,56× у faster/assembly против libdeflate.[^cite9] | Общего ускорения. Это decompress, предварительные прогоны на двух разделяемых машинах; на fresh 4 KiB все кроме lean-zip быстрее всех трёх Rattle-вариантов. |
| Linux с GCC/Python/Java/nginx/Doom загружается на модели | Официальный [x86-examples README](https://github.com/anthropics/rattle/blob/main/x86-model/x86-examples/README.md) и README; в `x86-examples` есть скрипты и тайминги.[^cite10] | Что это измерение на настоящем железе или наш прогон. Это исполнение модели, сценарии и время — не доказательство hardware correspondence. |

[^cite1]: [source:README.md::borrow checker follows Polonius] — «Rust: Rattle's syntax, type system, MIR, and standard library all follow Rust's».
[^cite2]: [source:README.md::Rust-like, dependently-typed language].
[^cite3]: [source:README.md::aims for 10x faster debug builds than Rust] и [source:README.md::less than 100ms from an edit to a binary in incremental mode].
[^cite4]: [source:README.md::competitive with LLVM O3].
[^cite5]: [source:rattle/README.md::The compiler is written in Rattle]; [source:rattle/README.md::This currently trusts the production implementation of AnTT in Rust].
[^cite6]: [source:README.md::Because the surface language does not currently have defined semantics, the frontend's compilation of Rattle source to MIR is trusted] и [source:README.md::Our proofs end at a model of x86 and Linux].
[^cite7]: [source:rattle/README.md::proven memory safe apart from its calls into AnTT] и [source:rattle/docs/THREAT_MODEL.md::silently miscompiles some programs].
[^cite8]: [source:README.md::GCC, Python, Java with its JIT, nginx and Doom]; [source:x86-model/README.md::real systems behave as the model says is tested, not proved].
[^cite9]: [source:rattle/examples/zlib/benchmark/README.md::1.51, 1.56] и [source:rattle/examples/zlib/benchmark/README.md::On fresh 4 KiB pieces, every codec but lean-zip is faster than all of ours].
[^cite10]: [source:README.md::Linux boots on the model]; [source:x86-model/x86-examples/README.md::Linux 7.0 boots from reset on four processors].

## Три разлома, которые нельзя смазать

1. **Спецификация ≠ намерение.** Верифицированный парсер доказан
   относительно грамматики; три контрпримера показывают, что грамматика
   может отвергать программы, которые авторы хотели принимать. Это
   свойство всего подхода: доказательство истинно относительно TCB и
   спецификаций, а не относительно «что имел в виду автор». Историю
   контрпримеров см. в [[Press Coverage and Parser Bugs]].
2. **Frontend ≠ backend.** Rust-подобный исходник переводится в MIR
   frontend'ом, который «доверен быть правильным»; формальная семантика
   определена **на MIR**. Доказательство backend'а переносит эту семантику
   к байтам. Поэтому «Rattle verified» — это свойство пары
   (контракт, MIR), доказанное относительно модели x86/Linux, а не
   обещание, что вы написали на языке именно то, что хотели.
3. **Доверие ≠ размер.** По AST-индексу backend — 87,7 % `.antt`-узлов
   компилятора, тогда как маленький frontend остаётся в TCB. Большой
   корпус доказательств не отменяет доверия к его основанию: AnTT,
   определениям, модели и сборке. См. [[AST Deep Index]] и
   [[Trusted Base and Threat Model]].

## Что добавляют разные ресурсы

- **Первоисточники** ([README](https://github.com/anthropics/rattle/blob/main/README.md),
  [rattle/README.md](https://github.com/anthropics/rattle/blob/main/rattle/README.md),
  [x86-model/README.md](https://github.com/anthropics/rattle/blob/main/x86-model/README.md),
  [AnTT README](https://github.com/anthropics/rattle/blob/main/antt/README.md))
  дают точные формулировки, числа и оговорки; их следует предпочитать
  пересказам.
- **Официальный zlib-бенчмарк** ([benchmark README](https://github.com/anthropics/rattle/blob/main/rattle/examples/zlib/benchmark/README.md))
  даёт метод: 42 held-out файла, Silesia/Canterbury как tuned set, 5
  повторов, медианы, геометрическое среднее, два процессора, отсутствие
  измерения памяти. Он же перечисляет асимметрии в пользу конкурентов и
  ограничения — поэтому «1,5×» нельзя превращать в общий рейтинг.
- **Независимый разбор парсера** даёт то, чего нет в README: конкретные
  контрпримеры и различение «parser ≡ grammar spec» и «spec ≡ intent».
  Это не peer-reviewed статья; доказательства в ней — воспроизводимые
  программы, а не формальный контрдоказатель soundness.
- **Новости** ([OpenNET](https://www.opennet.ru/opennews/art.shtml?num=66969),
  [TMC](https://insight.tmcnet.com/insight/anthropic-releases-rattle-for-10x-faster-debug-builds-ab26e8),
  [ShiftDelete](https://shiftdelete.net/en/anthropic-rattle-rust-like-language-formally-verified-code))
  полезны для маршрута и общего контекста. TMC прямо помечает 10× как цель,
  а не измерение; ShiftDelete перечисляет ограничения, но её число звёзд —
  моментальный снимок, а не свойство архитектуры. [HN](https://news.ycombinator.com/item?id=50953345)
  показывает общественную реакцию и вопросы, но не является источником
  архитектурных фактов.

## Что я не проверял

- Не собирал AnTT/Rattle и не запускал ни `bootstrap.sh`, ни zlib-бенчмарк
  (для сборки нужны x86-64 Linux, Rust, около 4–6 часов и 32 GiB RAM).
- Не воспроизводил три контрпримера парсера сам; опираюсь на публикацию и
  её addendum.
- Не проверял 230 000 теорем Mathlib, 1,4 ГБ proof terms и загрузку Linux
  на модели: это заявления официального README и примеров, не наши
  измерения.
- Не считаю рейтинг звёзд и обсуждения HN свидетельством корректности.

## Где читать дальше в вики

- [[Rattle HLD]] · [[Compilation Pipeline]] · [[Contracts and Proof Architecture]]
- [[Verified Backend and Refinement]] · [[Trusted Base and Threat Model]]
- [[x86 Model Architecture]] · [[x86 Examples and Evidence]]
- [[Press Coverage and Parser Bugs]] · [[AST Index]] · [[Method and Evidence]]

Сводка о целях и источниках внешних заявлений — именно эта заметка;
разбор конкретных трёх ошибок грамматики — в [[Press Coverage and Parser Bugs]].
