import time
from random import choice

from async_lru import alru_cache

from settings import AGENTS, MAX_GUESSES, cards, corrects


def get_today():
    return time.strftime("%F", time.gmtime())


def get_today_human():
    return time.strftime("%A %d %B %Y", time.gmtime())


def correct_of_day(day):
    row = corrects.search(date=day)
    if row is None:  # first guess of the day
        row = corrects.add(date=day, correct=choice(list(AGENTS)))
    return str(corrects[row].correct)


def game_over(guesses, correct):
    return correct in guesses or len(guesses) >= MAX_GUESSES


@alru_cache(maxsize=700)
async def guesstimate(guess, correct):
    value_colors = []
    guess = cards[guess]
    correct = cards[correct]

    if guess.cost == correct.cost:
        value_colors += [(guess.cost, "green")]
    elif int(guess.cost) > int(correct.cost):
        value_colors += [(f"{guess.cost} ↓", "yellow")]
    else:
        value_colors += [(f"{guess.cost} ↑", "yellow")]

    if guess.strength == correct.strength:
        value_colors += [(guess.strength, "green")]
    elif int(guess.strength) > int(correct.strength):
        value_colors += [(f"{guess.strength} ↓", "yellow")]
    else:
        value_colors += [(f"{guess.strength} ↑", "yellow")]

    if guess.durability == correct.durability:
        value_colors += [(guess.durability, "green")]
    elif int(guess.durability) > int(correct.durability):
        value_colors += [(f"{guess.durability} ↓", "yellow")]
    else:
        value_colors += [(f"{guess.durability} ↑", "yellow")]

    if guess.rarity == correct.rarity:
        value_colors += [(guess.rarity, "green")]
    else:
        value_colors += [(f"{guess.rarity}", "yellow")]

    keywords = "<br>".join(guess.keywords.split("/"))
    if guess.keywords == correct.keywords:
        value_colors += [(keywords, "green")]
    elif set(guess.keywords.split("/")).intersection(correct.keywords.split("/")):
        value_colors += [(f"{keywords}", "yellow")]
    else:
        value_colors += [(f"{keywords}", "red")]

    if guess.set == correct.set:
        value_colors += [(guess.set, "green")]
    else:
        value_colors += [(f"{guess.set}", "red")]

    syndicate_img = (
        f"<img src='/static/img/syndicates/{guess.syndicate.lower()}.png' />"
    )
    if guess.syndicate == correct.syndicate:
        value_colors += [(syndicate_img, "green")]
    else:
        value_colors += [(f"{syndicate_img}", "red")]

    immo_guess = ["No", "Yes"][guess.type == "Immortalized Agent"]
    immo_correct = ["No", "Yes"][correct.type == "Immortalized Agent"]
    if immo_guess == immo_correct:
        value_colors += [(immo_guess, "green")]
    else:
        value_colors += [(immo_guess, "red")]

    return value_colors
