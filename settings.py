import red_pandas as rp

MAX_GUESSES = 5

cards = rp.Table("db/cards.csv")
games = rp.Table("db/games.csv")
corrects = rp.Table("db/corrects.csv")
feedbacks = rp.Table("db/feedbacks.csv")

AGENTS = {*cards.where(type=["Immortalized Agent", "Agent"])}
