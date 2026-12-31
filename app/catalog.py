"""Small, locally curated teaching catalog. Descriptions are original summaries.

IMDb identifiers link to title pages. Optional import_imdb.py verifies metadata
against IMDb's personal/non-commercial dataset for local classroom use.
"""
from pathlib import Path
import json
import os

# id, title, year, type, genres, original description
SEED = [
    ("tt1684562", "The Fall Guy", 2024, "Movie", "Action,Comedy,Thriller", "A stunt performer searches for a missing movie star while navigating a chaotic film set, dangerous chases and a playful romance."),
    ("tt12593682", "Bullet Train", 2022, "Movie", "Action,Comedy,Thriller", "A group of rival assassins collide aboard a high-speed train in a stylish, fast and darkly comic mission."),
    ("tt5177120", "The Ministry of Ungentlemanly Warfare", 2024, "Movie", "Action,Adventure,Comedy", "A covert team of eccentric soldiers undertakes a daring wartime sabotage mission with brisk action and irreverent humor."),
    ("tt16431870", "The Family Plan", 2023, "Movie", "Action,Comedy,Thriller", "A suburban dad with a secret past takes his family on a road trip that turns into a humorous escape from dangerous pursuers."),
    ("tt15314262", "The Beekeeper", 2024, "Movie", "Action,Thriller", "A quiet beekeeper with a mysterious background launches a violent campaign against a powerful fraud network."),
    ("tt1745960", "Top Gun: Maverick", 2022, "Movie", "Action,Drama,Thriller", "An experienced pilot trains a new group of aviators for a dangerous mission filled with high-speed flight and personal stakes."),
    ("tt2906216", "Dungeons & Dragons: Honor Among Thieves", 2023, "Movie", "Action,Adventure,Comedy", "A mismatched group of adventurers uses magic, teamwork and wit to recover a stolen relic in a lighthearted fantasy quest."),
    ("tt1375666", "Inception", 2010, "Movie", "Action,Adventure,Sci-Fi", "A team of dream thieves enters layered worlds of the mind for a complex and suspenseful heist."),
    ("tt1392190", "Mad Max: Fury Road", 2015, "Movie", "Action,Adventure,Sci-Fi", "A relentless desert chase follows fugitives fighting to escape a tyrant in a brutal post-apocalyptic wasteland."),
    ("tt9288030", "Reacher", 2022, "TV series", "Action,Crime,Thriller", "A former military investigator travels the country and uses his skills to unravel conspiracies and confront dangerous criminals."),
    ("tt13918776", "The Night Agent", 2023, "TV series", "Action,Drama,Thriller", "A low-level FBI agent answers an emergency phone and is drawn into a fast-moving political conspiracy."),
    ("tt5875444", "Slow Horses", 2022, "TV series", "Action,Drama,Thriller", "A dysfunctional team of British intelligence officers handles dangerous espionage cases with sharp, dark humor."),
    ("tt16030542", "The Recruit", 2022, "TV series", "Action,Adventure,Thriller", "A young CIA lawyer is pulled into risky international espionage, mixing tense missions with fish-out-of-water comedy."),
    ("tt14044212", "Mr. & Mrs. Smith", 2024, "TV series", "Action,Adventure,Drama", "Two strangers become undercover partners in a spy operation, balancing dangerous assignments with a complicated relationship."),
    ("tt13064902", "FUBAR", 2023, "TV series", "Action,Comedy,Thriller", "A veteran spy discovers his daughter is also a CIA operative, leading to chaotic missions and family comedy."),
    ("tt13210838", "The Gentlemen", 2024, "TV series", "Comedy,Crime,Drama", "An aristocratic heir discovers a criminal enterprise on his estate and navigates eccentric gangsters with dry wit."),
    ("tt8367814", "The Gentlemen", 2019, "Movie", "Action,Comedy,Crime", "A stylish crime boss tries to sell his empire, setting off a tangled battle of clever schemes and dark comedy."),
    ("tt14452776", "The Bear", 2022, "TV series", "Comedy,Drama", "A talented chef returns to Chicago to run a small restaurant, facing emotional pressure and moments of humor in a busy kitchen."),
    ("tt11691774", "Only Murders in the Building", 2021, "TV series", "Comedy,Crime,Mystery", "Three neighbors with a shared love of true crime investigate suspicious deaths in their apartment building with playful banter."),
    ("tt14269590", "Poker Face", 2023, "TV series", "Crime,Drama,Mystery", "A drifter who can detect lies travels across America and solves unusual murders in a witty mystery series."),
    ("tt8946378", "Knives Out", 2019, "Movie", "Comedy,Crime,Drama", "A detective investigates the death of a wealthy novelist as his eccentric family reveals secrets in a witty murder mystery."),
    ("tt11564570", "Glass Onion: A Knives Out Mystery", 2022, "Movie", "Comedy,Crime,Drama", "A clever detective joins wealthy friends on a private island where a party becomes a colorful and humorous murder mystery."),
    ("tt9764362", "The Menu", 2022, "Movie", "Comedy,Horror,Thriller", "An exclusive island restaurant serves a strange and increasingly sinister dinner to a group of privileged guests."),
    ("tt6710474", "Everything Everywhere All at Once", 2022, "Movie", "Action,Adventure,Sci-Fi", "A laundromat owner leaps between alternate universes in a wild, funny and emotional adventure with martial arts."),
    ("tt8093700", "The Woman King", 2022, "Movie", "Action,Drama,History", "A formidable unit of warriors defends a West African kingdom through intense battles and a story of leadership."),
    ("tt15239678", "Dune: Part Two", 2024, "Movie", "Adventure,Drama,Sci-Fi", "A young noble joins desert fighters on an alien world in an epic science fiction story of prophecy and war."),
    ("tt9362722", "Spider-Man: Across the Spider-Verse", 2023, "Movie", "Action,Adventure,Animation", "Miles Morales travels across colorful animated dimensions and meets a team of spider heroes in a lively family adventure."),
    ("tt29623480", "The Wild Robot", 2024, "Movie", "Adventure,Animation,Family", "A robot stranded on an island learns to care for wildlife in a warm animated adventure about friendship and belonging."),
    ("tt6718170", "The Super Mario Bros. Movie", 2023, "Movie", "Adventure,Animation,Comedy", "Two brothers enter a colorful fantasy world filled with playful challenges, music and family-friendly action."),
    ("tt11280740", "Severance", 2022, "TV series", "Drama,Mystery,Sci-Fi", "Office workers have their work memories separated from their personal lives and begin uncovering unsettling corporate secrets."),
    ("tt4574334", "Stranger Things", 2016, "TV series", "Drama,Horror,Sci-Fi", "A group of friends discovers a secret dimension and confronts supernatural threats in a suspenseful small town."),
    ("tt8111088", "The Mandalorian", 2019, "TV series", "Action,Adventure,Sci-Fi", "A lone bounty hunter protects a mysterious child while traveling through a vast galaxy of dangerous worlds."),
    ("tt3581920", "The Last of Us", 2023, "TV series", "Action,Drama,Adventure", "A hardened survivor escorts a teenager across a devastated world in a tense and emotional post-apocalyptic journey."),
]

def get_catalog():
    items = [dict(id=i, title=t, year=y, type=k, genres=g.split(","), description=d) for i,t,y,k,g,d in SEED]
    verified = Path("data/local/verified.json")
    if verified.exists() and os.getenv("CINESIGNAL_PUBLIC_DEMO") != "1":
        metadata = json.loads(verified.read_text(encoding="utf-8"))
        for item in items:
            row = metadata.get(item["title"] + "|" + str(item["year"]))
            if row:
                item.update({k: row[k] for k in ("id", "title", "year", "type", "genres") if row.get(k)})
                item["verified"] = True
    return items
