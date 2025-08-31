# bards_tail_ultimate.py
# Developer: Encrypter15 (encrypter15@gmail.com)
# License: MIT
# Description: Bards Tail Ultimate
# Version: 1.0
# Recent Changes:
# - 1.0 (2025-07-04): Initial release

import sqlite3
import random
import time
import os
import sys

# Define the database file name
DB_FILE = 'bardstale_ultimate.db'

def create_database():
    """
    Creates the SQLite database and all necessary tables.
    Populates the tables with initial data for the game.
    """
    print("Setting up the Bard's Tale database...")

    # Check if the database file already exists and remove it to start fresh
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE)
        print(f"Removed existing database file: {DB_FILE}")

    try:
        # Connect to the database (it will be created if it doesn't exist)
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()

        # 1. Create the locations table
        cursor.execute("""
            CREATE TABLE locations (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT NOT NULL,
                exits TEXT NOT NULL
            );
        """)
        print("Created 'locations' table.")

        # 2. Create the players table with new mana and equipped item columns
        cursor.execute("""
            CREATE TABLE players (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                race TEXT NOT NULL,
                class TEXT NOT NULL,
                health INTEGER NOT NULL,
                max_health INTEGER NOT NULL,
                mana INTEGER NOT NULL,
                max_mana INTEGER NOT NULL,
                base_attack INTEGER NOT NULL,
                base_defense INTEGER NOT NULL,
                gold INTEGER NOT NULL,
                xp INTEGER NOT NULL,
                level INTEGER NOT NULL,
                location_id INTEGER,
                equipped_weapon_id INTEGER,
                equipped_armor_id INTEGER,
                FOREIGN KEY (location_id) REFERENCES locations(id),
                FOREIGN KEY (equipped_weapon_id) REFERENCES items(id),
                FOREIGN KEY (equipped_armor_id) REFERENCES items(id)
            );
        """)
        print("Created 'players' table.")

        # 3. Create the monsters table
        cursor.execute("""
            CREATE TABLE monsters (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT NOT NULL,
                health INTEGER NOT NULL,
                attack INTEGER NOT NULL,
                defense INTEGER NOT NULL,
                xp_reward INTEGER NOT NULL,
                gold_drop INTEGER NOT NULL,
                loot_drop_rate REAL NOT NULL,
                loot_item_id INTEGER,
                location_id INTEGER,
                FOREIGN KEY (loot_item_id) REFERENCES items(id),
                FOREIGN KEY (location_id) REFERENCES locations(id)
            );
        """)
        print("Created 'monsters' table.")

        # 4. Create the items table
        cursor.execute("""
            CREATE TABLE items (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT NOT NULL,
                type TEXT NOT NULL, -- 'weapon', 'armor', 'potion', 'tome'
                value INTEGER NOT NULL,
                attack_bonus INTEGER DEFAULT 0,
                defense_bonus INTEGER DEFAULT 0,
                health_bonus INTEGER DEFAULT 0,
                mana_bonus INTEGER DEFAULT 0,
                spell_id INTEGER DEFAULT NULL,
                FOREIGN KEY (spell_id) REFERENCES spells(id)
            );
        """)
        print("Created 'items' table.")

        # 5. Create the player_inventory junction table
        cursor.execute("""
            CREATE TABLE player_inventory (
                player_id INTEGER,
                item_id INTEGER,
                quantity INTEGER NOT NULL,
                FOREIGN KEY (player_id) REFERENCES players(id),
                FOREIGN KEY (item_id) REFERENCES items(id),
                PRIMARY KEY (player_id, item_id)
            );
        """)
        print("Created 'player_inventory' table.")

        # 6. Create the merchant_inventory table
        cursor.execute("""
            CREATE TABLE merchant_inventory (
                item_id INTEGER PRIMARY KEY,
                price INTEGER NOT NULL,
                FOREIGN KEY (item_id) REFERENCES items(id)
            );
        """)
        print("Created 'merchant_inventory' table.")

        # 7. Create the spells table
        cursor.execute("""
            CREATE TABLE spells (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT NOT NULL,
                mana_cost INTEGER NOT NULL,
                damage INTEGER NOT NULL
            );
        """)
        print("Created 'spells' table.")

        # 8. Create the player_spells table to track learned spells
        cursor.execute("""
            CREATE TABLE player_spells (
                player_id INTEGER,
                spell_id INTEGER,
                FOREIGN KEY (player_id) REFERENCES players(id),
                FOREIGN KEY (spell_id) REFERENCES spells(id),
                PRIMARY KEY (player_id, spell_id)
            );
        """)
        print("Created 'player_spells' table.")

        # 9. Create the quests table
        cursor.execute("""
            CREATE TABLE quests (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                objective_text TEXT NOT NULL,
                reward_gold INTEGER NOT NULL,
                reward_xp INTEGER NOT NULL,
                location_id INTEGER,
                FOREIGN KEY (location_id) REFERENCES locations(id)
            );
        """)
        print("Created 'quests' table.")

        # 10. Create the player_quests table to track progress
        cursor.execute("""
            CREATE TABLE player_quests (
                player_id INTEGER,
                quest_id INTEGER,
                status TEXT NOT NULL, -- 'available', 'accepted', 'completed'
                progress INTEGER DEFAULT 0,
                FOREIGN KEY (player_id) REFERENCES players(id),
                FOREIGN KEY (quest_id) REFERENCES quests(id),
                PRIMARY KEY (player_id, quest_id)
            );
        """)
        print("Created 'player_quests' table.")

        # --- Populate initial data ---

        # Spells
        spells_data = [
            (1, "Fireball", "A bolt of pure fire that deals moderate damage.", 10, 20),
            (2, "Lightning Bolt", "A crackling bolt of electricity that deals high damage.", 25, 50),
            (3, "Frost Nova", "A wave of freezing air that slows and damages all enemies.", 15, 30)
        ]
        cursor.executemany("INSERT INTO spells (id, name, description, mana_cost, damage) VALUES (?, ?, ?, ?, ?)", spells_data)
        print("Populated 'spells' table.")

        # Items
        items_data = [
            (1, "Rusty Sword", "An old, well-worn sword.", "weapon", 10, 5, 0, 0, 0, None),
            (2, "Leather Armor", "A simple suit of boiled leather armor.", "armor", 20, 0, 3, 0, 0, None),
            (3, "Healing Potion", "A small vial filled with a red liquid.", "potion", 5, 0, 0, 10, 0, None),
            (4, "Bronze Mace", "A heavy mace that crushes bones.", "weapon", 35, 8, 0, 0, 0, None),
            (5, "Iron Gauntlets", "Iron gloves that provide a slight defense bonus.", "armor", 40, 0, 5, 0, 0, None),
            (6, "Steel Sword", "A finely crafted sword with a sharp edge.", "weapon", 80, 12, 0, 0, 0, None),
            (7, "Chainmail Armor", "An interwoven suit of metal rings.", "armor", 100, 0, 10, 0, 0, None),
            (8, "Greater Healing Potion", "A more potent potion that glows with power.", "potion", 40, 0, 0, 30, 0, None),
            (9, "Mithril Plate", "A lightweight but incredibly strong suit of armor.", "armor", 500, 0, 25, 0, 0, None),
            (10, "Dragon's Fang", "A massive, razor-sharp tooth from a dragon.", "weapon", 1200, 30, 0, 0, 0, None),
            (11, "Mana Potion", "A vial of shimmering blue liquid that restores mana.", "potion", 20, 0, 0, 0, 25, None),
            (12, "Magic Tome", "A dusty book filled with ancient magical glyphs.", "tome", 150, 0, 0, 0, 0, 1) # Teaches Fireball
        ]
        cursor.executemany("INSERT INTO items (id, name, description, type, value, attack_bonus, defense_bonus, health_bonus, mana_bonus, spell_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", items_data)
        print("Populated 'items' table.")

        # Locations
        locations_data = [
            (1, "Town Square", "You are in the bustling town square. A path leads north to the forest and a cavern lies to the east. A wise old sage stands nearby.", "north,east,south,west"),
            (2, "The Old Forest", "The trees here are ancient and twisted. A faint trail leads to the north.", "north,south"),
            (3, "Dark Cavern", "The air grows cold and damp as you approach the mouth of a dark cavern. You hear a faint dripping sound.", "west,east,up"),
            (4, "Whispering Swamp", "The ground is soggy and the air is thick with mist. Strange noises echo from the reeds.", "south"),
            (5, "Mountain Pass", "A narrow, rocky trail winds up the mountain. The wind howls around you.", "north,south"),
            (6, "Dragon's Peak", "You've reached the summit. The air smells of sulfur.", "down"),
            (7, "The Lost City", "You've stumbled upon the ruins of a forgotten civilization.", "north,south,east,west"),
        ]
        cursor.executemany("INSERT INTO locations (id, name, description, exits) VALUES (?, ?, ?, ?)", locations_data)
        print("Populated 'locations' table.")
        
        # Player
        player_data = [
            (1, "Hero", "Human", "Warrior", 50, 50, 20, 20, 10, 5, 100, 0, 1, 1, 2)
        ]
        cursor.executemany("INSERT INTO players (id, name, race, class, health, max_health, mana, max_mana, base_attack, base_defense, gold, xp, level, location_id, equipped_weapon_id, equipped_armor_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", player_data)
        print("Populated 'players' table.")

        # Monsters with loot drops
        monsters_data = [
            # Location 2: The Old Forest
            (1, "Goblin", "A small, mischievous creature with a rusty dagger.", 10, 5, 2, 10, 5, 0.5, 3, 2), # Healing Potion
            (2, "Forest Troll", "A massive, green troll with a wooden club.", 30, 15, 8, 50, 20, 0.3, 5, 2), # Iron Gauntlets
            # Location 3: Dark Cavern
            (3, "Giant Rat", "A rat the size of a small dog, with long teeth.", 8, 4, 1, 8, 3, 0.4, 3, 3), # Healing Potion
            (4, "Cave Spider", "A monstrous spider with glowing red eyes.", 20, 10, 5, 25, 10, 0.2, 8, 3), # Greater Healing Potion
            # Location 4: Whispering Swamp
            (5, "Swamp Hydra", "A grotesque, multi-headed serpent.", 40, 20, 10, 75, 50, 0.2, 6, 4), # Steel Sword
            (6, "Misty Banshee", "A wailing spirit of the swamp.", 5, 25, 0, 100, 75, 0.1, 12, 4), # Magic Tome
            # Location 5: Mountain Pass
            (7, "Mountain Ogre", "A hulking, club-wielding brute.", 60, 30, 15, 150, 100, 0.1, 7, 5), # Chainmail Armor
            # Location 6: Dragon's Peak
            (8, "Dragon Whelp", "A young dragon, but still a formidable opponent.", 100, 40, 20, 500, 250, 0.05, 10, 6) # Dragon's Fang
        ]
        cursor.executemany("INSERT INTO monsters (id, name, description, health, attack, defense, xp_reward, gold_drop, loot_drop_rate, loot_item_id, location_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", monsters_data)
        print("Populated 'monsters' table.")

        # Player starting inventory
        inventory_data = [
            (1, 1, 1), # Player 1 has 1 Rusty Sword
            (1, 2, 1), # Player 1 has 1 Leather Armor
            (1, 3, 3), # Player 1 has 3 Healing Potions
            (1, 11, 2), # Player 1 has 2 Mana Potions
        ]
        cursor.executemany("INSERT INTO player_inventory (player_id, item_id, quantity) VALUES (?, ?, ?)", inventory_data)
        print("Populated 'player_inventory' table.")

        # Merchant's inventory
        merchant_data = [
            (4, 30), (5, 45), (6, 75), (7, 110), (8, 45), (11, 25)
        ]
        cursor.executemany("INSERT INTO merchant_inventory (item_id, price) VALUES (?, ?)", merchant_data)
        print("Populated 'merchant_inventory' table.")
        
        # Quests
        quests_data = [
            (1, "Goblin Menace", "The goblins in the forest are attacking travelers. You must defeat them to make the roads safe.", "Defeat 3 goblins.", 50, 200, 1)
        ]
        cursor.executemany("INSERT INTO quests (id, title, description, objective_text, reward_gold, reward_xp, location_id) VALUES (?, ?, ?, ?, ?, ?, ?)", quests_data)
        print("Populated 'quests' table.")
        
        # Initial quest state
        player_quests_data = [
            (1, 1, 'available', 0)
        ]
        cursor.executemany("INSERT INTO player_quests (player_id, quest_id, status, progress) VALUES (?, ?, ?, ?)", player_quests_data)
        print("Populated 'player_quests' table.")

        # Commit changes and close the connection
        conn.commit()
        conn.close()
        print("\nDatabase setup complete! Starting the game...")

    except sqlite3.Error as e:
        print(f"An error occurred: {e}")
        if conn:
            conn.close()
        sys.exit()

