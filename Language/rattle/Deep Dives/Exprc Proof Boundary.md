---
title: "Exprc Proof Boundary"
aliases: ["Что доказывает exprc", "От Expr до stdout"]
tags: [rattle, exprc, contracts, x86]
type: deepdive
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-20
summary: "Почему контракт compile начинается с дерева Expr, как evaluate и link связывают его с выводом ELF и какие допущения нужны для Prints."
---

# Exprc Proof Boundary

**Можно ли гарантировать, что строка `9 4 sub` даст на экране `5`?** Контракт библиотеки начинается с уже построенного дерева. Если парсер перепутает операнды, компилятор может безупречно выполнить контракт и напечатать `-5`. Это мысленный эксперимент. В данном снимке парсер снимает сначала правый операнд, затем левый [source:rattle/examples/exprc/cli/src/parse.rt::read_word].

В [[Compilation Pipeline]] речь идёт о сборке самого кода Rattle. Здесь рассматриваем другую задачу. Программа на Rattle сама выпускает исполняемый файл. Утилита пишет в stdout байты ELF, а запущенный ELF пишет в свой stdout десятичное число с переводом строки [source:rattle/examples/exprc/cli/src/main.rt::write_all] [source:rattle/examples/exprc/src/lib.rt::interpret].

## От дерева до вывода

```mermaid
flowchart TB
  CLI["CLI · текст и parse"] -.->|"вход контракта"| E["Expr"]
  E --> I["interpret · строка"]
  E --> V["evaluate · машинный код"]
  V -->|"Computes · значение в RAX"| L["link · печать, выход, ELF"]
  E --> T["AnTT · twin.interpret"]
  I -.->|"равенство результата"| T
  L -->|"байты файла"| P["Prints · свойство исполнения"]
  T -->|"ожидаемый текст"| P
  W["Ready и writes_succeed"] -->|"условия модели"| P
```

> **Что происходит.** Одно дерево задаёт и эталонный текст, и программу, которая должна вывести этот текст. При компиляции интерпретатор запускать не требуется. Пунктир отмечает внешний вход и логическую связь с эталоном.
>
> **Почему так.** Контракт на AnTT использует отдельное определение вычисления. Если изменить только формат строки в интерпретаторе, придётся заново обосновать его совпадение с этим определением. Благодаря этому обе ветви можно проверять по отдельности.
>
> **Аналогия.** Кассир сверяет чек с суммой по ведомости. Совпадение подтверждает расчёт по внесённым позициям. Пропущенный при вводе товар такая сверка не обнаружит.
>
> **Привязка к коду.** В снимке реализованы обе ветви и записаны доказательства [source:rattle/examples/exprc/proofs/Compile.antt::interpret-returns] и [source:rattle/examples/exprc/proofs/Compile.antt::compile-returns]. Повторная проверка доказательств и запуск ELF остаются планом исследования.

Условие `Computes` связывает байты тела со значением `twin.eval expr` [source:rattle/examples/exprc/src/evaluate.rt::Computes]. Функция `link` устанавливает указатель стека, добавляет тело, печать и выход с нулём, затем вызывает `elf` [source:rattle/examples/exprc/src/link.rt::pub fn link]. В AnTT определение `interpret` применяет `line` к `eval` [source:rattle/examples/exprc/specs/Twins.antt::interpret]. Поэтому результат `evaluate` удовлетворяет предпосылке `link`. Именно это соединение видно в коротком доказательстве `compile-returns`. См. [[Contract and Triple]] и [[Proof Generation and Checking]].

## Два стека при вычитании

```mermaid
sequenceDiagram
  participant C as Компилятор
  participant B as Буфер инструкций
  participant X as Процесс x86
  participant S as Стек процесса
  C->>C: visit кладёт Visit(right) последним
  C->>B: Код для 4, Push RAX
  C->>B: Код для 9, Pop RCX, Sub RAX RCX
  Note over B,X: После линковки и загрузки ELF
  X->>S: Сохранить 4 из RAX
  X->>X: Загрузить 9 в RAX
  S-->>X: Восстановить 4 в RCX
  X->>X: RAX получает 9 − 4
```

> **Что происходит.** Компилятор снимает задания с конца вектора и записывает инструкции в буфер. Позже процесс исполняет эти инструкции. Он сохраняет промежуточное число на собственном стеке, пока регистр занят другим операндом.
>
> **Почему так.** Вычисление левого поддерева может перезаписать регистры. Сохранение правого результата позволяет восстановить его перед операцией и сохранить порядок вычитания. Сложение скрыло бы перестановку операндов.
>
> **Аналогия.** Режиссёр раскладывает карточки сцен в обратном порядке, чтобы верхняя пошла первой. На сцене актёр откладывает реквизит и возвращает его по сценарию. Карточки остаются у режиссёра.
>
> **Привязка к коду.** Реализованы обход [source:rattle/examples/exprc/src/evaluate.rt::fn visit], выбор инструкции [source:rattle/examples/exprc/src/evaluate.rt::fn binary] и описание задания [source:rattle/examples/exprc/specs/Evaluate.antt::Does code]. Показан ручной разбор. Сравнение с трассой процесса запланировано.

## Что проверять при изменении кода

| Вопрос агента | Где искать ответ |
|---|---|
| Покрыт ли ввод с клавиатуры? | Вход `compile` имеет тип `Expr`. CLI отдельно обрабатывает ошибки чтения, синтаксиса и записи [source:rattle/examples/exprc/cli/src/main.rt::BAD_SYNTAX]. |
| Допустима ли частичная запись? | Да. `writes_succeed` требует прогресса без сигнала. В итоговый текст входят только принятые байты каждой записи [source:rattle/examples/exprc/specs/Process.antt::bytes_written] [source:rattle/examples/exprc/specs/Process.antt::writes_succeed]. |
| Что при закрытом stdout? | Предпосылка `Ready` требует открытый дескриптор 1, допустимые настройки запуска и разрешения на write и exit_group [source:rattle/examples/exprc/specs/Process.antt::output_open]. |
| Достаточно совпадения строки? | `Wrote` ограничивает события трассы записями в stdout. `Prints` дополнительно требует завершения с кодом 0 при условиях модели [source:rattle/examples/exprc/specs/Process.antt::Wrote] [source:rattle/examples/exprc/specs/Process.antt::Prints]. |

**Следующий эксперимент.** Для `9 4 sub` и `4 9 sub` отдельно сравнить дерево после разбора, строку интерпретатора и байты вывода исполняемого файла. Для `9 sub` проверить отказ CLI до вызова компилятора. Результаты записать в [[Log]] с указанием среды и версии сборки.

Связи — [[Home]] · [[Test Map]] · [[x86 User Machine and Runner]] · [[Trusted Base and Threat Model]] · [[Open Questions and Limits]].
