# Rattle — архитектурная база знаний

Русскоязычная вики-исследование архитектуры **Rattle** и **AnTT** — research
preview Anthropic (снимок 2026-12-17). Материал построен по
[anthropics/rattle](https://github.com/anthropics/rattle) (main =
`3237c1496bb7566637d2bacf51c67d8c984d4e56`). Сам снимок исходников
(59 147 записей, 684,9 МБ) в этот репозиторий **не включён**: цитаты
`[source:путь::Символ]` указывают путь от корня снимка.

**Сайт:** <https://yunusovt983-art.github.io/rattle_arch/> — визуальный обзор,
AST/LSP-навигация, границы доказательств и атлас 40 заметок.

## С чего начать

- [Home](Language/rattle/Home.md) — карта вики и маршрут чтения.
- [Rattle HLD](Language/rattle/Architecture/Rattle%20HLD.md) — 12 решений и форма системы.
- [Compilation Pipeline](Language/rattle/Architecture/Compilation%20Pipeline.md) — путь `.rt` до MIR.
- [Contracts and Proof Architecture](Language/rattle/Architecture/Contracts%20and%20Proof%20Architecture.md) — контракты, цели, `IsVerified`.
- [Verified Backend and Refinement](Language/rattle/Architecture/Verified%20Backend%20and%20Refinement.md) — MIR → ELF.
- [Trusted Base and Threat Model](Language/rattle/Architecture/Trusted%20Base%20and%20Threat%20Model.md) — границы гарантий.
- [LSP and Code Navigation](Language/rattle/Architecture/LSP%20and%20Code%20Navigation.md) — `antt lsp` и проект `rattle lsp`.
- [AST Index](Language/rattle/Indexes/AST%20Index.md) и [AST Deep Index](Language/rattle/Indexes/AST%20Deep%20Index.md) — форма кода по `tree-sitter`/сканеру.
- [Rattle Architecture Source Audit](Language/rattle/Research/Rattle%20Architecture%20Source%20Audit.md) — сверка целей, GitHub, OpenNET и независимых источников.
- [AST Diagrams](Wiki/Rattle/AST%20Diagrams.md) и [LSP Navigation](Wiki/Rattle/LSP%20Navigation.md) — пакеты схем.

## Что внутри

| Путь | Содержимое |
|---|---|
| `Language/rattle/` | 40 содержательных заметок: Architecture 12, Deep Dives 10, Concepts 4, Indexes 8, Research 6 |
| `Language/rattle/.workflow/rattle-architecture/` | индексы, скрипты, манифест, `note-stats.json`, `validation-report.json` |
| `Wiki/Rattle/` | архитектурные Mermaid-схемы с пояснениями |
| `skills/rattle/` | скилл-навигатор по архитектуре Rattle |
| `skills/rattle-wiki/` | скилл обслуживания этой вики |

Контракт вики — [Language/rattle/AGENTS.md](Language/rattle/AGENTS.md),
история изменений — [Language/rattle/Log.md](Language/rattle/Log.md).

## Числа и проверка

- 44 Markdown-файла: 40 содержательных заметок + `Home`, `AGENTS`, `Log`, `index`.
- 32 Mermaid-диаграммы, 200 source-цитат, 346 wikilinks внутри заметок,
  23 994 слова (`note-stats.json`).
- `validate_kb.py --check-manifest --mmdc …`: 0 ошибок, 0 предупреждений,
  32/32 диаграмм отрендерены, 479 wikilink-вхождений по всем 44 файлам,
  SHA-256-манифест 59 147 записей совпал (0 missing, 0 extra).

Это **статическое** исследование: исходники Rattle/AnTT не изменялись,
сборка, тесты и бенчмарки не запускались. Границы доверия и оговорки —
в `Trusted Base and Threat Model` и `Open Questions and Limits`.

## Воспроизведение

Положите снимок в `reference_Language/rattle-main` (папка в `.gitignore`),
затем из корня:

```sh
python3 Language/rattle/.workflow/rattle-architecture/index_code.py
python3 Language/rattle/.workflow/rattle-architecture/build_index.py
python3 Language/rattle/.workflow/rattle-architecture/validate_kb.py \
  --check-manifest \
  --mmdc /opt/homebrew/bin/mmdc \
  --chrome "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
```

AST-слой требует один раз собрать временные парсеры:
`sh Language/rattle/.workflow/rattle-architecture/build_ast_env.sh`.

## Лицензии

Rattle/AnTT/`x86-model` — Anthropic PBC и соавторы, Apache 2.0 (см. лицензии
и NOTICE upstream). Эта вики — производный исследовательский материал;
ссылки на сообщения и коммиты сохранены в заметках и журнале.