def get_db_connection():
    """Establishes and returns a connection to the SQLite database."""
    conn = None
    try:
        conn = sqlite3.connect(DB_FILE)
        conn.row_factory = sqlite3.Row  # Allows fetching rows as dictionaries
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        sys.exit()
    return conn

def get_player_data(conn):
    """Loads and returns the player's data from the database."""
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM players WHERE id = 1")
    player = cursor.fetchone()
    if not player:
        print("Player data not found! Please check the database setup.")
        sys.exit()
    return dict(player)

def update_player_data(conn, player):
    """Saves the current player state to the database."""
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE players SET
            health = ?, mana = ?, gold = ?, xp = ?, level = ?,
            location_id = ?, equipped_weapon_id = ?, equipped_armor_id = ?
        WHERE id = ?
    """, (player['health'], player['mana'], player['gold'], player['xp'], player['level'],
          player['location_id'], player['equipped_weapon_id'],
          player['equipped_armor_id'], player['id']))
    conn.commit()

def get_item_by_id(conn, item_id):
    """Retrieves an item's data by its ID."""
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM items WHERE id = ?", (item_id,))
    item = cursor.fetchone()
    if item:
        return dict(item)
    return None

def get_item_by_name(conn, item_name):
    """Retrieves an item's data by its name (case-insensitive search)."""
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM items WHERE name LIKE ?", (f'%{item_name}%',))
    item = cursor.fetchone()
    if item:
        return dict(item)
    return None

