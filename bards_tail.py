# bards_tail.py
# Developer: Encrypter15 (encrypter15@gmail.com)
# License: MIT
# Description: Bards Tail
# Version: 1.0
# Recent Changes:
# - 1.0 (2025-07-04): Initial release


import sqlite3
import random
import time
import os

# Define the database file name
DB_FILE = 'bardstale.db'

def create_database():
    """
    Creates the SQLite database and all necessary tables.
    Populates the tables with some initial data for the game.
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

        # 2. Create the players table with new equipped item columns
        cursor.execute("""
            CREATE TABLE players (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                race TEXT NOT NULL,
                class TEXT NOT NULL,
                health INTEGER NOT NULL,
                max_health INTEGER NOT NULL,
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
                location_id INTEGER,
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
                type TEXT NOT NULL, -- e.g., 'weapon', 'armor', 'potion'
                value INTEGER NOT NULL,
                attack_bonus INTEGER DEFAULT 0,
                defense_bonus INTEGER DEFAULT 0,
                health_bonus INTEGER DEFAULT 0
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

        # --- Populate initial data ---

        # Insert locations
        locations_data = [
            (1, "Town Square", "You are in the bustling town square. A path leads north to the forest and a cavern lies to the east.", "north,east,south,west"),
            (2, "The Old Forest", "The trees here are ancient and twisted. A faint trail leads to the north.", "north,south"),
            (3, "Cavern Entrance", "The air grows cold and damp as you approach the mouth of a dark cavern. You see a path west to the Town Square.", "west,east"),
            (4, "Deep Cavern", "You've descended into the depths of the cavern. It's pitch black, except for a faint, ethereal glow from a mushroom.", "north,south"),
            (5, "Wizard's Tower", "A tall, crumbling tower stands before you. A mysterious aura surrounds it.", "south")
        ]
        cursor.executemany("INSERT INTO locations (id, name, description, exits) VALUES (?, ?, ?, ?)", locations_data)
        print("Populated 'locations' table.")

        # Insert monsters
        monsters_data = [
            # In the Old Forest
            (1, "Goblin", "A small, mischievous creature with beady eyes and a sharp club.", 10, 5, 2, 10, 5, 2),
            (2, "Forest Troll", "A massive, green troll with a wooden club, protecting its territory.", 30, 15, 8, 50, 20, 2),
            # In the Cavern Entrance
            (3, "Giant Rat", "A rat the size of a small dog, with long teeth and a dirty coat.", 8, 4, 1, 8, 3, 3),
            # In the Deep Cavern
            (4, "Skeleton Knight", "An animated skeleton in tattered armor, wielding a rusty sword.", 25, 12, 10, 40, 15, 4)
        ]
        cursor.executemany("INSERT INTO monsters (id, name, description, health, attack, defense, xp_reward, gold_drop, location_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", monsters_data)
        print("Populated 'monsters' table.")

        # Insert items
        items_data = [
            (1, "Rusty Sword", "An old, well-worn sword that has seen better days.", "weapon", 10, 5, 0, 0),
            (2, "Leather Armor", "A simple suit of boiled leather armor.", "armor", 20, 0, 3, 0),
            (3, "Healing Potion", "A small vial filled with a shimmering red liquid.", "potion", 5, 0, 0, 10),
            (4, "Steel Blade", "A finely crafted sword with a sharp edge.", "weapon", 50, 12, 0, 0),
            (5, "Chainmail Vest", "A vest made of interlocking metal rings. Heavy, but durable.", "armor", 60, 0, 8, 0),
            (6, "Greater Healing Potion", "A larger, more potent potion that glows with power.", "potion", 20, 0, 0, 30)
        ]
        cursor.executemany("INSERT INTO items (id, name, description, type, value, attack_bonus, defense_bonus, health_bonus) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", items_data)
        print("Populated 'items' table.")

        # Insert a starting player
        player_data = [
            (1, "Hero", "Human", "Warrior", 50, 50, 10, 5, 100, 0, 1, 1, 1, 2)
        ]
        cursor.executemany("INSERT INTO players (id, name, race, class, health, max_health, base_attack, base_defense, gold, xp, level, location_id, equipped_weapon_id, equipped_armor_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", player_data)
        print("Populated 'players' table.")

        # Give the player starting items
        inventory_data = [
            (1, 1, 1), # Player 1 has 1 Rusty Sword
            (1, 2, 1), # Player 1 has 1 Leather Armor
            (1, 3, 3)  # Player 1 has 3 Healing Potions
        ]
        cursor.executemany("INSERT INTO player_inventory (player_id, item_id, quantity) VALUES (?, ?, ?)", inventory_data)
        print("Populated 'player_inventory' table.")

        # Commit changes and close the connection
        conn.commit()
        conn.close()
        print("\nDatabase setup complete!")

    except sqlite3.Error as e:
        print(f"An error occurred: {e}")
    finally:
        if conn:
            conn.close()

def get_db_connection():
    """Establishes and returns a connection to the SQLite database."""
    conn = None
    try:
        conn = sqlite3.connect(DB_FILE)
        conn.row_factory = sqlite3.Row  # Allows fetching rows as dictionaries
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        exit()
    return conn

def get_player_data(conn):
    """Loads and returns the player's data from the database."""
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM players WHERE id = 1")
    player = cursor.fetchone()
    if not player:
        print("Player data not found! Please run 'create_db.py' first.")
        exit()
    return dict(player)

def update_player_data(conn, player):
    """Saves the current player state to the database."""
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE players SET
            health = ?, gold = ?, xp = ?, level = ?,
            location_id = ?, equipped_weapon_id = ?, equipped_armor_id = ?
        WHERE id = ?
    """, (player['health'], player['gold'], player['xp'], player['level'],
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

def get_location_data(conn, location_id):
    """Loads and returns the data for the specified location."""
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM locations WHERE id = ?", (location_id,))
    location = cursor.fetchone()
    if not location:
        print("Location data not found!")
        exit()
    return dict(location)

def get_monster_at_location(conn, location_id):
    """
    Returns a random monster at the given location, or None if there are none.
    """
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM monsters WHERE location_id = ?", (location_id,))
    monsters = cursor.fetchall()
    if monsters:
        return dict(random.choice(monsters))
    return None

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

def equip_item(conn, player, item_name):
    """Handles equipping an item from the player's inventory."""
    cursor = conn.cursor()
    cursor.execute("""
        SELECT i.id, i.name, i.type, i.attack_bonus, i.defense_bonus
        FROM player_inventory inv
        JOIN items i ON inv.item_id = i.id
        WHERE inv.player_id = ? AND i.name LIKE ?
    """, (player['id'], f'%{item_name}%'))
    item = cursor.fetchone()

    if not item:
        print("You don't have that item in your inventory.")
        return

    item_type = item['type']
    
    if item_type == 'weapon':
        # Unequip old weapon
        if player['equipped_weapon_id']:
            old_weapon = get_item_by_id(conn, player['equipped_weapon_id'])
            if old_weapon:
                print(f"You unequipped your {old_weapon['name']}.")
        
        player['equipped_weapon_id'] = item['id']
        print(f"You equipped the {item['name']}.")

    elif item_type == 'armor':
        # Unequip old armor
        if player['equipped_armor_id']:
            old_armor = get_item_by_id(conn, player['equipped_armor_id'])
            if old_armor:
                print(f"You unequipped your {old_armor['name']}.")

        player['equipped_armor_id'] = item['id']
        print(f"You equipped the {item['name']}.")
    else:
        print(f"You can't equip that. It is a {item_type}.")

def use_item(conn, player, item_name):
    """Handles using a consumable item like a potion."""
    cursor = conn.cursor()
    cursor.execute("""
        SELECT i.id, i.name, i.type, i.health_bonus, inv.quantity
        FROM player_inventory inv
        JOIN items i ON inv.item_id = i.id
        WHERE inv.player_id = ? AND i.name LIKE ?
    """, (player['id'], f'%{item_name}%'))
    item = cursor.fetchone()

    if not item or item['quantity'] < 1:
        print("You don't have that item.")
        return
    
    if item['type'] == 'potion':
        heal_amount = item['health_bonus']
        player['health'] = min(player['max_health'], player['health'] + heal_amount)
        remove_item_from_inventory(conn, player['id'], item['id'])
        print(f"You used the {item['name']} and restored {heal_amount} health!")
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
        player['base_attack'] += 3
        player['base_defense'] += 2
        print("\n" + "*" * 30)
        print(f"  CONGRATULATIONS! YOU LEVELED UP!")
        print(f"  You are now level {player['level']}!")
        print("*" * 30 + "\n")

def display_location(player, location):
    """Prints the current location's information."""
    print("\n" + "=" * 50)
    print(f"You are at the {location['name'].upper()}")
    print("-" * 50)
    print(location['description'])
    exits = location['exits'].split(',')
    print(f"Available exits: {', '.join(exits)}")
    print("=" * 50)

def handle_combat(conn, player, monster):
    """Manages the combat sequence between the player and a monster."""
    print(f"\n[ALERT] A {monster['name']} appears! Prepare for battle!")
    time.sleep(1)

    while player['health'] > 0 and monster['health'] > 0:
        # Get effective player stats
        weapon = get_item_by_id(conn, player['equipped_weapon_id'])
        armor = get_item_by_id(conn, player['equipped_armor_id'])
        
        effective_attack = player['base_attack'] + (weapon['attack_bonus'] if weapon else 0)
        effective_defense = player['base_defense'] + (armor['defense_bonus'] if armor else 0)

        # Display combat status
        print(f"\nPlayer HP: {player['health']}/{player['max_health']}")
        print(f"Monster HP: {monster['health']}")
        action = input("Enter your action (attack, use [potion], or flee): ").lower()

        if action == 'attack':
            damage = max(0, effective_attack - monster['defense'])
            monster['health'] -= damage
            print(f"You strike the {monster['name']} for {damage} damage!")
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
            print("Invalid action. Try 'attack', 'use [potion]', or 'flee'.")
            continue

        if monster['health'] <= 0:
            print(f"\nYou defeated the {monster['name']}!")
            player['xp'] += monster['xp_reward']
            player['gold'] += monster['gold_drop']
            print(f"You gained {monster['xp_reward']} XP and {monster['gold_drop']} gold.")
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
        update_player_data(conn, player)
        display_location(player, current_location)
        
        # Check for monsters in the current location
        monster = get_monster_at_location(conn, player['location_id'])
        if monster:
            combat_result = handle_combat(conn, player, monster)
            if combat_result == "death":
                print("Game over.")
                break
            # If the player flees or wins, the loop continues to the next command prompt.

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
            print("- 'equip [item name]': Equip a weapon or armor from your inventory (e.g., 'equip rusty sword')")
            print("- 'use [item name]': Use a consumable item (e.g., 'use healing potion')")
            print("- 'quit': Exit the game")
        elif command.startswith('go '):
            direction = command.split(' ')[1]
            if direction in current_location['exits'].split(','):
                if direction == 'north':
                    if current_location['id'] == 1:
                        player['location_id'] = 2
                    elif current_location['id'] == 2:
                        player['location_id'] = 5
                    elif current_location['id'] == 4:
                        player['location_id'] = 3
                elif direction == 'south':
                    if current_location['id'] == 2:
                        player['location_id'] = 1
                    elif current_location['id'] == 3:
                        player['location_id'] = 4
                    elif current_location['id'] == 5:
                        player['location_id'] = 2
                elif direction == 'east':
                    if current_location['id'] == 1:
                        player['location_id'] = 3
                    elif current_location['id'] == 3:
                        player['location_id'] = 4
                elif direction == 'west':
                    if current_location['id'] == 1:
                        player['location_id'] = 5
                    elif current_location['id'] == 3:
                        player['location_id'] = 1
                    
                update_player_data(conn, player)
                current_location = get_location_data(conn, player['location_id'])
            else:
                print("You can't go that way.")
        elif command in ['look', 'l']:
            # The game loop will automatically redisplay the location
            continue
        elif command in ['inventory', 'i']:
            show_inventory(conn, player['id'])
        elif command in ['status', 's']:
            weapon = get_item_by_id(conn, player['equipped_weapon_id'])
            armor = get_item_by_id(conn, player['equipped_armor_id'])
            effective_attack = player['base_attack'] + (weapon['attack_bonus'] if weapon else 0)
            effective_defense = player['base_defense'] + (armor['defense_bonus'] if armor else 0)

            print("\n--- PLAYER STATUS ---")
            print(f"Name: {player['name']}")
            print(f"Class: {player['class']}")
            print(f"Level: {player['level']} | XP: {player['xp']}")
            print(f"Health: {player['health']}/{player['max_health']}")
            print(f"Attack: {effective_attack} (Base: {player['base_attack']}) | Defense: {effective_defense} (Base: {player['base_defense']})")
            print(f"Gold: {player['gold']}")
            print(f"Equipped Weapon: {weapon['name'] if weapon else 'None'}")
            print(f"Equipped Armor: {armor['name'] if armor else 'None'}")
            print("---------------------")
        elif command.startswith('equip '):
            item_name = command.split(' ', 1)[1]
            equip_item(conn, player, item_name)
        elif command.startswith('use '):
            item_name = command.split(' ', 1)[1]
            use_item(conn, player, item_name)
        else:
            print("I don't understand that command. Type 'help' for a list of commands.")

    if conn:
        conn.close()

if __name__ == '__main__':
    main()

