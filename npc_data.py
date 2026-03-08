import random

names = [
    "Wizard Greg",
    "Mysterious Merchant",
    "Ancient Math Guardian",
    "Dave the Sandwich Keeper",
    "Suspicious Librarian",
    "Side Character #42"
    "Gladwyn the Great",
    "Wandering Trader",
    "Kevin from Calculus Class",
    "Yash the Enigmatic",
    "Shlok the Belly-Stroker",
    "Kim the Coffee Connoisseur",
    "Pyglygg the Terrible",
    "Professor Paradox",
    "Sphinx the Riddler",
    "Wragnath the Cursed",
    "Faraday the Obscure",
    "Evil Witch",
    "Civilian NPC",
    "Random Stranger",
    "Your Dad",
    "Your Mom",
    "Your Sibling",
    "Bob the Builder",
    "NPC #12345",
    "Old Man Jenkins",
    "Procrastinating Student",
    "Sleepy Janitor",
    "Handsome Stranger",
    "Shiv the Goat"
]

quests = [
    "Find his missing sandwich",
    "Survive tomorrow's calculus test",
    "Retrieve the forbidden homework",
    "Buy him a burrito",
    "Return the cursed textbook",
    "Defeat the evil math monster",
    "Help his grandma cross the street",
    "Give him a high five",
    "Find the secret to eternal knowledge",
    "Defeat Pyglygg the Terrible",
    "Find the lost city of Mathlantis",
    "Solve the riddle of the Sphinx",
    "Give him a coffee",
    "Bake cookies",
    "Stroke Shlok's belly",
    "Find the meaning of life",
    "Help him procrastinate",
    "Clean his closet",
    "Do his laundry",
    "Help him find his keys",
    "Give him a hug",
    "Teach him how to code",
    "Help him win the lottery",
    "Find the legendary free pizza slice",
    "Help him get a date",
    "Help him find his lost sock",
    "Help him find his lost shoe",
    "Help him find his lost homework",
    "Help him find his lost pen",
    "Give him a knuckle sandwich",
    "Offer him a free nap time",
    "Quote him a random math joke",
    "Give him a nickname",
    "Help him name his kids"
]

speech_bubbles = [
    "I'm so hungry",
    "I have a math test tomorrow",
    "I lost my homework",
    "I need a burrito",
    "This textbook is cursed",
    "I think there's a monster in my math book",
    "My grandma needs help crossing the street",
    "I just want a high five",
    "I want to become omniscient",
    "I can't even pronounce Pyglygg's name",
    "I want to find Mathlantis",
    "I have a riddle for you",
    "I need coffee",
    "I want to bake cookies",
    "Stroke my belly",
    "What's the meaning of life?",
    "I should probably start my homework",
    "My closet is a mess",
    "I have so much laundry to do",
    "I lost my keys again",
    "I just want a hug",
    "Teach me how to code",
    "I'm so unlucky",
    "Where's the free pizza slice?",
    "I need a hot date",
    "I lost my sock again",
    "I lost my shoe again",
    "I lost my homework again",
    "I lost my pen again",
    "I want a knuckle sandwich",
    "I could really use a nap right now",
    "Tell me a math joke",
    "Give me a nickname",
    "Help me name my kids"
]
                  

difficulties = ["Easy", "Medium", "Hard", "Impossible"]

rewards = [
    "+5 XP",
    "+10 XP",
    "+15 XP",
    "+20 XP",
    "+25 XP",
    "+5 Gold",
    "+10 Gold",
    "+10 Strength"
    "+10 Knowledge",
    "+15 Energy",
]

rarities = ["Common", "Uncommon", "Rare", "Epic", "Legendary"]


def generate_npc():
    quest_idx = random.randint(0, len(quests) - 1)
    return {
        "name": random.choice(names),
        "quest": quests[quest_idx],
        "speech_bubble": speech_bubbles[quest_idx],
        "difficulty": random.choice(difficulties),
        "reward": random.choice(rewards),
        "rarity": random.choice(rarities)
    }