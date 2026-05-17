# Fishing Master Game

A classic casual fishing game developed with Python and Pygame.

## Features

### Turret System
- 5 levels of upgrades with increasing power, range, and fire rate
- 3 types of bullets:
  - Normal: 10 coins, unlocked at level 1
  - Enhanced: 20 coins, unlocked at level 3, increased power and range
  - Super: 50 coins, unlocked at level 5, double power, larger range, and piercing effect
- 360-degree rotation with mouse control

### Fish System
7 different fish types with varying size, speed, difficulty, score, and coin rewards:
- Sardine (small, easy)
- Clownfish (small-medium)
- Angelfish (medium)
- Tuna (medium-large)
- Shark (large)
- Golden Fish (rare)
- Whale Boss (every 15 waves, very large HP)

### Coin & Score System
- Earn coins by catching fish
- High score saved locally in JSON format
- Wave progression system

### Power-up System
5 types of power-ups that spawn every 10-15 seconds:
- Full Net (N): Catch all fish on screen instantly
- Multi Shot (M): Fire 3 bullets at once for 10 seconds
- Freeze (F): Slow down all fish for 8 seconds
- Double Coins (D): Double coin earnings for 5 minutes
- Free Bullets (B): Get 10 free bullets

## Controls
- **Mouse Move**: Aim the turret
- **Left Click / Space**: Shoot
- **, / .** (comma/period): Switch bullet type
- **U**: Upgrade turret
- **P**: Pause game
- **ESC**: Exit game

## How to Run
1. Install requirements: `pip install -r requirements.txt`
2. Run the game: `python main.py`