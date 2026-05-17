import pygame
import sys
import random
import math
import json
import os
from datetime import datetime

pygame.init()
pygame.font.init()

SCREEN_WIDTH = 1400
SCREEN_HEIGHT = 850
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Fishing Master")

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 150, 255)
LIGHT_BLUE = (100, 200, 255)
DARK_BLUE = (0, 80, 150)
DEEP_BLUE = (0, 50, 100)
SEA_BLUE = (0, 120, 180)
GOLD = (255, 215, 0)
GREEN = (0, 255, 0)
RED = (255, 50, 50)
ORANGE = (255, 165, 0)
PURPLE = (148, 0, 211)
CYAN = (0, 255, 255)
YELLOW = (255, 255, 0)
PINK = (255, 105, 180)
BROWN = (139, 69, 19)
GRAY = (150, 150, 150)

font_small = pygame.font.SysFont("Arial", 22)
font_medium = pygame.font.SysFont("Arial", 30)
font_large = pygame.font.SysFont("Arial", 48)
font_huge = pygame.font.SysFont("Arial", 72)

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
    'sardine': {'name': 'Sardine', 'size': 22, 'speed': 3.5, 'hp': 1, 'score': 10, 'coins': 5, 'body_color': (180, 180, 180), 'fin_color': (150, 150, 150), 'stripes': False},
    'clownfish': {'name': 'Clownfish', 'size': 28, 'speed': 3, 'hp': 1, 'score': 20, 'coins': 10, 'body_color': (255, 150, 150), 'fin_color': (255, 100, 100), 'stripes': True},
    'angelfish': {'name': 'Angelfish', 'size': 40, 'speed': 2.2, 'hp': 2, 'score': 50, 'coins': 25, 'body_color': (150, 255, 150), 'fin_color': (100, 200, 100), 'stripes': False},
    'tuna': {'name': 'Tuna', 'size': 52, 'speed': 2.8, 'hp': 3, 'score': 100, 'coins': 50, 'body_color': (100, 150, 255), 'fin_color': (70, 100, 200), 'stripes': False},
    'shark': {'name': 'Shark', 'size': 70, 'speed': 1.8, 'hp': 5, 'score': 200, 'coins': 100, 'body_color': (100, 100, 100), 'fin_color': (70, 70, 70), 'stripes': False},
    'golden_fish': {'name': 'Golden Fish', 'size': 48, 'speed': 4, 'hp': 3, 'score': 500, 'coins': 250, 'body_color': (255, 223, 0), 'fin_color': (255, 200, 0), 'stripes': False},
    'whale_boss': {'name': 'Whale Boss', 'size': 120, 'speed': 1.2, 'hp': 25, 'score': 2000, 'coins': 1000, 'body_color': (70, 90, 150), 'fin_color': (50, 70, 120), 'stripes': False}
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
        self.y = SCREEN_HEIGHT - 80
        self.level = 1
        self.angle = -90
        self.bullet_type = 'normal'
        self.last_shot = 0
        self.free_bullets = 0
        
    def rotate(self, mouse_pos):
        dx = mouse_pos[0] - self.x
        dy = mouse_pos[1] - self.y
        self.angle = math.degrees(math.atan2(dy, dx))
        self.angle = max(-170, min(-10, self.angle))
        
    def shoot(self, coins):
        now = pygame.time.get_ticks()
        fire_rate = TURRET_LEVELS[self.level]['fire_rate']
        
        if now - self.last_shot < fire_rate:
            return None, coins, False
            
        bullet_config = BULLET_TYPES[self.bullet_type]
        cost = bullet_config['cost']
        
        if self.free_bullets > 0:
            self.free_bullets -= 1
            cost = 0
            
        if coins < cost:
            return None, coins, True
            
        self.last_shot = now
        power = bullet_config['power'] * TURRET_LEVELS[self.level]['power_mult']
        net_range = bullet_config['range'] * TURRET_LEVELS[self.level]['range_mult']
        
        bullet = Bullet(self.x, self.y, self.angle, self.bullet_type, power, net_range)
        return bullet, coins - cost, False
        
    def upgrade(self, coins):
        if self.level >= 5:
            return False, coins, "Max Level!"
        cost = TURRET_LEVELS[self.level + 1]['upgrade_cost']
        if coins >= cost:
            self.level += 1
            return True, coins - cost, f"Upgraded to Lv.{self.level}!"
        return False, coins, "Not enough coins!"
        
    def switch_bullet(self, direction):
        types = list(BULLET_TYPES.keys())
        current_idx = types.index(self.bullet_type)
        new_idx = (current_idx + direction) % len(types)
        new_type = types[new_idx]
        
        if BULLET_TYPES[new_type]['unlock_level'] <= self.level:
            self.bullet_type = new_type
            return f"Switched to {BULLET_TYPES[new_type]['name']}!"
        return f"Need Lv.{BULLET_TYPES[new_type]['unlock_level']} to unlock!"
            
    def draw(self, surface):
        base_radius = 50 + self.level * 5
        pygame.draw.circle(surface, (80, 80, 80), (self.x, self.y + 15), base_radius)
        pygame.draw.circle(surface, (100, 100, 100), (self.x, self.y + 10), base_radius - 5)
        
        pygame.draw.circle(surface, DARK_BLUE, (self.x, self.y), base_radius - 10)
        pygame.draw.circle(surface, SEA_BLUE, (self.x, self.y), base_radius - 20)
        pygame.draw.circle(surface, LIGHT_BLUE, (self.x, self.y), base_radius - 35)
        
        barrel_length = 60 + self.level * 10
        barrel_width = 12 + self.level * 2
        
        end_x = self.x + math.cos(math.radians(self.angle)) * barrel_length
        end_y = self.y + math.sin(math.radians(self.angle)) * barrel_length
        
        perp_angle = self.angle + 90
        perp_cos = math.cos(math.radians(perp_angle))
        perp_sin = math.sin(math.radians(perp_angle))
        
        barrel_points = [
            (self.x + perp_cos * barrel_width/2, self.y + perp_sin * barrel_width/2),
            (self.x - perp_cos * barrel_width/2, self.y - perp_sin * barrel_width/2),
            (end_x - perp_cos * barrel_width/3, end_y - perp_sin * barrel_width/3),
            (end_x + perp_cos * barrel_width/3, end_y + perp_sin * barrel_width/3)
        ]
        pygame.draw.polygon(surface, (50, 50, 50), barrel_points)
        pygame.draw.polygon(surface, BULLET_TYPES[self.bullet_type]['color'], [
            (self.x + perp_cos * barrel_width/3, self.y + perp_sin * barrel_width/3),
            (self.x - perp_cos * barrel_width/3, self.y - perp_sin * barrel_width/3),
            (end_x - perp_cos * barrel_width/5, end_y - perp_sin * barrel_width/5),
            (end_x + perp_cos * barrel_width/5, end_y + perp_sin * barrel_width/5)
        ])
        
        pygame.draw.circle(surface, GOLD, (int(end_x), int(end_y)), 8)
        
        level_text = font_medium.render(f"Lv.{self.level}", True, GOLD)
        text_rect = level_text.get_rect(center=(self.x, self.y + 5))
        surface.blit(level_text, text_rect)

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
        self.body_color = self.config['body_color']
        self.fin_color = self.config['fin_color']
        self.has_stripes = self.config['stripes']
        
        self.animation_frame = 0
        self.animation_speed = 0.15
        
        is_large = self.size >= 50
        if is_large or is_boss:
            self.x = -self.size * 2
            self.y = random.randint(80, SCREEN_HEIGHT - 200)
            self.direction = random.uniform(-20, 20)
        else:
            side = random.choice(['left', 'right'])
            if side == 'left':
                self.x = -self.size
                self.y = random.randint(80, SCREEN_HEIGHT - 200)
                self.direction = random.uniform(-30, 30)
            else:
                self.x = SCREEN_WIDTH + self.size
                self.y = random.randint(80, SCREEN_HEIGHT - 200)
                self.direction = random.uniform(150, 210)
            
        self.flash_timer = 0
        self.catch_animation = 0
        self.caught = False
        
    def update(self, frozen=False):
        if self.caught:
            self.catch_animation += 1
            if self.catch_animation > 40:
                return False
            return True
            
        self.animation_frame += self.animation_speed
        
        speed = self.speed * 0.3 if frozen else self.speed
        self.x += math.cos(math.radians(self.direction)) * speed
        self.y += math.sin(math.radians(self.direction)) * speed
        
        if self.x < -self.size * 3 and self.direction > 90:
            return False
        if self.x > SCREEN_WIDTH + self.size * 3 and self.direction < 90:
            return False
            
        if self.y < self.size + 50 or self.y > SCREEN_HEIGHT - 150 - self.size:
            self.direction = -self.direction
            self.y = max(self.size + 50, min(SCREEN_HEIGHT - 150 - self.size, self.y))
            
        if random.random() < 0.008:
            self.direction += random.uniform(-20, 20)
            self.direction = max(-60, min(60, self.direction))
            
        if self.flash_timer > 0:
            self.flash_timer -= 1
            
        return True
        
    def take_damage(self, damage):
        self.hp -= damage
        self.flash_timer = 15
        
        if self.hp <= 0:
            self.caught = True
            return True
        return False
        
    def draw(self, surface):
        if self.caught:
            alpha = 255 - self.catch_animation * 6
            if alpha < 0:
                return
            
            surf_size = self.size * 3
            temp_surface = pygame.Surface((surf_size, surf_size), pygame.SRCALPHA)
            
            color_with_alpha = (*self.body_color[:3], alpha)
            pygame.draw.ellipse(temp_surface, color_with_alpha, 
                               (int(surf_size * 0.15), int(surf_size * 0.25), 
                                int(surf_size * 0.7), int(surf_size * 0.5)))
            
            rotated = pygame.transform.rotate(temp_surface, -self.direction)
            rect = rotated.get_rect(center=(int(self.x), int(self.y)))
            surface.blit(rotated, rect)
            
            coins_text = font_medium.render(f"+{self.coins}", True, GOLD)
            coins_text.set_alpha(alpha)
            surface.blit(coins_text, (int(self.x - 20), int(self.y - self.size)))
            return
            
        body_color = WHITE if self.flash_timer > 0 and self.flash_timer % 2 == 0 else self.body_color
        fin_color = WHITE if self.flash_timer > 0 and self.flash_timer % 2 == 0 else self.fin_color
        
        body_length = self.size * 2
        body_height = self.size * 1.1
        
        surf = pygame.Surface((body_length * 1.5, body_height * 2), pygame.SRCALPHA)
        center_x = body_length * 0.75
        center_y = body_height
        
        body = pygame.Surface((body_length, body_height), pygame.SRCALPHA)
        pygame.draw.ellipse(body, body_color, (0, 0, body_length, body_height))
        
        if self.has_stripes:
            stripe_count = 3
            for i in range(stripe_count):
                stripe_x = body_length * 0.3 + i * (body_length * 0.2)
                pygame.draw.line(body, WHITE, (stripe_x, 0), (stripe_x, body_height), 3)
        
        fin_wave = math.sin(self.animation_frame) * 0.2
        
        tail_length = self.size * 0.6
        tail_points = [
            (0, body_height // 2),
            (-tail_length * (1 - fin_wave), 0),
            (-tail_length, body_height // 3),
            (-tail_length * (1 + fin_wave), body_height * 2 // 3),
            (-tail_length * (1 - fin_wave), body_height)
        ]
        pygame.draw.polygon(body, fin_color, tail_points)
        
        dorsal_fin_height = self.size * 0.4
        dorsal_points = [
            (body_length * 0.3, 0),
            (body_length * 0.4, -dorsal_fin_height * (1 + fin_wave)),
            (body_length * 0.5, 0)
        ]
        pygame.draw.polygon(body, fin_color, dorsal_points)
        
        ventral_fin_height = self.size * 0.3
        ventral_points = [
            (body_length * 0.4, body_height),
            (body_length * 0.5, body_height + ventral_fin_height * (1 + fin_wave)),
            (body_length * 0.6, body_height)
        ]
        pygame.draw.polygon(body, fin_color, ventral_points)
        
        pectoral_fin_width = self.size * 0.25
        pectoral_points = [
            (body_length * 0.65, body_height * 0.6),
            (body_length * 0.65 + pectoral_fin_width * fin_wave, body_height * 0.7),
            (body_length * 0.65, body_height * 0.8)
        ]
        pygame.draw.polygon(body, fin_color, pectoral_points)
        
        eye_x = body_length * 0.8
        eye_y = body_height * 0.35
        pygame.draw.circle(body, WHITE, (int(eye_x), int(eye_y)), int(self.size * 0.18))
        pygame.draw.circle(body, BLACK, (int(eye_x), int(eye_y)), int(self.size * 0.1))
        pygame.draw.circle(body, WHITE, (int(eye_x + 2), int(eye_y - 2)), int(self.size * 0.04))
        
        surf.blit(body, (int(center_x - body_length * 0.6), int(center_y - body_height * 0.5)))
        rotated = pygame.transform.rotate(surf, -self.direction)
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        surface.blit(rotated, rect)
        
        if self.is_boss or self.hp < self.max_hp:
            bar_width = self.size * 2.5
            bar_height = 10
            bar_x = int(self.x - bar_width // 2)
            bar_y = int(self.y - self.size - 20)
            
            pygame.draw.rect(surface, (50, 50, 50), (bar_x, bar_y, bar_width, bar_height), 2)
            pygame.draw.rect(surface, RED, (bar_x + 2, bar_y + 2, bar_width - 4, bar_height - 4))
            hp_percent = self.hp / self.max_hp
            hp_color = GREEN if hp_percent > 0.5 else YELLOW if hp_percent > 0.25 else RED
            pygame.draw.rect(surface, hp_color, (bar_x + 2, bar_y + 2, int((bar_width - 4) * hp_percent), bar_height - 4))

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
        
        self.bubbles = []
        for _ in range(30):
            self.bubbles.append({
                'x': random.randint(0, SCREEN_WIDTH),
                'y': random.randint(0, SCREEN_HEIGHT - 150),
                'size': random.randint(3, 12),
                'speed': random.uniform(0.5, 2)
            })
            
    def spawn_fish(self):
        if len(self.fishes) < 12 + self.wave:
            if self.wave_fish_count >= 15 and self.wave % 15 == 0:
                if not any(f.is_boss for f in self.fishes):
                    self.fishes.append(Fish('whale_boss', is_boss=True))
                    self.wave_fish_count = 0
                    return
            
            weights = {
                'sardine': max(5, 35 - self.wave),
                'clownfish': 28,
                'angelfish': 22 + self.wave // 2,
                'tuna': 18 + self.wave // 2,
                'shark': 10 + self.wave // 3,
                'golden_fish': 3 + self.wave // 5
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
        spawn_interval = random.randint(8000, 12000)
        
        if now - self.last_powerup_spawn > spawn_interval and len(self.powerups) < 4:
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
            
        if self.fish_caught >= 12 + self.wave * 2:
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
                    
        elif powerup_type == 'free_bullets':
            self.turret.free_bullets += POWERUP_TYPES['free_bullets']['count']
            self.floating_texts.append(FloatingText(self.turret.x, self.turret.y - 50, 
                                                    f"+{POWERUP_TYPES['free_bullets']['count']} Free Bullets!", GOLD))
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
            angles = [-12, 0, 12]
            original_angle = self.turret.angle
            any_shot = False
            no_money_flag = False
            for offset in angles:
                self.turret.angle = original_angle + offset
                bullet, new_coins, no_money = self.turret.shoot(self.coins)
                if bullet:
                    self.bullets.append(bullet)
                    self.coins = new_coins
                    any_shot = True
                if no_money:
                    no_money_flag = True
            self.turret.angle = original_angle
            return any_shot, no_money_flag
        else:
            bullet, new_coins, no_money = self.turret.shoot(self.coins)
            if bullet:
                self.bullets.append(bullet)
                self.coins = new_coins
                return True, no_money
            return False, no_money
                
    def update(self):
        if self.paused or self.game_over:
            return
            
        self.spawn_fish()
        self.spawn_powerup()
        
        for bubble in self.bubbles:
            bubble['y'] -= bubble['speed']
            if bubble['y'] < -bubble['size']:
                bubble['y'] = SCREEN_HEIGHT - 100
                bubble['x'] = random.randint(0, SCREEN_WIDTH)
        
        for bullet in self.bullets[:]:
            bullet.update()
            if not bullet.active:
                self.bullets.remove(bullet)
                
        frozen = 'freeze' in self.active_powerups
        for fish in self.fishes[:]:
            if not fish.update(frozen):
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
        
    def draw_background(self, surface):
        for y in range(SCREEN_HEIGHT - 100):
            progress = y / (SCREEN_HEIGHT - 100)
            r = int(0 + progress * 10)
            g = int(100 - progress * 30)
            b = int(200 - progress * 40)
            pygame.draw.line(surface, (r, g, b), (0, y), (SCREEN_WIDTH, y))
        
        for i in range(1, 6):
            y = i * (SCREEN_HEIGHT - 150) // 5
            alpha = 100 - i * 15
            s = pygame.Surface((SCREEN_WIDTH, 2), pygame.SRCALPHA)
            s.fill((100, 200, 255, alpha))
            surface.blit(s, (0, y))
        
        for bubble in self.bubbles:
            alpha = 80 + int(60 * (1 - bubble['y'] / SCREEN_HEIGHT))
            s = pygame.Surface((bubble['size'] * 2, bubble['size'] * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (255, 255, 255, alpha), 
                              (bubble['size'], bubble['size']), bubble['size'])
            pygame.draw.circle(s, (255, 255, 255, alpha + 50), 
                              (bubble['size'] - bubble['size'] // 3, 
                               bubble['size'] - bubble['size'] // 3), bubble['size'] // 4)
            surface.blit(s, (int(bubble['x'] - bubble['size']), int(bubble['y'] - bubble['size'])))
        
        sand_color = (194, 178, 128)
        pygame.draw.rect(surface, sand_color, (0, SCREEN_HEIGHT - 150, SCREEN_WIDTH, 50))
        for _ in range(50):
            rx = random.randint(0, SCREEN_WIDTH)
            ry = random.randint(SCREEN_HEIGHT - 150, SCREEN_HEIGHT - 105)
            pygame.draw.circle(surface, (174, 158, 108), (rx, ry), random.randint(1, 3))
        
    def draw(self, surface):
        self.draw_background(surface)
            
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
            
        pygame.draw.rect(surface, DARK_BLUE, (0, SCREEN_HEIGHT - 130, SCREEN_WIDTH, 130))
        pygame.draw.rect(surface, SEA_BLUE, (0, SCREEN_HEIGHT - 130, SCREEN_WIDTH, 6))
        
        coin_text = font_large.render(f"${self.coins}", True, GOLD)
        surface.blit(coin_text, (30, SCREEN_HEIGHT - 110))
        
        score_text = font_medium.render(f"Score: {self.score}", True, WHITE)
        surface.blit(score_text, (30, SCREEN_HEIGHT - 70))
        
        high_text = font_medium.render(f"🏆 Best: {self.highscore}", True, ORANGE)
        surface.blit(high_text, (220, SCREEN_HEIGHT - 110))
        
        wave_text = font_medium.render(f"Wave: {self.wave}", True, GREEN)
        surface.blit(wave_text, (220, SCREEN_HEIGHT - 70))
        
        bullet_config = BULLET_TYPES[self.turret.bullet_type]
        bullet_text = font_medium.render(f"Bullet: {bullet_config['name']}", True, bullet_config['color'])
        cost_text = font_small.render(f"Cost: {bullet_config['cost']}", True, WHITE)
        surface.blit(bullet_text, (420, SCREEN_HEIGHT - 110))
        surface.blit(cost_text, (420, SCREEN_HEIGHT - 75))
        
        if self.turret.free_bullets > 0:
            free_text = font_small.render(f"🎯 Free: {self.turret.free_bullets}", True, GREEN)
            surface.blit(free_text, (550, SCREEN_HEIGHT - 75))
            
        if self.turret.level < 5:
            upgrade_cost = TURRET_LEVELS[self.turret.level + 1]['upgrade_cost']
            can_upgrade = self.coins >= upgrade_cost
            upgrade_text = font_medium.render(f"[U]pgrade ( {upgrade_cost} )", True, GREEN if can_upgrade else RED)
            surface.blit(upgrade_text, (680, SCREEN_HEIGHT - 95))
        else:
            max_text = font_medium.render("MAX LEVEL!", True, GOLD)
            surface.blit(max_text, (680, SCREEN_HEIGHT - 95))
            
        controls_text = font_small.render("< >: Switch Bullet | P: Pause | ESC: Quit", True, LIGHT_BLUE)
        surface.blit(controls_text, (SCREEN_WIDTH - 400, SCREEN_HEIGHT - 60))
        
        shoot_text = font_small.render("SPACE / Click: Shoot", True, WHITE)
        surface.blit(shoot_text, (SCREEN_WIDTH - 400, SCREEN_HEIGHT - 90))
        
        if self.active_powerups:
            y_offset = 15
            title_text = font_small.render("Active:", True, WHITE)
            surface.blit(title_text, (SCREEN_WIDTH - 170, y_offset))
            y_offset += 25
            for ptype, end_time in self.active_powerups.items():
                remaining = max(0, (end_time - pygame.time.get_ticks()) // 1000)
                config = POWERUP_TYPES[ptype]
                text = font_small.render(f"{config['icon']} {config['name']}: {remaining}s", True, config['color'])
                surface.blit(text, (SCREEN_WIDTH - 170, y_offset))
                y_offset += 28
                
        if self.paused:
            s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            s.set_alpha(180)
            s.fill(BLACK)
            surface.blit(s, (0, 0))
            pause_text = font_huge.render("PAUSED", True, WHITE)
            text_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            surface.blit(pause_text, text_rect)
            resume_text = font_medium.render("Press P to Resume", True, LIGHT_BLUE)
            resume_rect = resume_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60))
            surface.blit(resume_text, resume_rect)
            
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            elif event.type == pygame.MOUSEMOTION:
                self.turret.rotate(event.pos)
                
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and not self.paused:
                    success, no_money = self.shoot()
                    if no_money:
                        self.floating_texts.append(FloatingText(
                            self.turret.x, self.turret.y - 80, 
                            "Not enough coins!", RED))
                    
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and not self.paused:
                    success, no_money = self.shoot()
                    if no_money:
                        self.floating_texts.append(FloatingText(
                            self.turret.x, self.turret.y - 80, 
                            "Not enough coins!", RED))
                        
                elif event.key == pygame.K_COMMA:
                    msg = self.turret.switch_bullet(-1)
                    self.floating_texts.append(FloatingText(
                        self.turret.x, self.turret.y - 80, msg, WHITE))
                        
                elif event.key == pygame.K_PERIOD:
                    msg = self.turret.switch_bullet(1)
                    self.floating_texts.append(FloatingText(
                        self.turret.x, self.turret.y - 80, msg, WHITE))
                        
                elif event.key == pygame.K_u:
                    success, new_coins, msg = self.turret.upgrade(self.coins)
                    if success:
                        self.coins = new_coins
                    self.floating_texts.append(FloatingText(
                        self.turret.x, self.turret.y - 80, 
                        msg, GREEN if success else RED))
                        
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