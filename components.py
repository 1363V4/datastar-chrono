import json
from html import escape
from uuid import uuid7

import red_pandas as rp
from settings import MAX_GUESSES
from utils import get_today_human

CAPTIONS = (
    ["Cost", "Cost"],
    ["Strength", "Str."],
    ["Durability", "Dur."],
    ["Rarity", "Rar."],
    ["Keywords", "Kw."],
    ["Set", "Set"],
    ["Syndicate", "Syn."],
    ["Immortalized", "Immo"],
)

CAPTIONS_HTML = f"""
<div id="captions" class="gc gt-xs glow">
{
    "".join(
        f'''
    <div data-text="window.outerWidth > 567 ? '{name[0]}' : '{name[1]}'"></div>
'''
        for name in CAPTIONS
    )
}
</div>
"""

HEAD = """
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>CHRONODLE</title>
    <link rel="icon" href="/static/img/chronodle_icon.png" />
    <link rel="stylesheet" href="/static/css/site.css" />
    <link
        rel="stylesheet"
        media="(width > 567px)"
        href="/static/css/desktop.css"
    />
    <script type="importmap">
      { "imports": { "datastar": "https://starbase.zweiundeins.gmbh/c/datastar@5f98646d7d3d/datastar-rocket.js" } }
    </script>
    <script type="module" src="https://starbase.zweiundeins.gmbh/c/autoloader.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/animejs/dist/bundles/anime.umd.min.js"></script>
    <script>
        const { animate } = anime;
    </script>
    <script type="module" src="/static/js/site.js"></script>
</head>
"""

cards = rp.Table("db/cards.csv")
AGENTS = cards.where(type=["Immortalized Agent", "Agent"])
AGENTS = [{"value": agent, "label": cards[agent].name} for agent in AGENTS]

SELECT = f"""
<sb-select
options="{escape(json.dumps(AGENTS))}"
value=""
data-bind:dropdown
data-on:change="@post('/guess/' + $dropdown)"
placeholder="Pick an agent"
searchable
clearable>
</sb-select>
"""
# escape was needed here to fix A'kon bug


def keywords(value):
    return "".join(f"<span>{k}</span>" for k in value.split("/"))


def syndicate_icon(syndicate):
    return f"<img src='/static/img/syndicates/{syndicate}.png' alt='{syndicate}' />"


def row(value_colors, animate=False):
    attrs = f" id='{uuid7()}' data-init='animateRow(el)'" if animate else ""
    cells = "".join(
        f"<div data-color='{color}' class='gc'><span>{value}</span></div>"
        for value, color in value_colors
    )
    return f"<row{attrs}>{cells}</row>"


def empty_row():
    return f"<row>{'<div></div>' * len(CAPTIONS)}</row>"


def board(results):
    last = len(results) - 1
    rows = [
        row(value_color, animate=(n == last)) for n, value_color in enumerate(results)
    ]
    rows += [empty_row()] * (MAX_GUESSES - len(rows))
    return f'<div id="fake" class="gc">{"".join(rows)}</div>'


def game_page():
    return f"""
<!doctype html>
<html lang="en">
    {HEAD}
    <body>
        <div id="result" class="go gc"></div>
        <div class="gg01d gf gc">
            <div id="left" class="gc gt-s">
                <a href="/">
                    <h1>CHRONODLE</h1>
                </a>
                {SELECT}
                <div id="date" class="gc gt-xs">
                {get_today_human()}
                </div>
            </div>
            <div id="right" class="gc gt-s">
                <div id="answers">
                    {CAPTIONS_HTML}
                    {board([])}
                </div>
                <footer class="gc gt-xs">
                    <p>No cookies. No AI. <a href="/feedback">Feedback?</a></p>
                </footer>
            </div>
        </div>
    </body>
</html>
"""


# def dropdown_results(agents):
#     options = "".join(
#         f"""<div class="agent_select" data-on:click="@post('/guess/{card_id}')">{name}</div>"""
#         for card_id, name in agents
#     )
#     return f'<div id="dropdown_results">{options}</div>'


def result_overlay(card, won):
    verdict, state = ("Victory!", "win") if won else ("Defeat...", "loss")
    return f"""
        <div
        id="result"
        class="go gc gp-m gt-s surface"
        data-signals:_closed="true"
        data-init="setTimeout(() => $_closed=false, 7000)"
        data-show="!$_closed">
                <h2 class="gt-lverdict {state}">{verdict}</h2>
                <p>Agent of the day:</p>
                <p class="gm-xs gt-m glow">{card.name}</p>
                <div
                class="gz gc button"
                data-on:click="$_closed = true">
                    <img src="/static/img/button-lg.webp" />
                    <p>Close</p>
                </div>
        </div>
        """


def redirect_home():
    return "<body><script>window.location.href = '/'</script></body>"


def thanks():
    return "<p id='f_area'>Thanks!</p>"