def get_spell_by_name(conn, spell_name):
    """Retrieves a spell's data by its name (case-insensitive search)."""
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM spells WHERE name LIKE ?", (f'%{spell_name}%',))
    spell = cursor.fetchone()
    if spell:
        return dict(spell)
    return None

def has_learned_spell(conn, player_id, spell_id):
    """Checks if the player has already learned a spell."""
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM player_spells WHERE player_id = ? AND spell_id = ?
    """, (player_id, spell_id))
    return cursor.fetchone() is not None

def learn_spell(conn, player_id, spell_id):
    """Adds a spell to the player's list of learned spells."""
    if not has_learned_spell(conn, player_id, spell_id):
        cursor = conn.cursor()
        cursor.execute("INSERT INTO player_spells (player_id, spell_id) VALUES (?, ?)", (player_id, spell_id))
        conn.commit()
        spell = get_spell_by_name(conn, get_item_by_id(conn, get_item_by_id(conn, get_item_by_id(conn, get_item_by_id(conn, get_item_by_id(conn, spell_id)['spell_id'])['id'])['id'])['id'])['name'])
        print(f"You learned a new spell: {spell['name']}!")
    else:
        print("You already know that spell.")


def get_location_data(conn, location_id):
    """Loads and returns the data for the specified location."""
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM locations WHERE id = ?", (location_id,))
    location = cursor.fetchone()
    if not location:
        print("Location data not found!")
        sys.exit()
    return dict(location)

