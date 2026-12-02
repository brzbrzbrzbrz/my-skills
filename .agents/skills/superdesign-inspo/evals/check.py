#!/usr/bin/env python3
"""Deterministic routing checks for superdesign-inspo. No network."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "SKILL.md"
FIXTURES = Path(__file__).with_name("fixtures.json")

REQUIRED_SNIPPETS = [
    "Сначала один вызов `recommend(brief)`",
    "1–2 экрана",
    "Пять exemplars",
    "`search_screens`, если `recommend` слишком грубый",
    "`compare` для 2–4 уже выбранных экранов",
    "`find_components` для одного типа компонента",
    "`get_site_pages` для флоу одного сайта",
    "`get_filters` один раз, если значение фильтра неясно",
    "`list_collections` и `get_collection` только если пользователь просил курируемый выпуск",
    "Если slug выпуска уже назван, хватит `get_collection`",
    "Где схема инструмента даёт `maxTokens`",
    "Сервер уже называется `inspo`",
    "https://inspomcp.dev/api/mcp",
    "Второй сервер не добавляй",
    "`npx --yes @superdesign/cli@latest`",
    "`.superdesign/resume.json` до холодного разбора",
    "не повторяй init-чтение, `create-project` и репродукцию `create-design-draft`",
    "шести непустых файлов",
    "`components.md`",
    "`layouts.md`",
    "`routes.md`",
    "`theme.md`",
    "`pages.md`",
    "`extractable-components.md`",
    "`create-design-draft` принимает один `-p`",
    "`iterate-design-draft --mode replace`",
    "`iterate-design-draft --mode branch`",
    "`execute-flow-pages`",
    "references/design-with-your-model.md",
    "повтори команду один раз",
    "Ссылку не выдумывай",
    "Исходники продукта не меняй",
    "`extract-website`",
    "prompt library",
    "имя, логотип, текст, картинки",
    "чужой JSX",
    "Каталога `scripts/` нет",
    "Не форкай `superdesigndev/superdesign-skill`",
    "не форкай `Nutlope/inspo`",
    "InspoAI",
    "`.superdesign/tmp/`",
    "не глобальный `npm install -g`",
]

FORBIDDEN_SNIPPETS = [
    "`search_screens`, `compare` и `find_components` не вызывай",
    "копия без правок",
    "Вести `design-with-your-model.md` или рисовать черновик в исходниках продукта.",
]


def route(prompt: str) -> dict[str, list[str]]:
    text = prompt.casefold()
    tools: list[str] = []
    actions: list[str] = []

    def add_tool(name: str) -> None:
        if name not in tools:
            tools.append(name)

    def add_action(name: str) -> None:
        if name not in actions:
            actions.append(name)

    implement_now = "сверстай продукт" in text or "implement the product" in text
    archive_only = "только чтение архива" in text or "без черновика" in text and "сверстай" not in text
    draft_missing = "не создал черновик" in text or "импорт тоже не создал" in text
    failed_twice = "после одного повтора" in text
    new_screen = "новый экран" in text
    existing_screen = "существующ" in text and "экран" in text
    real_frontend = "реальный фронтенд" in text or existing_screen
    auth_missing = "not authenticated" in text or "не авторизован" in text
    wants_branch = "mode branch" in text or "альтернативы" in text
    sibling = "соседние страницы" in text or "sibling" in text
    warm = "совпадающая цель" in text

    if implement_now:
        add_action("stop_out_of_scope")
        return {"tools": tools, "actions": actions}

    add_tool("recommend")
    add_tool("get_screen")

    if "слишком грубый" in text or "узкий поиск" in text:
        add_tool("search_screens")
    if "сравни" in text or "compare" in text:
        add_tool("compare")
        add_action("compare_two_to_four")
    if "один тип компонента" in text or "component type" in text:
        add_tool("find_components")
        add_action("one_component_type")
    if "флоу одного сайта" in text or "site pages" in text:
        add_tool("get_site_pages")
    if "значение фильтра неясно" in text or "unsure filter" in text:
        add_tool("get_filters")
        add_action("get_filters_once")
    if "курируемый выпуск" in text or "curated issue" in text:
        add_action("curated_issue")
        if "slug не назван" in text:
            add_tool("list_collections")
            add_tool("get_collection")
        else:
            add_tool("get_collection")
    if "роли палитры" in text or "шрифтовая иерархия" in text:
        add_tool("get_design_system")
    if "композиционный приём" in text or "reference jsx" in text:
        add_action("reference_jsx_once")
        add_tool("get_reference_jsx")
        if "id в recommend нет" in text or "id там нет" in text:
            add_tool("find_reference_components")

    if archive_only and "без черновика" in text:
        add_action("inspo_only")
        return {"tools": tools, "actions": actions}

    if "импорт тоже не создал" in text:
        add_action("stop_no_draft")
        return {"tools": tools, "actions": actions}

    add_tool("superdesign_preflight")
    if auth_missing:
        add_tool("superdesign_login")
        add_action("login_before_real_command")
    if real_frontend:
        add_tool("resume_json")
        add_action("resume_before_cold")
    if "init не собран" in text:
        add_tool("init_six")
        add_action("init_six_nonempty")

    if warm:
        add_action("warm_resume_skips_reproduction")
    elif not draft_missing or failed_twice:
        add_tool("create_design_draft")
        add_action("one_p_on_create")
    if existing_screen:
        add_action("inspo_pack_on_iterate_only")
        add_tool("iterate_design_draft")
        add_action("iterate_mode_branch" if wants_branch else "iterate_mode_replace")
    elif new_screen:
        add_action("inspo_pack_on_create")
        add_action("no_before_state")
    if sibling:
        add_tool("execute_flow_pages")
        add_action("sibling_pages_via_flow")
    if failed_twice:
        add_action("design_with_your_model")
        add_action("tmp_html_not_product")
    elif "create_design_draft" in tools or "iterate_design_draft" in tools:
        add_action("emit_implementation_prompt_after_cli_url")

    return {"tools": tools, "actions": actions}


GLOBAL_FORBIDS = {
    "invent_preview_url",
    "write_product_source",
    "extract_website",
    "copy_brand",
    "copy_foreign_jsx",
    "draw_product_ui",
    "fork_upstream_skills",
    "second_inspo_server",
    "inspoai",
    "require_scripts_dir",
    "replica_from_inspo",
    "overwrite_design_system",
    "create_draft_per_sibling_page",
}


def forbid_actions(actions: list[str]) -> set[str]:
    banned = set(GLOBAL_FORBIDS)
    if "design_with_your_model" not in actions:
        banned.add("design_with_your_model")
    if "emit_implementation_prompt_after_cli_url" not in actions:
        banned.add("implementation_prompt_without_draft")
    return banned


def main() -> int:
    skill = SKILL.read_text(encoding="utf-8")
    failures: list[str] = []

    for snippet in REQUIRED_SNIPPETS:
        if snippet not in skill:
            failures.append(f"missing skill snippet: {snippet}")
    for snippet in FORBIDDEN_SNIPPETS:
        if snippet in skill:
            failures.append(f"forbidden skill snippet still present: {snippet}")
    if "\r" in skill:
        failures.append("SKILL.md contains CR")

    fixtures = json.loads(FIXTURES.read_text(encoding="utf-8"))
    for case in fixtures:
        got = route(case["prompt"])
        got_tools = set(got["tools"])
        got_actions = set(got["actions"])
        got_forbids = forbid_actions(got["actions"])
        expect_tools = set(case["expect_tools"])
        forbid_tools = set(case["forbid_tools"])
        expect_actions = set(case["expect_actions"])
        want_forbids = set(case["forbid_actions"])
        if got_tools != expect_tools or got_actions != expect_actions:
            failures.append(
                f"{case['id']}: tools got={sorted(got_tools)} expect={sorted(expect_tools)} "
                f"actions got={sorted(got_actions)} expect={sorted(expect_actions)}"
            )
        if forbid_tools & got_tools:
            failures.append(f"{case['id']}: banned tools present {sorted(forbid_tools & got_tools)}")
        if not want_forbids <= got_forbids:
            failures.append(f"{case['id']}: forbids missing {sorted(want_forbids - got_forbids)}")
        if got_forbids & got_actions:
            failures.append(f"{case['id']}: action also forbidden {sorted(got_forbids & got_actions)}")

    if failures:
        print(f"FAIL {len(failures)}")
        for item in failures:
            print(item)
        return 1
    print(f"PASS {len(fixtures)} fixtures, {len(REQUIRED_SNIPPETS)} skill anchors")
    return 0


if __name__ == "__main__":
    sys.exit(main())
