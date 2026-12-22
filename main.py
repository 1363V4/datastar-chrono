from pathlib import Path
from uuid import uuid7

import components as h
import red_dwarf as rd
from settings import AGENTS, cards, feedbacks, games
from utils import correct_of_day, game_over, get_today, guesstimate

INDEX = Path("static/templates/index.html").read_text()
FEEDBACK = Path("static/templates/feedback.html").read_text()
GAME = Path("static/templates/game.html").read_text()


@rd.before_request
def check_token(request):
    if request.path == "/":
        return
    if not request.cookies.get("user_id"):
        return rd.redirect("/")


@rd.get("/")
async def index(r):
    if not r.cookies.get("user_id"):
        user_id = str(uuid7())
        return rd.html(INDEX, cookies={"user_id": user_id})
    return rd.html(INDEX)


@rd.get("/feedback")
async def feedback(r):
    return rd.html(FEEDBACK)


@rd.post("/feedback")
async def save_feedback(r):
    feedback = r.signals.get("feedback")
    if feedback and len(feedback) < 666:
        feedbacks.add(feedback=feedback)
    return rd.html(h.thanks())


@rd.get("/game")
async def game(r):
    user_id = r.cookies.get("user_id")
    today = get_today()
    if games.search(user_id=user_id, date=today) is None:
        games.add(user_id=user_id, date=today)
    return rd.html(h.game_page())


# @rd.post("/dropdown")
# async def dropdown(r):
#     # remarque, j'peux envoyer tout et filter avec du data-signal
#     dropdown = r.signals.get("dropdown", "").lower()
#     possibles = []
#     if dropdown and len(dropdown) < 666:
#         for card in AGENTS:
#             if dropdown in cards[card].name.lower():
#                 possibles += [(card, cards[card].name)]
#     return rd.html(h.dropdown_results(possibles))
# finalement je suis parti avec un component starbase


async def _render(game):
    row = games[game]
    guesses = row.guesses
    guesses = guesses.split("/") if guesses else []
    correct = correct_of_day(row.date)
    results = [await guesstimate(guess, correct) for guess in guesses]
    html = h.board(results)
    if game_over(guesses, correct):
        html += h.result_overlay(results, cards[correct], won=correct in guesses)
    return html


@rd.post("/guess/<card>")
async def guess(r):
    card = r.params.get("card")
    user_id = r.cookies.get("user_id")
    if not card or not user_id or card not in AGENTS:
        return rd.empty()

    today = get_today()
    game = games.search(user_id=user_id, date=today)
    if game is None:
        return rd.html(h.redirect_home())

    correct = correct_of_day(today)

    guesses = games[game].guesses
    guesses = guesses.split("/") if guesses else []

    if card in guesses or game_over(guesses, correct):
        html = await _render(game)
        return rd.html(html)

    guesses.append(card)
    games.update(game, guesses="/".join(guesses))

    html = await _render(game)
    return rd.html(html)


@rd.get("/cheat")
async def cheat(r):
    html = h.cheat_page()
    return rd.html(html)

@rd.post("/cheat/<card>")
async def cheat_post(r):
    card_id = r.params.get("card")
    user_id = r.cookies.get("user_id")
    if not card_id or not user_id or card_id not in AGENTS:
        return rd.empty()

    card = cards[card_id]
    delta = [+1, -1][card.type == "Immortalized Agent"]
    other_card = cards[int(card_id) + delta]
    html = f'''<div id='cheat'>
    <p>{card.name} is an <b>{card.type}</b></p>
    <p>The {other_card.type} is <b>{other_card.name}</b>.</p>
    </div>'''
    return rd.html(html)


# rd.run(sock="/run/legovh/chrono.sock")
rd.run(reload=True)
