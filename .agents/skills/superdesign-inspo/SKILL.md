---
name: superdesign-inspo
description: >-
  Builds a Superdesign canvas draft from Inspo evidence and returns an
  implementation prompt, without writing product code. Use when the user
  asks to design or redesign a UI from real shipped websites and the session
  has both Inspo MCP and Superdesign. Triggers: superdesign-inspo, Inspo and
  Superdesign together, production-site references, реальные сайты, дизайн
  или редизайн экрана с референсами. Do not use for ordinary code edits,
  copy or logic without a visual reference, session-distill, parallel deep
  research, or a request to implement the product UI in the same turn.
---

# superdesign-inspo

Тонкий оркестратор. Inspo даёт доказательства с живых сайтов. Установленный скилл Superdesign владеет локальным `.superdesign/design-system.md`, репликой текущего UI и черновиком на канвасе. Код продукта этот скилл не пишет: на выходе ссылка на черновик, которую напечатал CLI, и промпт на внедрение. Этот файл установленные скиллы не подменяет и не копирует.

Публичного готового моста нет. Не форкай `superdesigndev/superdesign-skill` и не форкай `Nutlope/inspo`.

Это контракт, не поставка автоматизации. Каталога `scripts/` нет. Не требуй отсутствующий скрипт как блокер.

Установка: `<SKILLS_ROOT>/superdesign-inspo/SKILL.md`.
Указатель: `<VAULT>/60_skills/workspace/superdesign-inspo.md`.

## Когда звать

Пользователь просит дизайн или редизайн UI с опорой на реальные сайты, и в сессии есть Inspo MCP и скилл Superdesign. CLI проверяй в шаге 1 и Fallback; из-за CLI этот скилл не пропускай.

## Когда не звать

- Обычный код и правки без визуального референса.
- `session-distill`.
- Parallel deep research (`save-research`).
- Просьба сразу сверстать продукт.
- Задача только на Superdesign, без живых сайтов: веди установленный скилл `superdesign`.
- Задача только на чтение архива, без черновика: оставайся в Inspo MCP.

## Workflow

1. **Проверка.** Нет Inspo MCP или нет установленного скилла Superdesign — остановись и назови, чего не хватает. CLI Superdesign — это preflight того скилла (`npx --yes @superdesign/cli@latest`), не глобальный `npm install -g` и не голый `superdesign login`. Если preflight не стартует, остановись и назови Superdesign. Не имитируй отсутствующий инструмент. См. Fallback.

2. **Задача, коротко.** Зафиксируй: новый экран или существующий, аудитория, обязательные секции, есть ли уже `.superdesign/design-system.md`. Если это уже сказано в запросе, не устраивай опрос. Если в запросе нет нового или существующего экрана, аудитории или обязательных секций — задай один общий вопрос. Не выдумывай их. Для нового экрана не собирай `replica_html_template` и не выдумывай секции состояния «до». Существующий непустой `.superdesign/design-system.md` прочитай и оставь как есть.

