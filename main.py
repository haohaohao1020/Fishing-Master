import pygame
import sys
import random
import math
import json
import os
from datetime import datetime

pygame.init()
pygame.font.init()

SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 700
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Fishing Master")

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 150, 255)
LIGHT_BLUE = (100, 200, 255)
DARK_BLUE = (0, 100, 200)
GOLD = (255, 215, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
CYAN = (0, 255, 255)

font_small = pygame.font.SysFont("Arial", 20)
font_medium = pygame.font.SysFont("Arial", 28)
font_large = pygame.font.SysFont("Arial", 40)

SAVE_FILE = "highscore.json"

def load_highscore():
    if os.path.exists(SAVE_FILE):
        with open(SAVE_FILE, 'r') as f:
            data = json.load(f)
            return data.get('highscore', 0)
    return 0

def save_highscore(score):
    data = {'highscore': score, 'date': datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
    with open(SAVE_FILE, 'w') as f:
        json.dump(data, f)

FISH_TYPES = {
    'sardine': {'name': 'Sardine', 'size': 20, 'speed': 3, 'hp': 1, 'score': 10, 'coins': 5, 'color': (150, 150, 150)},
    'clownfish': {'name': 'Clownfish', 'size': 25, 'speed': 2.5, 'hp': 1, 'score': 20, 'coins': 10, 'color': (255, 100, 100)},
    'angelfish': {'name': 'Angelfish', 'size': 35, 'speed': 2, 'hp': 2, 'score': 50, 'coins': 25, 'color': (100, 255, 100)},
    'tuna': {'name': 'Tuna', 'size': 45, 'speed': 2.5, 'hp': 3, 'score': 100, 'coins': 50, 'color': (100, 100, 255)},
    'shark': {'name': 'Shark', 'size': 60, 'speed': 1.5, 'hp': 5, 'score': 200, 'coins': 100, 'color': (80, 80, 80)},
    'golden_fish': {'name': 'Golden Fish', 'size': 40, 'speed': 3.5, 'hp': 3, 'score': 500, 'coins': 250, 'color': (255, 215, 0)},
    'whale_boss': {'name': 'Whale Boss', 'size': 100, 'speed': 1, 'hp': 20, 'score': 2000, 'coins': 1000, 'color': (50, 50, 100)}
}

BULLET_TYPES = {
    'normal': {'name': 'Normal', 'cost': 10, 'power': 1, 'range': 50, 'color': BLUE, 'unlock_level': 1},
    'enhanced': {'name': 'Enhanced', 'cost': 20, 'power': 2, 'range': 70, 'color': ORANGE, 'unlock_level': 3},
    'super': {'name': 'Super', 'cost': 50, 'power': 4, 'range': 100, 'color': PURPLE, 'unlock_level': 5, 'pierce': True}
}

TURRET_LEVELS = {
    1: {'upgrade_cost': 0, 'fire_rate': 1000, 'power_mult': 1, 'range_mult': 1},
    2: {'upgrade_cost': 200, 'fire_rate': 900, 'power_mult': 1.2, 'range_mult': 1.1},
    3: {'upgrade_cost': 500, 'fire_rate': 800, 'power_mult': 1.4, 'range_mult': 1.2},
    4: {'upgrade_cost': 1000, 'fire_rate': 700, 'power_mult': 1.7, 'range_mult': 1.35},
    5: {'upgrade_cost': 2000, 'fire_rate': 600, 'power_mult': 2, 'range_mult': 1.5}
}

POWERUP_TYPES = {
    'full_net': {'name': 'Full Net', 'color': CYAN, 'duration': 0, 'icon': 'N'},
    'multi_shot': {'name': 'Multi Shot', 'color': GREEN, 'duration': 10000, 'icon': 'M'},
    'freeze': {'name': 'Freeze', 'color': LIGHT_BLUE, 'duration': 8000, 'icon': 'F'},
    'double_coins': {'name': 'Double Coins', 'color': GOLD, 'duration': 300000, 'icon': 'D'},
    'free_bullets': {'name': 'Free Bullets', 'color': WHITE, 'duration': 0, 'icon': 'B', 'count': 10}
}

class Turret:
    def __init__(self):
        self.x = SCREEN_WIDTH // 2
        self.y = SCREEN_HEIGHT - 50
        self.level = 1
        self.angle = -90
        self.bullet_type = 'normal'
        self.last_shot = 0
        self.free_bullets = 0
        
    def rotate(self, mouse_pos):
        dx = mouse_pos[0] - self.x
        dy = mouse_pos[1] - self.y
        self.angle = math.degrees(math.atan2(dy, dx))
        
    def shoot(self, coins):
        now = pygame.time.get_ticks()
        fire_rate = TURRET_LEVELS[self.level]['fire_rate']
        
        if now - self.last_shot < fire_rate:
            return None, coins
            
        bullet_config = BULLET_TYPES[self.bullet_type]
        cost = bullet_config['cost']
        
        if self.free_bullets > 0:
            self.free_bullets -= 1
            cost = 0
            
        if coins < cost:
            return None, coins
            
        self.last_shot = now
        power = bullet_config['power'] * TURRET_LEVELS[self.level]['power_mult']
        net_range = bullet_config['range'] * TURRET_LEVELS[self.level]['range_mult']
        
        bullet = Bullet(self.x, self.y, self.angle, self.bullet_type, power, net_range)
        return bullet, coins - cost
        
    def upgrade(self, coins):
        if self.level >= 5:
            return False, coins
        cost = TURRET_LEVELS[self.level + 1]['upgrade_cost']
        if coins >= cost:
            self.level += 1
            return True, coins - cost
        return False, coins
        
    def switch_bullet(self, direction):
        types = list(BULLET_TYPES.keys())
        current_idx = types.index(self.bullet_type)
        new_idx = (current_idx + direction) % len(types)
        new_type = types[new_idx]
        
        if TURRET_LEVELS[self.level]['upgrade_cost'] == 0:
            if BULLET_TYPES[new_type]['unlock_level'] <= self.level:
                self.bullet_type = new_type
        elif BULLET_TYPES[new_type]['unlock_level'] <= self.level:
            self.bullet_type = new_type
            
    def draw(self, surface):
        pygame.draw.circle(surface, DARK_BLUE, (self.x, self.y), 30)
        pygame.draw.circle(surface, LIGHT_BLUE, (self.x, self.y), 25)
        
        barrel_length = 40
        end_x = self.x + math.cos(math.radians(self.angle)) * barrel_length
        end_y = self.y + math.sin(math.radians(self.angle)) * barrel_length
        
        pygame.draw.line(surface, BLACK, (self.x, self.y), (end_x, end_y), 8)
        pygame.draw.line(surface, BULLET_TYPES[self.bullet_type]['color'], (self.x, self.y), (end_x, end_y), 5)
        
        level_text = font_small.render(f"Lv.{self.level}", True, WHITE)
        surface.blit(level_text, (self.x - 15, self.y - 8))

class Bullet:
    def __init__(self, x, y, angle, bullet_type, power, net_range):
        self.x = x
        self.y = y
        self.angle = angle
        self.bullet_type = bullet_type
        self.power = power
        self.net_range = net_range
        self.speed = 10
        self.active = True
        self.pierce = BULLET_TYPES[bullet_type].get('pierce', False)
        self.hit_fish = []
        
    def update(self):
        self.x += math.cos(math.radians(self.angle)) * self.speed
        self.y += math.sin(math.radians(self.angle)) * self.speed
        
        if self.x < 0 or self.x > SCREEN_WIDTH or self.y < 0 or self.y > SCREEN_HEIGHT:
            self.active = False
            
    def draw(self, surface):
        color = BULLET_TYPES[self.bullet_type]['color']
        pygame.draw.circle(surface, color, (int(self.x), int(self.y)), 8)
        pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), 4)