def get_monsters_at_location(conn, location_id):
    """Returns a list of all monsters in a given location."""
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM monsters WHERE location_id = ?", (location_id,))
    monsters = cursor.fetchall()
    return [dict(m) for m in monsters]

def display_location(player, location):
    """Prints the current location's information."""
    print("\n" + "=" * 50)
    print(f"You are at the {location['name'].upper()}")
    print("-" * 50)
    print(location['description'])
    exits = location['exits'].split(',')
    print(f"Available exits: {', '.join(exits)}")
    print("=" * 50)

def show_inventory(conn, player_id):
    """Displays the player's inventory."""
    cursor = conn.cursor()
    cursor.execute("""
        SELECT i.id, i.name, i.description, i.type, i.attack_bonus, i.defense_bonus, inv.quantity
        FROM player_inventory inv
        JOIN items i ON inv.item_id = i.id
        WHERE inv.player_id = ?
    """, (player_id,))
    items = cursor.fetchall()
    
    player_data = get_player_data(conn)
    equipped_weapon_id = player_data['equipped_weapon_id']
    equipped_armor_id = player_data['equipped_armor_id']

    print("\n--- INVENTORY ---")
    if not items:
        print("Your inventory is empty.")
    else:
        for item in items:
            equipped_status = ""
            if item['id'] == equipped_weapon_id:
                equipped_status = "(Equipped Weapon)"
            elif item['id'] == equipped_armor_id:
                equipped_status = "(Equipped Armor)"
            
            print(f"- {item['name']} ({item['quantity']}) {equipped_status}: {item['description']}")
    print("-------------------")