3. **Исследование Inspo. Мало референсов.** Сервер уже называется `inspo` (`https://inspomcp.dev/api/mcp`). Второй сервер не добавляй и URL не меняй. Закрытый набор из 15 инструментов: `recommend`, `search_screens`, `get_screen`, `get_design_system`, `find_similar`, `compare`, `find_by_color`, `find_examples_for_macrostructure`, `find_components`, `find_reference_components`, `get_reference_jsx`, `get_site_pages`, `list_collections`, `get_collection`, `get_filters`. Других вызовов Inspo нет. Где схема инструмента даёт `maxTokens`, поставь потолок и не запрашивай полный дамп.

   - Сначала один вызов `recommend(brief)`.
   - Из ответа выбери 1–2 экрана. Пять exemplars внутри `recommend` — не повод вызывать `get_screen` на каждый.
   - Для выбранных: `get_screen`. `get_design_system` — только если после `get_screen` всё ещё неясны роли палитры или шрифтовая иерархия.
   - `find_examples_for_macrostructure`, `find_similar` и `find_by_color` — только если остался один конкретный вопрос.
   - `get_reference_jsx` — только для одного композиционного приёма. Id возьми из `recommend`; `find_reference_components` — один раз и только если id там нет. Это пример приёма, не код продукта.
   - Дополнительные инструменты — только когда бриф без них не закрывается, и всё ещё мало вызовов:
     - `search_screens`, если `recommend` слишком грубый;
     - `compare` для 2–4 уже выбранных экранов;
     - `find_components` для одного типа компонента;
     - `get_site_pages` для флоу одного сайта;
     - `get_filters` один раз, если значение фильтра неясно;
     - `list_collections` и `get_collection` только если пользователь просил курируемый выпуск. Если slug выпуска уже назван, хватит `get_collection`.
   - Подсказка Inspo «3–5 экранов» и цифры Refero (3–5 поисков, 3–4 стиля) этому скиллу не бюджет. Прошлый прогон с тремя ветками — не квота «всегда три сайта».

4. **Пакет доказательств** на каждый выбранный экран — шаблон ниже.

5. **Передача в Superdesign.** Прочитай установленный скилл `superdesign` и его `references/SUPERDESIGN.md`. Дерево скилла не подменяй. Выполни его контракт, не маркетинговую установку:
   - preflight: голый `npx --yes @superdesign/cli@latest`;
   - `login` той же командой с аргументом `login`, только если строка `auth:` говорит, что сессия не авторизована;
   - для реального фронтенда прочитай `.superdesign/resume.json` до холодного разбора. Совпадающая валидная цель идёт в warm resume того скилла: не повторяй init-чтение, `create-project` и репродукцию `create-design-draft`. Дальше `iterate-design-draft` по RESUME установленного скилла;
   - если реальный фронтенд есть, а init по правилу того скилла не собран — сначала init шести непустых файлов: `components.md`, `layouts.md`, `routes.md`, `theme.md`, `pages.md`, `extractable-components.md`. Это не исходники продукта;
   - локальный `.superdesign/design-system.md` только из продукта пользователя; существующий непустой файл не заменяй;
   - `replica_html_template` только для UI, который уже есть в репозитории;
   - `create-project`, если проекта ещё нет;
   - `create-design-draft` принимает один `-p`. Для существующего экрана этот вызов — репродукция текущего UI репозитория, без пакета Inspo. Пакет доказательств — бриф вариации только для `iterate-design-draft`. Для нового экрана, где состояния «до» нет, тот же пакет можно передать в `create-design-draft`;
   - `iterate-design-draft --mode replace` уточняет выбранное направление. `iterate-design-draft --mode branch` — только когда пользователь просит альтернативы для сравнения;
   - соседние страницы уже подтверждённого черновика — `execute-flow-pages`, не новый `create-design-draft` на каждую;
   - в ответ положи canvas и/или preview, которые CLI напечатал.

   Вне этого набора для доказательств Inspo: `WEBSITE.md`, `extract-website` по URL Inspo или страницам архива, запись архивного `DESIGN.md`, вывода `extract-website` или prompt library в `.superdesign/design-system.md`. `DESIGN.md` сайта в архиве и локальный `design-system.md` — разные файлы.

   Если `create-design-draft` или `iterate-design-draft` завершился ошибкой не из-за авторизации, повтори команду один раз. Если после этого повтора черновик всё ещё не создан, иди по `references/design-with-your-model.md` установленного скилла: временный HTML только в `.superdesign/tmp/` и импорт на канвас. Это не рисунок UI продукта в репозитории и не замена канваса. Ссылку бери из вывода CLI. Исходники продукта не меняй.

   Ошибка авторизации — не этот запасной путь: `login`, затем один повтор команды, как в установленном скилле.

   Если и запасной путь не создал черновик, остановись и скажи, что черновик не создан. Ссылку не выдумывай и промпт на внедрение не отдавай.

   Если черновик создан — отдай напечатанные CLI ссылки и промпт на внедрение.

   Сколько веток — решает просьба пользователя и скилл Superdesign.

