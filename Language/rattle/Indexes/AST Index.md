---
title: "AST Index"
aliases:
  - "Rattle AST index"
  - "AST-индекс Rattle"
tags:
  - rattle
  - index
  - ast
type: index
source: "reference_Language/rattle-main"
version: "research preview (snapshot 2026-12-17)"
created: 2026-12-19
summary: "Три AST-прохода по снимку: 38 217 .antt и 112,5 млн узлов, 1 604 .rs и 15,3 млн узлов, 7 643 .rt и 9,88 млн токенов; parsers, покрытие и границы."
---

# AST Index

> **TL;DR.** Это структурный индекс, а не ещё один подсчёт строк. Через
> tree-sitter-AnTT разобрано 38 217 `.antt` (112 538 519 узлов), через
> tree-sitter-rust — 1 604 `.rs` (15 306 976 узлов), а для `.rt` применён
> токен- и скобко-осознанный структурный сканер (7 643 файла, 9,88 млн
> токенов, 78 915 `fn`-токена с именем). Настоящего tree-sitter грамматики
> Rattle в снимке нет — этот слой нельзя называть парсером компилятора.

## Что именно разобрано

| Слой | Файлов | Байт | Узлов/токенов | Парсер | Ошибок |
|---|---:|---:|---:|---|---:|
| AnTT `.antt` | 38 217 | 512 379 282 | 112 538 519 | `tree-sitter-antt` из `antt/editors/tree-sitter` | 51 файлов |
| AnTT Rust `.rs` | 1 604 | 53 148 371 | 15 306 976 | tree_sitter_rust 0.24.2 / tree-sitter 0.26.1 | 4 файла |
| Rattle `.rt` | 7 643 | 42 582 133 | 9 879 742 токенов | token/bracket-aware scanner `index_ast.py` | n/a |