def add_item_to_inventory(conn, player_id, item_id, quantity=1):
    """Adds an item to the player's inventory."""
    cursor = conn.cursor()
    cursor.execute("""
        SELECT quantity FROM player_inventory WHERE player_id = ? AND item_id = ?
    """, (player_id, item_id))
    result = cursor.fetchone()
    if result:
        new_quantity = result['quantity'] + quantity
        cursor.execute("""
            UPDATE player_inventory SET quantity = ? WHERE player_id = ? AND item_id = ?
        """, (new_quantity, player_id, item_id))
    else:
        cursor.execute("""
            INSERT INTO player_inventory (player_id, item_id, quantity) VALUES (?, ?, ?)
        """, (player_id, item_id, quantity))
    conn.commit()

def remove_item_from_inventory(conn, player_id, item_id, quantity=1):
    """Removes an item from the player's inventory."""
    cursor = conn.cursor()
    cursor.execute("""
        SELECT quantity FROM player_inventory WHERE player_id = ? AND item_id = ?
    """, (player_id, item_id))
    result = cursor.fetchone()
    if result and result['quantity'] > quantity:
        new_quantity = result['quantity'] - quantity
        cursor.execute("""
            UPDATE player_inventory SET quantity = ? WHERE player_id = ? AND item_id = ?
        """, (new_quantity, player_id, item_id))
    elif result and result['quantity'] == quantity:
        cursor.execute("""
            DELETE FROM player_inventory WHERE player_id = ? AND item_id = ?
        """, (player_id, item_id))
    conn.commit()
    
def get_inventory_item(conn, player_id, item_name):
    """Checks if a player has an item by name and returns it."""
    cursor = conn.cursor()
    cursor.execute("""
        SELECT i.id, i.name, i.type, inv.quantity
        FROM player_inventory inv
        JOIN items i ON inv.item_id = i.id
        WHERE inv.player_id = ? AND i.name LIKE ?
    """, (player_id, f'%{item_name}%'))
    return cursor.fetchone()

def equip_item(conn, player, item_name):
    """Handles equipping an item from the player's inventory."""
    item = get_inventory_item(conn, player['id'], item_name)
    if not item:
        print("You don't have that item in your inventory.")
        return

    item_data = get_item_by_id(conn, item['id'])
    item_type = item_data['type']
    
    if item_type == 'weapon':
        # Unequip old weapon
        if player['equipped_weapon_id']:
            old_weapon = get_item_by_id(conn, player['equipped_weapon_id'])
            if old_weapon:
                print(f"You unequipped your {old_weapon['name']}.")
        
        player['equipped_weapon_id'] = item_data['id']
        print(f"You equipped the {item_data['name']}.")

    elif item_type == 'armor':
        # Unequip old armor
        if player['equipped_armor_id']:
            old_armor = get_item_by_id(conn, player['equipped_armor_id'])
            if old_armor:
                print(f"You unequipped your {old_armor['name']}.")

        player['equipped_armor_id'] = item_data['id']
        print(f"You equipped the {item_data['name']}.")
    else:
        print(f"You can't equip that. It is a {item_type}.")

def use_item(conn, player, item_name):
    """Handles using a consumable item like a potion or tome."""
    item = get_inventory_item(conn, player['id'], item_name)
    if not item or item['quantity'] < 1:
        print("You don't have that item.")
        return
    
    item_data = get_item_by_id(conn, item['id'])
    
    if item_data['type'] == 'potion':
        health_restore = item_data['health_bonus']
        mana_restore = item_data['mana_bonus']
        
        if health_restore > 0:
            player['health'] = min(player['max_health'], player['health'] + health_restore)
            print(f"You used the {item_data['name']} and restored {health_restore} health!")
        elif mana_restore > 0:
            player['mana'] = min(player['max_mana'], player['mana'] + mana_restore)
            print(f"You used the {item_data['name']} and restored {mana_restore} mana!")
            
        remove_item_from_inventory(conn, player['id'], item_data['id'])
            
    elif item_data['type'] == 'tome':
        spell_id = item_data['spell_id']
        if spell_id:
            learn_spell(conn, player['id'], spell_id)
            remove_item_from_inventory(conn, player['id'], item_data['id'])
        else:
            print("This tome seems to be blank.")
    else:
        print("You can't use that item.")