Slug и `<VAULT>` для черновика не нужны. Не создавай `10_projects/<slug>/` и не пиши `decisions.md`. Если просят только запись в vault, а `<VAULT>` неизвестен — остановись и спроси путь.

## Пакет доказательств

На каждый выбранный экран:

- URL или slug
- макроструктура
- роли палитры
- шрифтовая иерархия
- разбор фолдов
- переносим: иерархия, ритм, роли цвета, принципы типографики
- не копируем: имя, логотип, текст, картинки, фирменный декор, чужой JSX целиком

## Промпт на внедрение

Отдай отдельным блоком только после созданного черновика. Заполни пункты из запроса. Если после одного вопроса аудитория, обязательные секции или новый/существующий экран так и не названы, пиши `не сказано`. Не выдумывай. Для нового экрана «Состояние «до»» — `нет`. Следующий ход сверстает UI по нему, без повторного исследования.

```markdown
Экран:
Новый или существующий:
Аудитория:
Обязательные секции:
Состояние «до»:
Переносим: иерархия, ритм, роли цвета, принципы типографики.
Не копировать: имя, логотип, текст, картинки, фирменный декор, чужой JSX.
Источники урока (не бренд продукта): URL или slug.
Черновик: <canvas и/или preview URL, которые CLI напечатал; отсутствующую не выдумывай>
```

## Запреты

- Форк `superdesigndev/superdesign-skill` или `Nutlope/inspo`; своя копия их инструкций вместо установленных скиллов.
- Второй MCP-сервер Inspo или смена URL `https://inspomcp.dev/api/mcp`.
- Вызов InspoAI (`inspoai.io`, `inspoai_search_designs`).
- Молча перезаписать существующий `.superdesign/design-system.md` или подменить его заметкой направления.
- Собрать `replica_html_template` со страницы Inspo.
- Вставить чужой JSX, имя, логотип, текст, картинки или фирменный декор в черновик или в продукт.
- Менять исходники продукта. Временный HTML запасного пути остаётся в `.superdesign/tmp/` и уходит на канвас, а не в дерево продукта.
- Имитировать отсутствующий MCP или CLI, в том числе выдуманным preview URL.
- Требовать каталог `scripts/`.
- `extract-website` по URL доказательств Inspo или страницам архива.
- Записывать архивный `DESIGN.md`, вывод `extract-website` или prompt library в `.superdesign/design-system.md`.
- Рисовать UI продукта в репозитории вместо канваса.

## Успех

Агент, прочитавший только этот файл, начинает с одного `recommend` и 1–2 экранов, добавляет остальные инструменты Inspo только по брифу, не копирует бренд и отдаёт черновик Superdesign (ссылка из CLI) плюс промпт на внедрение, не трогая код продукта.

## Fallback

- Нет Inspo MCP: остановись и назови Inspo MCP. Архив не заменяй веб-поиском, экранами по памяти или InspoAI.
- Нет установленного скилла Superdesign или его preflight не стартует (`npx --yes @superdesign/cli@latest`): остановись и назови Superdesign. Глобальный `npm install -g` и голый `superdesign` не ищи. Черновик в файлах продукта не рисуй.
- CLI есть, строка `auth:` говорит, что сессия не авторизована: `npx --yes @superdesign/cli@latest login`, затем команда. Локальную подмену канваса не делай.
- `recommend` или выбранный `get_screen` пустые: скажи, что архив не дал экран, и остановись.
- `create-design-draft` или `iterate-design-draft` не создали черновик после одного повтора: `references/design-with-your-model.md` установленного скилла. Если импорт тоже не создал черновик, ссылку не выдумывай и промпт на внедрение не отдавай.