class Fish:
    def __init__(self, fish_type, is_boss=False):
        self.config = FISH_TYPES[fish_type]
        self.type = fish_type
        self.is_boss = is_boss
        
        self.size = self.config['size']
        self.speed = self.config['speed']
        self.max_hp = self.config['hp']
        self.hp = self.max_hp
        self.score = self.config['score']
        self.coins = self.config['coins']
        self.color = self.config['color']
        
        side = random.choice(['left', 'right', 'top'])
        if side == 'left':
            self.x = -self.size
            self.y = random.randint(50, SCREEN_HEIGHT - 150)
            self.direction = random.uniform(-45, 45)
        elif side == 'right':
            self.x = SCREEN_WIDTH + self.size
            self.y = random.randint(50, SCREEN_HEIGHT - 150)
            self.direction = random.uniform(135, 225)
        else:
            self.x = random.randint(self.size, SCREEN_WIDTH - self.size)
            self.y = -self.size
            self.direction = random.uniform(45, 135)
            
        self.flash_timer = 0
        self.catch_animation = 0
        self.caught = False
        
    def update(self, frozen=False):
        if self.caught:
            self.catch_animation += 1
            if self.catch_animation > 30:
                return False
            return True
            
        speed = self.speed * 0.3 if frozen else self.speed
        self.x += math.cos(math.radians(self.direction)) * speed
        self.y += math.sin(math.radians(self.direction)) * speed
        
        if self.x < self.size or self.x > SCREEN_WIDTH - self.size:
            self.direction = 180 - self.direction
            self.x = max(self.size, min(SCREEN_WIDTH - self.size, self.x))
            
        if self.y < self.size or self.y > SCREEN_HEIGHT - 100 - self.size:
            self.direction = -self.direction
            self.y = max(self.size, min(SCREEN_HEIGHT - 100 - self.size, self.y))
            
        if random.random() < 0.01:
            self.direction += random.uniform(-30, 30)
            
        if self.flash_timer > 0:
            self.flash_timer -= 1
            
        return True
        
    def take_damage(self, damage):
        self.hp -= damage
        self.flash_timer = 10
        
        if self.hp <= 0:
            self.caught = True
            return True
        return False
        
    def draw(self, surface):
        if self.caught:
            alpha = 255 - self.catch_animation * 8
            if alpha < 0:
                return
            temp_surface = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
            pygame.draw.ellipse(temp_surface, (*self.color[:3], alpha), (0, 0, self.size * 2, self.size * 1.2))
            surface.blit(temp_surface, (int(self.x - self.size), int(self.y - self.size)))
            return
            
        draw_color = WHITE if self.flash_timer > 0 and self.flash_timer % 2 == 0 else self.color
        
        body_length = self.size * 2
        body_height = self.size * 1.2
        
        surf = pygame.Surface((body_length, body_height), pygame.SRCALPHA)
        pygame.draw.ellipse(surf, draw_color, (0, 0, body_length, body_height))
        
        eye_x = body_length * 0.7
        eye_y = body_height * 0.3
        pygame.draw.circle(surf, WHITE, (int(eye_x), int(eye_y)), int(self.size * 0.2))
        pygame.draw.circle(surf, BLACK, (int(eye_x), int(eye_y)), int(self.size * 0.1))
        
        tail_points = [
            (0, body_height // 2),
            (-self.size * 0.5, 0),
            (-self.size * 0.5, body_height)
        ]
        pygame.draw.polygon(surf, draw_color, tail_points)
        
        rotated = pygame.transform.rotate(surf, -self.direction)
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        surface.blit(rotated, rect)
        
        if self.is_boss and self.hp < self.max_hp:
            bar_width = self.size * 3
            bar_height = 8
            bar_x = int(self.x - bar_width // 2)
            bar_y = int(self.y - self.size - 15)
            
            pygame.draw.rect(surface, RED, (bar_x, bar_y, bar_width, bar_height))
            pygame.draw.rect(surface, GREEN, (bar_x, bar_y, bar_width * (self.hp / self.max_hp), bar_height))

class PowerUp:
    def __init__(self):
        types = list(POWERUP_TYPES.keys())
        self.type = random.choice(types)
        self.config = POWERUP_TYPES[self.type]
        
        self.x = random.randint(50, SCREEN_WIDTH - 50)
        self.y = random.randint(50, SCREEN_HEIGHT - 200)
        self.size = 25
        self.direction = random.uniform(0, 360)
        self.speed = 1
        self.active = True
        self.lifetime = 15000
        self.spawn_time = pygame.time.get_ticks()
        
    def update(self):
        now = pygame.time.get_ticks()
        if now - self.spawn_time > self.lifetime:
            self.active = False
            return
            
        self.x += math.cos(math.radians(self.direction)) * self.speed
        self.y += math.sin(math.radians(self.direction)) * self.speed
        
        if self.x < self.size or self.x > SCREEN_WIDTH - self.size:
            self.direction = 180 - self.direction
        if self.y < self.size or self.y > SCREEN_HEIGHT - 150 - self.size:
            self.direction = -self.direction
            
    def draw(self, surface):
        pygame.draw.circle(surface, self.config['color'], (int(self.x), int(self.y)), self.size)
        pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), self.size - 5, 2)
        
        text = font_small.render(self.config['icon'], True, BLACK)
        surface.blit(text, (int(self.x - 8), int(self.y - 12)))