def check_for_level_up(conn, player):
    """Checks if the player has enough XP to level up."""
    xp_needed = player['level'] * 100
    if player['xp'] >= xp_needed:
        player['level'] += 1
        player['xp'] -= xp_needed
        player['max_health'] += 15
        player['health'] = player['max_health'] # Heal to full
        player['max_mana'] += 5
        player['mana'] = player['max_mana']
        player['base_attack'] += 3
        player['base_defense'] += 2
        print("\n" + "*" * 30)
        print(f"  CONGRATULATIONS! YOU LEVELED UP!")
        print(f"  You are now level {player['level']}!")
        print("*" * 30 + "\n")

def check_quest_progress(conn, player, defeated_monster):
    """Updates quest progress based on a defeated monster."""
    cursor = conn.cursor()
    cursor.execute("""
        SELECT q.id, pq.progress FROM player_quests pq
        JOIN quests q ON pq.quest_id = q.id
        WHERE pq.player_id = ? AND pq.status = 'accepted'
    """, (player['id'],))
    active_quests = cursor.fetchall()

    for quest in active_quests:
        if quest['id'] == 1 and defeated_monster['name'] == 'Goblin':
            new_progress = quest['progress'] + 1
            cursor.execute("""
                UPDATE player_quests SET progress = ? WHERE player_id = ? AND quest_id = ?
            """, (new_progress, player['id'], quest['id']))
            conn.commit()
            print(f"Quest 'Goblin Menace' progress: ({new_progress}/3) goblins defeated.")
            if new_progress >= 3:
                cursor.execute("""
                    UPDATE player_quests SET status = 'completed' WHERE player_id = ? AND quest_id = ?
                """, (player['id'], quest['id']))
                conn.commit()
                print("You have completed the quest 'Goblin Menace'! Return to the Wise Sage in the Town Square to claim your reward.")

def handle_combat(conn, player, monster):
    """Manages the combat sequence between the player and a monster."""
    print(f"\n[ALERT] A {monster['name']} appears! Prepare for battle!")
    time.sleep(1)

    while player['health'] > 0 and monster['health'] > 0:
        # Mana regeneration per turn
        if player['mana'] < player['max_mana']:
            player['mana'] += 1
        
        # Get effective player stats
        weapon = get_item_by_id(conn, player['equipped_weapon_id'])
        armor = get_item_by_id(conn, player['equipped_armor_id'])
        
        effective_attack = player['base_attack'] + (weapon['attack_bonus'] if weapon else 0)
        effective_defense = player['base_defense'] + (armor['defense_bonus'] if armor else 0)

        # Display combat status
        print(f"\nPlayer HP: {player['health']}/{player['max_health']} | Mana: {player['mana']}/{player['max_mana']}")
        print(f"Monster HP: {monster['health']}")
        action = input("Enter your action (attack, cast [spell], use [potion], or flee): ").lower()

        if action == 'attack':
            damage = max(0, effective_attack - monster['defense'])
            monster['health'] -= damage
            print(f"You strike the {monster['name']} for {damage} damage!")
        elif action.startswith('cast '):
            spell_name = action.split(' ', 1)[1]
            spell = get_spell_by_name(conn, spell_name)
            if not spell:
                print("You don't know that spell.")
            elif not has_learned_spell(conn, player['id'], spell['id']):
                print("You have not learned that spell.")
            elif player['mana'] >= spell['mana_cost']:
                damage = max(0, spell['damage'] - monster['defense'])
                monster['health'] -= damage
                player['mana'] -= spell['mana_cost']
                print(f"You cast {spell['name']}! It hits the {monster['name']} for {damage} damage!")
            else:
                print("Not enough mana!")
        elif action.startswith('use '):
            item_name = action.split(' ', 1)[1]
            use_item(conn, player, item_name)
        elif action == 'flee':
            print("You attempt to flee...")
            if random.random() > 0.5:
                print("You successfully escape!")
                return "flee"
            else:
                print("You failed to escape!")
        else:
            print("Invalid action. Try 'attack', 'cast', 'use [potion]', or 'flee'.")
            continue

        if monster['health'] <= 0:
            print(f"\nYou defeated the {monster['name']}!")
            player['xp'] += monster['xp_reward']
            player['gold'] += monster['gold_drop']
            print(f"You gained {monster['xp_reward']} XP and {monster['gold_drop']} gold.")
            
            # Update quest progress
            check_quest_progress(conn, player, monster)
            
            # Roll for item drop
            if random.random() < monster['loot_drop_rate']:
                loot_item = get_item_by_id(conn, monster['loot_item_id'])
                if loot_item:
                    print(f"The {monster['name']} dropped a {loot_item['name']}!")
                    add_item_to_inventory(conn, player['id'], loot_item['id'])
            
            check_for_level_up(conn, player)
            return "victory"

        # Monster's turn
        time.sleep(1)
        monster_damage = max(0, monster['attack'] - effective_defense)
        player['health'] -= monster_damage
        print(f"The {monster['name']} attacks you for {monster_damage} damage!")

    if player['health'] <= 0:
        print("\nYour health has reached zero. The screen fades to black...")
        return "death"