Считаются только обычные файлы: symlinks пропущены (они уже учтены в
[[Code Index]]). Для `.antt` исключены **2 316 `.core.antt`**: грамматика
AnTT прямо говорит, что kernel-формат она не читает.
[source:antt/editors/tree-sitter/README.md::It does not read the kernel's own format]
Для `.rs` взят Rust-хост AnTT (`antt/**`); 433 `.rs` в `rattle/` — это
диалект Rattle, тесты и FFI-обвязка, и они не входят в Rust-счётчик.

## AnTT `.antt` — форма корпуса

38 217 файлов содержат **195 784 top-level `signature`** и **283 091
top-level `clause`**, 196 332 `mod_declaration` и 686 216
`use_declaration`. Верхние типы узлов (top-level children):

| Тип | Число |
|---|---:|
| `use_declaration` | 686 216 |
| `comment` | 298 206 |
| `clause` | 283 091 |
| `mod_declaration` | 196 332 |
| `signature` | 195 784 |
| `unfolding_declaration` | 18 344 |
| `ruleset_declaration` | 9 431 |
| `record_declaration` | 9 250 |
| `data_declaration` | 8 510 |
| `fixity_declaration` | 1 525 |
| `mutual_declaration` | 532 |
| `module_declaration` | 222 |

`signature` — объявление имени и типа (включая `abbrev` и обычные
определения); `clause` — уравнение/ветка определения. Это не «число
теорем»: теорема в AnTT — такое же определение, как любое другое.
Ошибка разбора обнаружена в **51** файле (0,13 %): 50 — в `antt/mathlib`,
1 — в `antt/tools`; это ограничение shipped-грамматики, не приговор тексту.

## AnTT `.rs` — форма Rust-хоста

Низкоуровневый Rust-слой содержит **44 620 `function_item`**, из них
24 586 лежат внутри `impl`/`trait` (методы). Также видны 3 702 `impl_item`,
3 546 `struct_item`, 1 197 `enum_item`, 83 `trait_item`, **563 671
`call_expression`** и 109 `unsafe_block`. Разрез production/test:

| Срез | Файлов | Узлов | Функций |
|---|---:|---:|---:|
| production | 1 018 | 10 060 614 (65,7 %) | 30 438 |
| test/bench | 586 | 5 246 362 (34,3 %) | 14 182 |

Это **синтаксический** подсчёт (`field_expression`, `call_expression`,
`if_expression`, `match_expression` и т. п.); имена вызовов не разрешены
семантически. Число `call_expression` — не call graph. Подробности —
[[AST Deep Index]] и [[AnTT Rust Host Hotspots]].

## Rattle `.rt` — структурный, не грамматический слой

Сканер снимает комментарии, строки/байтовые строки и считает item-слова в
позициях после них. Он даёт **78 915** `fn` с идентификатором (31 839 из
них имеют `pub` в пяти токенах перед `fn`), 6 951 `struct`, 1 667 `enum`,
2 256 `trait`, 12 079 `impl`, 5 452 `mod`, 51 638 `use`. Токенов
`requires` — 26 758, `ensures` — 44 297, `ghost` — 22 124, `unsafe` — 3 453.

И это **не** показатели proof obligations: это частотности слов после
удаления комментариев/строк. `#[total]` найден 1 379 раз, `#[never_panics]`
— 3 693, `#[unconfined]` — 1 445, `#[partial]` — 2 143. Границы сканера
описаны в [[Rattle Compiler AST Anatomy]].

## Схема проходов

```mermaid
flowchart LR
  SRC["source tree"] -->|".antt"| AT["tree-sitter-antt\n38 217 files"]
  SRC -->|".rs"| RS["tree-sitter-rust\n1 604 files"]
  SRC -->|".rt"| RT["token scanner\n7 643 files"]
  AT --> AN["112 538 519 nodes\n195 784 signature · 283 091 clause"]
  RS --> RUST["15 306 976 nodes\n44 620 functions · 24 586 methods"]
  RT --> RAT["9 879 742 tokens\n78 915 fn tokens"]
  AN --> IDX["ast-index.json\nast-deep.json"]
  RUST --> IDX
  RAT --> IDX
  IDX --> V["AST Deep Index\n+ три вертикальные заметки"]
```

> **Объяснение по Фейнману.**
> **Что происходит.** `.antt` и `.rs` разбираются настоящими
> tree-sitter-грамматиками до дерева узлов; для `.rt` отдельный сканер
> считает значимые слова, потому что грамматики для Rattle в снимке нет.
> Результаты сводятся в `ast-index.json` и per-file `ast-deep.json`, а затем
> в таблицы и выводы. **Почему так.** Количество узлов показывает форму
> кода: где сидят сообщения, доказательства, методы и вызовы, а не только
> строки. Но AST без имён и типов не является semantic graph: `use` или
> `call_expression` здесь — узлы текста, а не разрешённые связи. Для `.rt`
> мы тем более не утверждаем, что сканер равен компиляторному парсеру.
> **Аналогия.** Это как перепись зданий по чертежам: видно, сколько комнат
> и где они, но не кто в них живёт и кто кому звонит. **Привязка к коду.**
> Проход — `.workflow/rattle-architecture/index_ast.py`; результаты —
> `ast-index.json`, `ast-deep.json`; ограничение `.core.antt` —
> [source:antt/editors/tree-sitter/README.md::It does not read the kernel's own format];
> доказанная грамматика Rattle —
> [source:rattle/compiler/syntax/README.md::is proved to agree with the grammar].

## Ограничения

1. **Tree-sitter разбирает синтаксис, а не типы:** 4 `.rs`-файла в scope
   дают parse errors, а `.antt` — 51; это верхняя граница корректности
   подсчётов. Ошибка грамматики не значит ошибку в исходнике.
2. **Комментарии и строки не исчезают из дерева:** `comment` — это
   настоящий узел; в 38 217 `.antt` их 298 206. `descendant_count` включает
   пунктуацию и все вложенные узлы.
3. **`code-index` и `ast-index` отвечают на разные вопросы:** строки/файлы
   vs узлы/формы. Складывать их нельзя.
4. **`.rt`-сканер** считает токены и не знает макросов, вложенных
   пространств и типов; он не утверждает, что документ — валидная
   программа.
5. **Нет LSP/типов:** ни Rust, ни AnTT не проходили type checker в этом
   проходе; поэтому это не граф зависимостей и не доказательство
   корректности.

Машинные артефакты: `ast-index.json` (сводка), `ast-deep.json` (строки по
файлам), `index_ast.py` (проход), `build_ast_env.sh` (сборка временных
парсеров), `ast-requirements.txt`. Глубокий слой по границам функций —
[[Rattle Function Index]] и `deep-index.json`; протокол исправления
сканера — [[Deeper Pass Review]]. См. [[Code Index]], [[AST Deep Index]],
[[Method and Evidence]].