class FloatingText:
    def __init__(self, x, y, text, color):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.lifetime = 60
        self.alpha = 255
        
    def update(self):
        self.y -= 1
        self.lifetime -= 1
        self.alpha = 255 * (self.lifetime / 60)
        return self.lifetime > 0
        
    def draw(self, surface):
        text = font_medium.render(self.text, True, self.color)
        text.set_alpha(int(self.alpha))
        surface.blit(text, (int(self.x), int(self.y)))

class Game:
    def __init__(self):
        self.turret = Turret()
        self.bullets = []
        self.fishes = []
        self.powerups = []
        self.floating_texts = []
        
        self.coins = 500
        self.score = 0
        self.highscore = load_highscore()
        self.wave = 1
        self.fish_caught = 0
        self.wave_fish_count = 0
        
        self.active_powerups = {}
        self.last_powerup_spawn = 0
        self.last_daily_claim = None
        
        self.running = True
        self.game_over = False
        self.paused = False
        
    def spawn_fish(self):
        if len(self.fishes) < 10 + self.wave:
            if self.wave_fish_count >= 15 and self.wave % 15 == 0:
                if not any(f.is_boss for f in self.fishes):
                    self.fishes.append(Fish('whale_boss', is_boss=True))
                    self.wave_fish_count = 0
                    return
            
            weights = {
                'sardine': 30 - self.wave,
                'clownfish': 25,
                'angelfish': 20 + self.wave // 2,
                'tuna': 15 + self.wave // 2,
                'shark': 8 + self.wave // 3,
                'golden_fish': 2 + self.wave // 5
            }
            
            total = sum(max(1, w) for w in weights.values())
            r = random.randint(1, total)
            current = 0
            
            for fish_type, weight in weights.items():
                current += max(1, weight)
                if r <= current:
                    self.fishes.append(Fish(fish_type))
                    self.wave_fish_count += 1
                    break
                    
    def spawn_powerup(self):
        now = pygame.time.get_ticks()
        spawn_interval = random.randint(10000, 15000)
        
        if now - self.last_powerup_spawn > spawn_interval and len(self.powerups) < 3:
            self.powerups.append(PowerUp())
            self.last_powerup_spawn = now
            
    def check_collisions(self):
        coins_earned = 0
        score_earned = 0
        
        for bullet in self.bullets[:]:
            if not bullet.active:
                continue
                
            for fish in self.fishes[:]:
                if fish.caught or fish in bullet.hit_fish:
                    continue
                    
                dist = math.hypot(bullet.x - fish.x, bullet.y - fish.y)
                if dist < bullet.net_range + fish.size:
                    bullet.hit_fish.append(fish)
                    
                    if fish.take_damage(bullet.power):
                        multiplier = 2 if 'double_coins' in self.active_powerups else 1
                        coins_earned += fish.coins * multiplier
                        score_earned += fish.score
                        self.fish_caught += 1
                        
                        self.floating_texts.append(FloatingText(fish.x, fish.y, f"+{fish.coins * multiplier}", GOLD))
                        self.floating_texts.append(FloatingText(fish.x, fish.y + 25, f"+{fish.score}", WHITE))
                        
                    if not bullet.pierce:
                        bullet.active = False
                        break
                        
            for powerup in self.powerups[:]:
                if not powerup.active:
                    continue
                    
                dist = math.hypot(bullet.x - powerup.x, bullet.y - powerup.y)
                if dist < bullet.net_range + powerup.size:
                    self.activate_powerup(powerup.type)
                    powerup.active = False
                    self.floating_texts.append(FloatingText(powerup.x, powerup.y, powerup.config['name'], powerup.config['color']))
                    
        self.coins += coins_earned
        self.score += score_earned
        
        if self.score > self.highscore:
            self.highscore = self.score
            save_highscore(self.highscore)
            
        if self.fish_caught >= 10 + self.wave * 2:
            self.wave += 1
            self.fish_caught = 0
            
    def activate_powerup(self, powerup_type):
        if powerup_type == 'full_net':
            for fish in self.fishes:
                if not fish.caught:
                    fish.caught = True
                    multiplier = 2 if 'double_coins' in self.active_powerups else 1
                    self.coins += fish.coins * multiplier
                    self.score += fish.score
                    self.fish_caught += 1
                    self.floating_texts.append(FloatingText(fish.x, fish.y, f"+{fish.coins * multiplier}", GOLD))
                    
        elif powerup_type == 'free_bullets':
            self.turret.free_bullets += POWERUP_TYPES['free_bullets']['count']
            
        else:
            duration = POWERUP_TYPES[powerup_type]['duration']
            self.active_powerups[powerup_type] = pygame.time.get_ticks() + duration
            
    def update_powerups(self):
        now = pygame.time.get_ticks()
        expired = []
        for ptype, end_time in self.active_powerups.items():
            if now > end_time:
                expired.append(ptype)
        for ptype in expired:
            del self.active_powerups[ptype]
            
    def shoot(self):
        if 'multi_shot' in self.active_powerups:
            angles = [-15, 0, 15]
            original_angle = self.turret.angle
            for offset in angles:
                self.turret.angle = original_angle + offset
                bullet, new_coins = self.turret.shoot(self.coins)
                if bullet:
                    self.bullets.append(bullet)
                    self.coins = new_coins
            self.turret.angle = original_angle
        else:
            bullet, new_coins = self.turret.shoot(self.coins)
            if bullet:
                self.bullets.append(bullet)
                self.coins = new_coins
                
    def update(self):
        if self.paused or self.game_over:
            return
            
        self.spawn_fish()
        self.spawn_powerup()
        
        for bullet in self.bullets[:]:
            bullet.update()
            if not bullet.active:
                self.bullets.remove(bullet)
                
        frozen = 'freeze' in self.active_powerups
        for fish in self.fishes[:]:
            if not fish.update(frozen):
                if fish.caught:
                    self.fishes.remove(fish)
            elif fish.caught and fish.catch_animation > 30:
                self.fishes.remove(fish)
                
        for powerup in self.powerups[:]:
            powerup.update()
            if not powerup.active:
                self.powerups.remove(powerup)
                
        for ft in self.floating_texts[:]:
            if not ft.update():
                self.floating_texts.remove(ft)
                
        self.check_collisions()
        self.update_powerups()
        
    def draw(self, surface):
        surface.fill(LIGHT_BLUE)
        
        for i in range(5):
            y = 100 + i * 120
            pygame.draw.line(surface, DARK_BLUE, (0, y), (SCREEN_WIDTH, y), 2)
            
        for fish in self.fishes:
            fish.draw(surface)
            
        for powerup in self.powerups:
            if powerup.active:
                powerup.draw(surface)
                
        for bullet in self.bullets:
            bullet.draw(surface)
            
        self.turret.draw(surface)
        
        for ft in self.floating_texts:
            ft.draw(surface)
            
        pygame.draw.rect(surface, DARK_BLUE, (0, SCREEN_HEIGHT - 100, SCREEN_WIDTH, 100))
        pygame.draw.rect(surface, (0, 80, 160), (0, SCREEN_HEIGHT - 100, SCREEN_WIDTH, 5))
        
        coin_text = font_medium.render(f"Coins: {self.coins}", True, GOLD)
        score_text = font_medium.render(f"Score: {self.score}", True, WHITE)
        high_text = font_small.render(f"Best: {self.highscore}", True, ORANGE)
        wave_text = font_medium.render(f"Wave: {self.wave}", True, GREEN)
        
        surface.blit(coin_text, (20, SCREEN_HEIGHT - 75))
        surface.blit(score_text, (20, SCREEN_HEIGHT - 45))
        surface.blit(high_text, (200, SCREEN_HEIGHT - 75))
        surface.blit(wave_text, (200, SCREEN_HEIGHT - 45))
        
        bullet_config = BULLET_TYPES[self.turret.bullet_type]
        bullet_text = font_medium.render(f"Bullet: {bullet_config['name']} ({bullet_config['cost']})", True, bullet_config['color'])
        surface.blit(bullet_text, (400, SCREEN_HEIGHT - 75))
        
        if self.turret.free_bullets > 0:
            free_text = font_small.render(f"Free: {self.turret.free_bullets}", True, GREEN)
            surface.blit(free_text, (400, SCREEN_HEIGHT - 45))
            
        if self.turret.level < 5:
            upgrade_cost = TURRET_LEVELS[self.turret.level + 1]['upgrade_cost']
            upgrade_text = font_small.render(f"[U]pgrade: {upgrade_cost}", True, GREEN if self.coins >= upgrade_cost else RED)
            surface.blit(upgrade_text, (600, SCREEN_HEIGHT - 75))
            
        controls_text = font_small.render("Space: Shoot | < >: Switch Bullet | U: Upgrade | P: Pause", True, WHITE)
        surface.blit(controls_text, (SCREEN_WIDTH - 450, SCREEN_HEIGHT - 60))
        
        if self.active_powerups:
            y_offset = 10
            for ptype, end_time in self.active_powerups.items():
                remaining = max(0, (end_time - pygame.time.get_ticks()) // 1000)
                config = POWERUP_TYPES[ptype]
                text = font_small.render(f"{config['name']}: {remaining}s", True, config['color'])
                surface.blit(text, (SCREEN_WIDTH - 150, y_offset))
                y_offset += 25
                
        if self.paused:
            s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            s.set_alpha(128)
            s.fill(BLACK)
            surface.blit(s, (0, 0))
            pause_text = font_large.render("PAUSED", True, WHITE)
            surface.blit(pause_text, (SCREEN_WIDTH // 2 - 70, SCREEN_HEIGHT // 2))
            
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            elif event.type == pygame.MOUSEMOTION:
                self.turret.rotate(event.pos)
                
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and not self.paused:
                    self.shoot()
                    
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and not self.paused:
                    self.shoot()
                elif event.key == pygame.K_COMMA:
                    self.turret.switch_bullet(-1)
                elif event.key == pygame.K_PERIOD:
                    self.turret.switch_bullet(1)
                elif event.key == pygame.K_u:
                    success, new_coins = self.turret.upgrade(self.coins)
                    if success:
                        self.coins = new_coins
                elif event.key == pygame.K_p:
                    self.paused = not self.paused
                elif event.key == pygame.K_ESCAPE:
                    self.running = False

def main():
    game = Game()
    clock = pygame.time.Clock()
    
    while game.running:
        game.handle_events()
        game.update()
        game.draw(screen)
        pygame.display.flip()
        clock.tick(60)
        
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()