def handle_merchant(conn, player):
    """Handles player interactions with a merchant."""
    if player['location_id'] != 1:
        print("There is no merchant here.")
        return

    cursor = conn.cursor()
    print("\n--- THE MERCHANT'S SHOP ---")
    cursor.execute("""
        SELECT i.name, i.description, i.value, m.price
        FROM merchant_inventory m
        JOIN items i ON m.item_id = i.id
    """)
    merchant_items = cursor.fetchall()

    for item in merchant_items:
        print(f"- {item['name']}: {item['description']} | Price: {item['price']} gold")
    print(f"\nYour current gold: {player['gold']}")
    print("----------------------------")
    print("Commands: buy [item name], sell [item name], leave")

    while True:
        action = input("> ").lower().strip()
        if action == "leave":
            print("You leave the merchant's shop.")
            break
        elif action.startswith("buy "):
            item_name = action.split(" ", 1)[1]
            cursor.execute("""
                SELECT i.id, i.name, m.price
                FROM merchant_inventory m
                JOIN items i ON m.item_id = i.id
                WHERE i.name LIKE ?
            """, (f'%{item_name}%',))
            item = cursor.fetchone()
            if not item:
                print("That item is not for sale.")
            elif player['gold'] >= item['price']:
                player['gold'] -= item['price']
                add_item_to_inventory(conn, player['id'], item['id'])
                print(f"You bought the {item['name']} for {item['price']} gold.")
            else:
                print("You don't have enough gold for that.")
        elif action.startswith("sell "):
            item_name = action.split(" ", 1)[1]
            player_item = get_inventory_item(conn, player['id'], item_name)
            if not player_item:
                print("You don't have that item to sell.")
            else:
                item_data = get_item_by_id(conn, player_item['id'])
                sell_price = item_data['value'] // 2 # Sell for half price
                player['gold'] += sell_price
                remove_item_from_inventory(conn, player['id'], player_item['id'])
                print(f"You sold the {item_data['name']} for {sell_price} gold.")
        else:
            print("Invalid command. Try 'buy [item]', 'sell [item]', or 'leave'.")

def handle_sage_interaction(conn, player):
    """Handles player interactions with the Wise Sage for quests."""
    if player['location_id'] != 1:
        print("There is no one to talk to here.")
        return

    cursor = conn.cursor()
    cursor.execute("""
        SELECT q.id, q.title, q.description, pq.status, pq.progress
        FROM player_quests pq JOIN quests q ON pq.quest_id = q.id
        WHERE pq.player_id = ? AND q.location_id = ?
    """, (player['id'], player['location_id']))
    quest = cursor.fetchone()

    if not quest:
        print("The Wise Sage greets you but has no tasks for you at the moment.")
        return

    print("\nThe Wise Sage looks at you with a knowing glance.")
    if quest['status'] == 'available':
        print(f"\nWise Sage: Greetings, traveler. I have a task for you. The forest is overrun with goblins. They pose a threat to the town. Will you help us?")
        print(f"Quest: {quest['title']} - {quest['objective_text']}")
        response = input("Do you accept this quest? (yes/no)> ").lower().strip()
        if response == 'yes':
            cursor.execute("UPDATE player_quests SET status = 'accepted' WHERE player_id = ? AND quest_id = ?", (player['id'], quest['id']))
            conn.commit()
            print("Wise Sage: Excellent. The town's safety is now in your hands. Good luck!")
        else:
            print("Wise Sage: I understand. Return to me if you change your mind.")
    elif quest['status'] == 'accepted':
        print(f"\nWise Sage: You're still working on the 'Goblin Menace' quest. Defeat {3 - quest['progress']} more goblins and return to me.")
    elif quest['status'] == 'completed':
        print(f"\nWise Sage: You have returned! I can tell by your resolve that the task is complete.")
        print("Wise Sage: As promised, here is your reward.")
        
        # Give rewards
        player['gold'] += quest['reward_gold']
        player['xp'] += quest['reward_xp']
        
        print(f"You received {quest['reward_gold']} gold and {quest['reward_xp']} XP.")
        
        # Update quest status to claimed
        cursor.execute("UPDATE player_quests SET status = 'claimed' WHERE player_id = ? AND quest_id = ?", (player['id'], quest['id']))
        conn.commit()
        print("Wise Sage: The town thanks you. Your name will be remembered.")


def main():
    """The main game loop."""
    # Run the database setup script automatically if the file doesn't exist
    if not os.path.exists(DB_FILE):
        create_database()

    conn = get_db_connection()
    player = get_player_data(conn)
    current_location = get_location_data(conn, player['location_id'])

    print("Welcome to Bard's Tale!")
    print("Type 'help' for a list of commands.")
    
    while True:
        # Mana regeneration
        if player['mana'] < player['max_mana']:
            player['mana'] = min(player['max_mana'], player['mana'] + 1)
        
        update_player_data(conn, player)
        display_location(player, current_location)
        
        # Roll for a random monster encounter
        if random.random() < 0.3 and current_location['id'] != 1:
            monsters_in_area = get_monsters_at_location(conn, player['location_id'])
            if monsters_in_area:
                monster = random.choice(monsters_in_area)
                combat_result = handle_combat(conn, player, monster)
                if combat_result == "death":
                    print("Game over.")
                    break
        
        command = input(f"\nWhat do you do? ({player['name']})> ").lower().strip()
        
        if command == 'quit':
            print("Thanks for playing!")
            break
        elif command == 'help':
            print("\nAvailable commands:")
            print("- 'go [direction]': Move in a direction (e.g., 'go north')")
            print("- 'look': Look around the current location again")
            print("- 'inventory' or 'i': View your inventory")
            print("- 'status' or 's': View your player stats")
            print("- 'equip [item name]': Equip a weapon or armor")
            print("- 'use [item name]': Use a consumable item")
            print("- 'talk [npc]': Talk to an NPC (e.g., 'talk sage')")
            print("- 'show quests': See your quest log")
            print("- 'quit': Exit the game")
        elif command.startswith('go '):
            direction = command.split(' ')[1]
            exits = current_location['exits'].split(',')
            
            # Simple, fixed movement
            if direction in exits:
                if current_location['id'] == 1 and direction == 'north': player['location_id'] = 2
                elif current_location['id'] == 1 and direction == 'east': player['location_id'] = 3
                elif current_location['id'] == 1 and direction == 'south': player['location_id'] = 4
                elif current_location['id'] == 2 and direction == 'south': player['location_id'] = 1
                elif current_location['id'] == 2 and direction == 'north': player['location_id'] = 5
                elif current_location['id'] == 3 and direction == 'west': player['location_id'] = 1
                elif current_location['id'] == 3 and direction == 'east': player['location_id'] = 7
                elif current_location['id'] == 4 and direction == 'south': player['location_id'] = 2 # loop
                elif current_location['id'] == 5 and direction == 'south': player['location_id'] = 2
                elif current_location['id'] == 5 and direction == 'north': player['location_id'] = 6
                elif current_location['id'] == 6 and direction == 'down': player['location_id'] = 5
                elif current_location['id'] == 7 and direction == 'west': player['location_id'] = 3
                else: print("You can't go that way.")
            else:
                print("You can't go that way.")

            current_location = get_location_data(conn, player['location_id'])
            update_player_data(conn, player)

        elif command in ['look', 'l']:
            # The game loop will automatically redisplay the location
            continue
        elif command in ['inventory', 'i']:
            show_inventory(conn, player
