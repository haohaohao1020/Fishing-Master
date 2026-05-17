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
pygame.display.set_caption("Fishing Master Deluxe")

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
MAGENTA = (255, 0, 255)

font_small = pygame.font.SysFont("Arial", 20)
font_medium = pygame.font.SysFont("Arial", 28)
font_large = pygame.font.SysFont("Arial", 44)
font_huge = pygame.font.SysFont("Arial", 64)

SAVE_FILE = "fishing_save.json"

def load_game_data():
    if os.path.exists(SAVE_FILE):
        with open(SAVE_FILE, 'r') as f:
            return json.load(f)
    return None

def save_game_data(data):
    with open(SAVE_FILE, 'w') as f:
        json.dump(data, f, indent=2)

FISH_TYPES = {
    'sardine': {
        'name': 'Sardine', 'size': 22, 'speed': 3.5, 'hp': 1, 
        'score': 10, 'coins': 5, 'body_color': (180, 180, 180), 
        'fin_color': (150, 150, 150), 'stripes': False,
        'skill': 'school'
    },
    'clownfish': {
        'name': 'Clownfish', 'size': 28, 'speed': 3, 'hp': 1, 
        'score': 20, 'coins': 10, 'body_color': (255, 150, 150), 
        'fin_color': (255, 100, 100), 'stripes': True,
        'skill': 'speed_burst'
    },
    'angelfish': {
        'name': 'Angelfish', 'size': 40, 'speed': 2.2, 'hp': 2, 
        'score': 50, 'coins': 25, 'body_color': (150, 255, 150), 
        'fin_color': (100, 200, 100), 'stripes': False,
        'skill': 'teleport'
    },
    'tuna': {
        'name': 'Tuna', 'size': 52, 'speed': 2.8, 'hp': 3, 
        'score': 100, 'coins': 50, 'body_color': (100, 150, 255), 
        'fin_color': (70, 100, 200), 'stripes': False,
        'skill': 'charge'
    },
    'shark': {
        'name': 'Shark', 'size': 70, 'speed': 1.8, 'hp': 5, 
        'score': 200, 'coins': 100, 'body_color': (100, 100, 100), 
        'fin_color': (70, 70, 70), 'stripes': False,
        'skill': 'rage'
    },
    'golden_fish': {
        'name': 'Golden Fish', 'size': 48, 'speed': 4, 'hp': 3, 
        'score': 500, 'coins': 250, 'body_color': (255, 223, 0), 
        'fin_color': (255, 200, 0), 'stripes': False,
        'skill': 'invisible'
    },
    'whale_boss': {
        'name': 'Whale Boss', 'size': 120, 'speed': 1.2, 'hp': 35, 
        'score': 3000, 'coins': 1500, 'body_color': (70, 90, 150), 
        'fin_color': (50, 70, 120), 'stripes': False,
        'skill': 'boss_abilities'
    },
    'lightning_fish': {
        'name': 'Lightning Fish', 'size': 35, 'speed': 4, 'hp': 2, 
        'score': 100, 'coins': 50, 'body_color': (255, 255, 100), 
        'fin_color': (200, 200, 0), 'stripes': False,
        'skill': 'lightning', 'special': True
    },
    'bomb_fish': {
        'name': 'Bomb Fish', 'size': 40, 'speed': 2, 'hp': 3, 
        'score': 150, 'coins': 75, 'body_color': (255, 100, 0), 
        'fin_color': (200, 50, 0), 'stripes': False,
        'skill': 'explode', 'special': True
    },
    'treasure_fish': {
        'name': 'Treasure Fish', 'size': 45, 'speed': 2.5, 'hp': 4, 
        'score': 300, 'coins': 200, 'body_color': (200, 150, 50), 
        'fin_color': (180, 130, 30), 'stripes': False,
        'skill': 'treasure', 'special': True
    }
}

BULLET_TYPES = {
    'normal': {
        'name': 'Normal', 'cost': 10, 'power': 1, 'range': 50, 
        'color': BLUE, 'unlock_level': 1, 'bounces': 0, 'heat': 8
    },
    'enhanced': {
        'name': 'Enhanced', 'cost': 20, 'power': 2, 'range': 70, 
        'color': ORANGE, 'unlock_level': 3, 'bounces': 1, 'heat': 12
    },
    'super': {
        'name': 'Super', 'cost': 50, 'power': 4, 'range': 100, 
        'color': PURPLE, 'unlock_level': 5, 'pierce': True, 'bounces': 3, 'heat': 18
    }
}

TURRET_LEVELS = {
    1: {'upgrade_cost': 0, 'fire_rate': 800, 'power_mult': 1, 'range_mult': 1, 'heat_reduction': 0.8},
    2: {'upgrade_cost': 300, 'fire_rate': 720, 'power_mult': 1.2, 'range_mult': 1.1, 'heat_reduction': 0.75},
    3: {'upgrade_cost': 700, 'fire_rate': 640, 'power_mult': 1.5, 'range_mult': 1.25, 'heat_reduction': 0.7},
    4: {'upgrade_cost': 1500, 'fire_rate': 560, 'power_mult': 1.85, 'range_mult': 1.45, 'heat_reduction': 0.65},
    5: {'upgrade_cost': 3000, 'fire_rate': 480, 'power_mult': 2.3, 'range_mult': 1.7, 'heat_reduction': 0.6}
}

POWERUP_TYPES = {
    'full_net': {'name': 'Full Net', 'color': CYAN, 'duration': 0, 'icon': 'N'},
    'multi_shot': {'name': 'Multi Shot', 'color': GREEN, 'duration': 12000, 'icon': 'M'},
    'freeze': {'name': 'Freeze', 'color': LIGHT_BLUE, 'duration': 10000, 'icon': 'F'},
    'double_coins': {'name': 'Double Coins', 'color': GOLD, 'duration': 60000, 'icon': 'D'},
    'free_bullets': {'name': 'Free Bullets', 'color': WHITE, 'duration': 0, 'icon': 'B', 'count': 15},
    'heat_immunity': {'name': 'Heat Immunity', 'color': MAGENTA, 'duration': 15000, 'icon': 'H'}
}

class Turret:
    def __init__(self, level=1, saved_free_bullets=0):
        self.x = SCREEN_WIDTH // 2
        self.y = SCREEN_HEIGHT - 80
        self.level = level
        self.angle = -90
        self.bullet_type = 'normal'
        self.last_shot = 0
        self.free_bullets = saved_free_bullets
        
        self.heat = 0
        self.max_heat = 100
        self.overheated = False
        self.overheat_end_time = 0
        
        self.charging = False
        self.charge_start = 0
        self.max_charge = 2000
        
    def rotate(self, mouse_pos):
        dx = mouse_pos[0] - self.x
        dy = mouse_pos[1] - self.y
        self.angle = math.degrees(math.atan2(dy, dx))
        self.angle = max(-170, min(-10, self.angle))
        
    def start_charge(self):
        if not self.overheated and not self.charging:
            self.charging = True
            self.charge_start = pygame.time.get_ticks()
            
    def get_charge_percent(self):
        if not self.charging:
            return 0
        charge_time = pygame.time.get_ticks() - self.charge_start
        return min(1.0, charge_time / self.max_charge)
            
    def release_charge(self, coins):
        self.charging = False
        now = pygame.time.get_ticks()
        charge_time = min(now - self.charge_start, self.max_charge)
        charge_mult = 1 + (charge_time / self.max_charge) * 1.5
        range_mult = 1 + (charge_time / self.max_charge) * 0.8
        
        fire_rate = TURRET_LEVELS[self.level]['fire_rate']
        if now - self.last_shot < fire_rate * 0.6:
            return None, coins, False, False
            
        bullet_config = BULLET_TYPES[self.bullet_type]
        cost = int(bullet_config['cost'] * charge_mult)
        
        if self.free_bullets > 0:
            self.free_bullets -= 1
            cost = 0
            
        if coins < cost:
            return None, coins, True, False
            
        self.last_shot = now
        power = bullet_config['power'] * TURRET_LEVELS[self.level]['power_mult'] * charge_mult
        net_range = bullet_config['range'] * TURRET_LEVELS[self.level]['range_mult'] * range_mult
        
        heat_gain = bullet_config['heat'] * TURRET_LEVELS[self.level]['heat_reduction'] * charge_mult
        self.heat = min(self.max_heat, self.heat + heat_gain)
        
        if self.heat >= self.max_heat:
            self.overheated = True
            self.overheat_end_time = now + 2500
        
        bullet = Bullet(self.x, self.y, self.angle, self.bullet_type, power, net_range,
                       bounces=bullet_config.get('bounces', 0), charged=charge_time > 500)
        return bullet, coins - cost, False, charge_time > 1000
        
    def shoot(self, coins, heat_immune=False):
        if self.overheated:
            return None, coins, False, False
            
        now = pygame.time.get_ticks()
        fire_rate = TURRET_LEVELS[self.level]['fire_rate']
        
        if now - self.last_shot < fire_rate:
            return None, coins, False, False
            
        bullet_config = BULLET_TYPES[self.bullet_type]
        cost = bullet_config['cost']
        
        if self.free_bullets > 0:
            self.free_bullets -= 1
            cost = 0
            
        if coins < cost:
            return None, coins, True, False
            
        self.last_shot = now
        power = bullet_config['power'] * TURRET_LEVELS[self.level]['power_mult']
        net_range = bullet_config['range'] * TURRET_LEVELS[self.level]['range_mult']
        
        if not heat_immune:
            heat_gain = bullet_config['heat'] * TURRET_LEVELS[self.level]['heat_reduction']
            self.heat = min(self.max_heat, self.heat + heat_gain)
            
            if self.heat >= self.max_heat:
                self.overheated = True
                self.overheat_end_time = now + 2500
        
        bullet = Bullet(self.x, self.y, self.angle, self.bullet_type, power, net_range,
                       bounces=bullet_config.get('bounces', 0))
        return bullet, coins - cost, False, False
        
    def update(self):
        now = pygame.time.get_ticks()
        
        if self.overheated:
            if now > self.overheat_end_time:
                self.overheated = False
                self.heat = 50
        else:
            self.heat = max(0, self.heat - 0.3)
        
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
        
        turret_color = RED if self.overheated else DARK_BLUE
        pygame.draw.circle(surface, turret_color, (self.x, self.y), base_radius - 10)
        pygame.draw.circle(surface, SEA_BLUE, (self.x, self.y), base_radius - 20)
        
        if self.charging:
            charge_progress = min((pygame.time.get_ticks() - self.charge_start) / self.max_charge, 1)
            charge_color = (int(255 * charge_progress), int(255 * (1 - charge_progress)), 0)
            pygame.draw.circle(surface, charge_color, (self.x, self.y), 
                              int((base_radius - 15) * (0.6 + charge_progress * 0.4)), 4)
        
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
        
        bar_width = 80
        bar_x = self.x - bar_width // 2
        bar_y = self.y + base_radius
        
        pygame.draw.rect(surface, (50, 50, 50), (bar_x, bar_y, bar_width, 10))
        heat_color = GREEN if self.heat < 50 else YELLOW if self.heat < 80 else RED
        pygame.draw.rect(surface, heat_color, (bar_x, bar_y, int(bar_width * self.heat / 100), 10))
        
        if self.overheated:
            overheat_text = font_small.render("OVERHEAT!", True, RED)
            surface.blit(overheat_text, (self.x - 35, bar_y - 20))

class Bullet:
    def __init__(self, x, y, angle, bullet_type, power, net_range, bounces=0, charged=False):
        self.x = x
        self.y = y
        self.angle = angle
        self.bullet_type = bullet_type
        self.power = power
        self.net_range = net_range
        self.speed = 12 if charged else 10
        self.active = True
        self.pierce = BULLET_TYPES[bullet_type].get('pierce', False)
        self.bounces = bounces
        self.max_bounces = bounces
        self.charged = charged
        self.hit_fish = []
        
    def update(self):
        self.x += math.cos(math.radians(self.angle)) * self.speed
        self.y += math.sin(math.radians(self.angle)) * self.speed
        
        bounced = False
        if self.x < 10:
            self.x = 10
            self.angle = 180 - self.angle
            bounced = True
        elif self.x > SCREEN_WIDTH - 10:
            self.x = SCREEN_WIDTH - 10
            self.angle = 180 - self.angle
            bounced = True
            
        if self.y < 10:
            self.y = 10
            self.angle = -self.angle
            bounced = True
        elif self.y > SCREEN_HEIGHT - 160:
            self.y = SCREEN_HEIGHT - 160
            self.angle = -self.angle
            bounced = True
            
        if bounced:
            if self.bounces > 0:
                self.bounces -= 1
            else:
                self.active = False
        
        if self.x < -50 or self.x > SCREEN_WIDTH + 50 or self.y < -50:
            self.active = False
            
    def draw(self, surface):
        color = BULLET_TYPES[self.bullet_type]['color']
        size = 10 if self.charged else 8
        
        if self.max_bounces > 0 and self.bounces > 0:
            for i in range(self.bounces):
                bounce_color = tuple(max(0, c - 50 * (i + 1)) for c in color)
                pygame.draw.circle(surface, bounce_color, 
                                 (int(self.x - math.cos(math.radians(self.angle)) * (i + 1) * 8),
                                  int(self.y - math.sin(math.radians(self.angle)) * (i + 1) * 8)), 4)
        
        pygame.draw.circle(surface, color, (int(self.x), int(self.y)), size)
        pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), size // 2)
        
        if self.charged:
            pygame.draw.circle(surface, color, (int(self.x), int(self.y)), int(self.net_range * 0.3), 2)

class Fish:
    def __init__(self, fish_type, is_boss=False, x=None, y=None, direction=None):
        self.config = FISH_TYPES[fish_type]
        self.type = fish_type
        self.is_boss = is_boss
        self.is_special = self.config.get('special', False)
        
        self.size = self.config['size']
        self.base_speed = self.config['speed']
        self.speed = self.base_speed
        self.max_hp = self.config['hp']
        self.hp = self.max_hp
        self.score = self.config['score']
        self.coins = self.config['coins']
        self.body_color = self.config['body_color']
        self.fin_color = self.config['fin_color']
        self.has_stripes = self.config['stripes']
        self.skill_type = self.config['skill']
        
        self.animation_frame = 0
        self.animation_speed = 0.15
        
        if x is not None:
            self.x = x
            self.y = y
            self.direction = direction if direction is not None else random.uniform(-30, 30)
        else:
            is_large = self.size >= 50 or self.is_boss
            if is_large:
                self.x = -self.size * 2
                self.y = random.randint(80, SCREEN_HEIGHT - 220)
                self.direction = random.uniform(-20, 20)
            else:
                side = random.choice(['left', 'right'])
                if side == 'left':
                    self.x = -self.size
                    self.y = random.randint(80, SCREEN_HEIGHT - 220)
                    self.direction = random.uniform(-30, 30)
                else:
                    self.x = SCREEN_WIDTH + self.size
                    self.y = random.randint(80, SCREEN_HEIGHT - 220)
                    self.direction = random.uniform(150, 210)
            
        self.flash_timer = 0
        self.catch_animation = 0
        self.caught = False
        
        self.hate = 0
        self.hate_threshold = 3
        self.avoiding = False
        
        self.skill_cooldown = 0
        self.skill_active = False
        self.skill_effect_timer = 0
        
        self.boss_phase = 1
        self.shield_active = False
        self.shield_hp = 0
        
        self.invisible = False
        self.invisible_timer = 0
        
    def use_skill(self, game):
        if self.skill_cooldown > 0:
            return
            
        skill = self.skill_type
        
        if skill == 'speed_burst' and random.random() < 0.02:
            self.speed = self.base_speed * 2.5
            self.skill_effect_timer = 30
            self.skill_cooldown = 180
            
        elif skill == 'teleport' and random.random() < 0.008:
            self.x += random.randint(-150, 150)
            self.y += random.randint(-80, 80)
            self.x = max(self.size, min(SCREEN_WIDTH - self.size, self.x))
            self.y = max(self.size + 50, min(SCREEN_HEIGHT - 180 - self.size, self.y))
            self.flash_timer = 20
            self.skill_cooldown = 120
            
        elif skill == 'charge' and random.random() < 0.01:
            self.speed = self.base_speed * 3
            self.skill_effect_timer = 40
            self.skill_cooldown = 200
            
        elif skill == 'rage' and self.hp < self.max_hp * 0.5:
            if random.random() < 0.015:
                self.speed = self.base_speed * 2
                self.skill_effect_timer = 60
                self.skill_cooldown = 180
                
        elif skill == 'invisible' and random.random() < 0.005:
            self.invisible = True
            self.invisible_timer = 90
            self.skill_cooldown = 240
            
        elif skill == 'boss_abilities' and self.is_boss:
            if self.boss_phase == 2 and random.random() < 0.008:
                if not self.shield_active:
                    self.shield_active = True
                    self.shield_hp = 8
                    self.skill_cooldown = 300
            elif random.random() < 0.005:
                game.spawn_small_fish_wave(self.x, self.y)
                self.skill_cooldown = 250
            elif random.random() < 0.01:
                self.speed = self.base_speed * 2.5
                self.skill_effect_timer = 45
                self.skill_cooldown = 200
                
        elif skill == 'lightning':
            pass
        elif skill == 'explode':
            pass
        elif skill == 'treasure':
            pass
        
    def update(self, frozen=False, turret_pos=None):
        if self.caught:
            self.catch_animation += 1
            if self.catch_animation > 50:
                return False
            return True
            
        self.animation_frame += self.animation_speed
        
        if self.skill_cooldown > 0:
            self.skill_cooldown -= 1
        if self.skill_effect_timer > 0:
            self.skill_effect_timer -= 1
        else:
            self.speed = self.base_speed
            
        if self.invisible:
            self.invisible_timer -= 1
            if self.invisible_timer <= 0:
                self.invisible = False
        
        if self.avoiding and turret_pos:
            dx = self.x - turret_pos[0]
            dy = self.y - turret_pos[1]
            target_dir = math.degrees(math.atan2(dy, dx))
            dir_diff = target_dir - self.direction
            dir_diff = ((dir_diff + 180) % 360) - 180
            self.direction += dir_diff * 0.05
            
        speed = self.speed * 0.2 if frozen else self.speed
        self.x += math.cos(math.radians(self.direction)) * speed
        self.y += math.sin(math.radians(self.direction)) * speed
        
        if self.x < -self.size * 4 and self.direction > 90:
            return False
        if self.x > SCREEN_WIDTH + self.size * 4 and self.direction < 90:
            return False
            
        if self.y < self.size + 50 or self.y > SCREEN_HEIGHT - 180 - self.size:
            self.direction = -self.direction
            self.y = max(self.size + 50, min(SCREEN_HEIGHT - 180 - self.size, self.y))
            
        if random.random() < 0.006 and not self.avoiding:
            self.direction += random.uniform(-25, 25)
            self.direction = max(-70, min(70, self.direction))
            
        if self.flash_timer > 0:
            self.flash_timer -= 1
            
        return True
        
    def take_damage(self, damage):
        if self.shield_active:
            self.shield_hp -= damage
            if self.shield_hp <= 0:
                self.shield_active = False
            self.flash_timer = 10
            return False
            
        self.hp -= damage
        self.flash_timer = 15
        self.hate += 1
        
        if self.hate >= self.hate_threshold:
            self.avoiding = True
            
        if self.is_boss and self.hp <= self.max_hp * 0.5 and self.boss_phase == 1:
            self.boss_phase = 2
            self.base_speed *= 1.3
            self.speed = self.base_speed
            
        if self.hp <= 0:
            self.caught = True
            return True
        return False
        
    def draw(self, surface):
        if self.invisible:
            s = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (200, 200, 255, 80), (self.size, self.size), self.size)
            surface.blit(s, (int(self.x - self.size), int(self.y - self.size)))
            return
            
        if self.caught:
            alpha = 255 - self.catch_animation * 5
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
        
        if self.shield_active:
            s = pygame.Surface((self.size * 3, self.size * 3), pygame.SRCALPHA)
            pygame.draw.circle(s, (100, 200, 255, 100), (self.size * 1.5, self.size * 1.5), self.size * 1.3)
            pygame.draw.circle(s, (150, 220, 255, 150), (self.size * 1.5, self.size * 1.5), self.size * 1.3, 3)
            surface.blit(s, (int(self.x - self.size * 1.5), int(self.y - self.size * 1.5)))
        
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
        
        if self.is_special:
            glow_surf = pygame.Surface((body_length, body_height), pygame.SRCALPHA)
            pygame.draw.ellipse(glow_surf, (*body_color[:3], 80), (-10, -10, body_length + 20, body_height + 20))
            body.blit(glow_surf, (0, 0))
        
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
        
        if self.skill_effect_timer > 0:
            pygame.draw.circle(body, (255, 255, 0, 100), (int(eye_x), int(eye_y)), int(self.size * 0.3), 2)
        
        surf.blit(body, (int(center_x - body_length * 0.6), int(center_y - body_height * 0.5)))
        rotated = pygame.transform.rotate(surf, -self.direction)
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        surface.blit(rotated, rect)
        
        if self.is_boss or self.hp < self.max_hp:
            bar_width = self.size * 2.5
            bar_height = 12
            bar_x = int(self.x - bar_width // 2)
            bar_y = int(self.y - self.size - 25)
            
            pygame.draw.rect(surface, (50, 50, 50), (bar_x, bar_y, bar_width, bar_height), 2)
            pygame.draw.rect(surface, RED, (bar_x + 2, bar_y + 2, bar_width - 4, bar_height - 4))
            hp_percent = self.hp / self.max_hp
            hp_color = GREEN if hp_percent > 0.5 else YELLOW if hp_percent > 0.25 else RED
            pygame.draw.rect(surface, hp_color, (bar_x + 2, bar_y + 2, int((bar_width - 4) * hp_percent), bar_height - 4))
            
            if self.is_boss and self.boss_phase == 2:
                phase_text = font_small.render("ENRAGED!", True, RED)
                surface.blit(phase_text, (bar_x + 10, bar_y - 20))

class PowerUp:
    def __init__(self):
        types = list(POWERUP_TYPES.keys())
        self.type = random.choice(types)
        self.config = POWERUP_TYPES[self.type]
        
        self.x = random.randint(50, SCREEN_WIDTH - 50)
        self.y = random.randint(50, SCREEN_HEIGHT - 220)
        self.size = 28
        self.direction = random.uniform(0, 360)
        self.speed = 1
        self.active = True
        self.lifetime = 18000
        self.spawn_time = pygame.time.get_ticks()
        self.angle = 0
        
    def update(self):
        now = pygame.time.get_ticks()
        if now - self.spawn_time > self.lifetime:
            self.active = False
            return
            
        self.angle += 2
        self.x += math.cos(math.radians(self.direction)) * self.speed
        self.y += math.sin(math.radians(self.direction)) * self.speed
        
        if self.x < self.size or self.x > SCREEN_WIDTH - self.size:
            self.direction = 180 - self.direction
        if self.y < self.size or self.y > SCREEN_HEIGHT - 180 - self.size:
            self.direction = -self.direction
            
    def draw(self, surface):
        s = pygame.Surface((self.size * 2 + 10, self.size * 2 + 10), pygame.SRCALPHA)
        center = self.size + 5
        pygame.draw.circle(s, (*self.config['color'][:3], 60), (center, center), self.size + 5)
        
        rotated_surf = pygame.transform.rotate(s, self.angle)
        r = rotated_surf.get_rect(center=(int(self.x), int(self.y)))
        surface.blit(rotated_surf, r.topleft)
        
        pygame.draw.circle(surface, self.config['color'], (int(self.x), int(self.y)), self.size)
        pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), self.size - 6, 3)
        
        text = font_medium.render(self.config['icon'], True, WHITE)
        text_rect = text.get_rect(center=(int(self.x), int(self.y)))
        surface.blit(text, text_rect)

class FloatingText:
    def __init__(self, x, y, text, color, size='medium'):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.lifetime = 70
        self.alpha = 255
        self.size = size
        
    def update(self):
        self.y -= 1.2
        self.lifetime -= 1
        self.alpha = 255 * (self.lifetime / 70)
        return self.lifetime > 0
        
    def draw(self, surface):
        font = font_medium if self.size == 'medium' else font_large
        text = font.render(self.text, True, self.color)
        text.set_alpha(int(self.alpha))
        surface.blit(text, (int(self.x), int(self.y)))

class Button:
    def __init__(self, x, y, width, height, text, color, hover_color, callback):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.callback = callback
        self.hovered = False
        
    def check_hover(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)
        
    def click(self):
        if self.hovered:
            self.callback()
            return True
        return False
        
    def draw(self, surface):
        color = self.hover_color if self.hovered else self.color
        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=10)
        
        text = font_medium.render(self.text, True, WHITE)
        text_rect = text.get_rect(center=self.rect.center)
        surface.blit(text, text_rect)

class Game:
    def __init__(self):
        self.state = 'menu'
        self.turret = Turret()
        self.bullets = []
        self.fishes = []
        self.powerups = []
        self.floating_texts = []
        
        self.coins = 500
        self.score = 0
        self.highscore = 0
        self.wave = 1
        self.fish_caught = 0
        self.wave_fish_count = 0
        
        self.active_powerups = {}
        self.last_powerup_spawn = 0
        
        self.running = True
        self.paused = False
        
        self.bubbles = []
        for _ in range(35):
            self.bubbles.append({
                'x': random.randint(0, SCREEN_WIDTH),
                'y': random.randint(0, SCREEN_HEIGHT - 180),
                'size': random.randint(2, 14),
                'speed': random.uniform(0.4, 2.2)
            })
            
        self.wave_announce_timer = 0
        self.wave_announce_text = ""
        
        self.global_freeze = False
        self.global_freeze_end = 0
        
        self.create_menu_buttons()
        self.load_saved_game()
        
    def create_menu_buttons(self):
        center_x = SCREEN_WIDTH // 2
        self.menu_buttons = [
            Button(center_x - 150, 350, 300, 60, "NEW GAME", GREEN, (0, 200, 0), self.start_new_game),
            Button(center_x - 150, 430, 300, 60, "CONTINUE", BLUE, (0, 100, 200), self.continue_game),
            Button(center_x - 150, 510, 300, 60, "QUIT", RED, (200, 0, 0), self.quit_game)
        ]
        
    def load_saved_game(self):
        data = load_game_data()
        if data:
            self.highscore = data.get('highscore', 0)
        else:
            self.highscore = 0
            
    def save_game(self):
        data = {
            'highscore': max(self.highscore, self.score),
            'coins': self.coins,
            'score': self.score,
            'wave': self.wave,
            'turret_level': self.turret.level,
            'free_bullets': self.turret.free_bullets,
            'saved_date': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        save_game_data(data)
        
    def start_new_game(self):
        self.state = 'playing'
        self.coins = 500
        self.score = 0
        self.wave = 1
        self.fish_caught = 0
        self.turret = Turret()
        self.bullets = []
        self.fishes = []
        self.powerups = []
        self.floating_texts = []
        self.active_powerups = {}
        self.paused = False
        self.global_freeze = False
        self.global_freeze_end = 0
        self.wave_announce_timer = 0
        self.last_powerup_spawn = 0
        self.announce_wave()
        
    def continue_game(self):
        data = load_game_data()
        if data and 'turret_level' in data:
            self.state = 'playing'
            self.coins = data.get('coins', 500)
            self.score = data.get('score', 0)
            self.wave = data.get('wave', 1)
            self.highscore = data.get('highscore', 0)
            turret_level = data.get('turret_level', 1)
            free_bullets = data.get('free_bullets', 0)
            self.turret = Turret(level=turret_level, saved_free_bullets=free_bullets)
            self.bullets = []
            self.fishes = []
            self.powerups = []
            self.floating_texts = []
            self.active_powerups = {}
            self.announce_wave()
        else:
            self.start_new_game()
            
    def quit_game(self):
        self.running = False
        
    def announce_wave(self):
        self.wave_announce_timer = 120
        if self.wave % 15 == 0:
            self.wave_announce_text = f"Wave {self.wave} - BOSS COMING!"
        elif self.wave % 5 == 0:
            self.wave_announce_text = f"Wave {self.wave} - FISH WAVE!"
        else:
            self.wave_announce_text = f"Wave {self.wave}"
            
    def spawn_fish(self):
        if len(self.fishes) < 10 + self.wave:
            if self.wave_fish_count >= 20 and self.wave % 15 == 0:
                if not any(f.is_boss for f in self.fishes):
                    self.fishes.append(Fish('whale_boss', is_boss=True))
                    self.wave_fish_count = 0
                    return
                    
            if self.wave % 5 == 0 and self.wave_fish_count % 8 == 0 and random.random() < 0.3:
                self.spawn_wave_formation()
                return
                
            weights = {
                'sardine': max(5, 40 - self.wave),
                'clownfish': 30,
                'angelfish': 25 + self.wave // 2,
                'tuna': 20 + self.wave // 2,
                'shark': 12 + self.wave // 3,
                'golden_fish': 4 + self.wave // 5
            }
            
            if self.wave >= 3 and random.random() < 0.08:
                special_types = ['lightning_fish', 'bomb_fish', 'treasure_fish']
                fish_type = random.choice(special_types)
                self.fishes.append(Fish(fish_type))
                self.wave_fish_count += 1
                return
            
            total = sum(max(1, w) for w in weights.values())
            r = random.randint(1, total)
            current = 0
            
            for fish_type, weight in weights.items():
                current += max(1, weight)
                if r <= current:
                    self.fishes.append(Fish(fish_type))
                    self.wave_fish_count += 1
                    break
                    
    def spawn_wave_formation(self):
        formation_type = random.choice(['line', 'circle', 'v_shape'])
        base_y = random.randint(150, SCREEN_HEIGHT - 300)
        
        if formation_type == 'line':
            count = 8
            for i in range(count):
                x = -50 - i * 60
                y = base_y + (i - count//2) * 30
                fish = Fish('sardine', x=x, y=y, direction=0)
                self.fishes.append(fish)
                self.wave_fish_count += 1
                
        elif formation_type == 'circle':
            count = 12
            radius = 100
            center_x = -radius
            for i in range(count):
                angle = (i / count) * math.pi * 2
                x = center_x + math.cos(angle) * radius
                y = base_y + math.sin(angle) * radius
                fish = Fish('clownfish', x=x, y=y, direction=0)
                self.fishes.append(fish)
                self.wave_fish_count += 1
                
        elif formation_type == 'v_shape':
            count = 7
            for i in range(count):
                x = -50 - i * 50
                offset = abs(i - count//2) * 30
                fish = Fish('angelfish', x=x, y=base_y - offset, direction=30)
                self.fishes.append(fish)
                fish = Fish('angelfish', x=x, y=base_y + offset, direction=-30)
                self.fishes.append(fish)
                self.wave_fish_count += 2
    
    def spawn_small_fish_wave(self, boss_x, boss_y):
        for _ in range(6):
            angle = random.uniform(0, 360)
            dist = random.randint(100, 200)
            x = boss_x + math.cos(math.radians(angle)) * dist
            y = boss_y + math.sin(math.radians(angle)) * dist
            fish = Fish('sardine', x=x, y=y, direction=angle + 180)
            fish.hp = 1
            self.fishes.append(fish)
                    
    def spawn_powerup(self):
        now = pygame.time.get_ticks()
        spawn_interval = random.randint(10000, 15000)
        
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
                if dist < bullet.net_range * 1.5 + fish.size:
                    bullet.hit_fish.append(fish)
                    
                    caught = fish.take_damage(bullet.power)
                    
                    if fish.type == 'lightning_fish' and caught:
                        self.global_freeze = True
                        self.global_freeze_end = pygame.time.get_ticks() + 2000
                        multiplier = 2 if 'double_coins' in self.active_powerups else 1
                        coins_earned += fish.coins * multiplier
                        score_earned += fish.score
                        self.fish_caught += 1
                        self.floating_texts.append(FloatingText(fish.x, fish.y, "⚡ LIGHTNING!", YELLOW, 'large'))
                        
                    elif fish.type == 'bomb_fish' and caught:
                        explosion_radius = 150
                        for f in self.fishes[:]:
                            if not f.caught and f != fish:
                                d = math.hypot(fish.x - f.x, fish.y - f.y)
                                if d < explosion_radius and random.random() < 0.6:
                                    f.hp = 0
                                    f.caught = True
                                    m = 2 if 'double_coins' in self.active_powerups else 1
                                    coins_earned += f.coins * m
                                    score_earned += f.score
                                    self.fish_caught += 1
                        multiplier = 2 if 'double_coins' in self.active_powerups else 1
                        coins_earned += fish.coins * multiplier
                        score_earned += fish.score
                        self.fish_caught += 1
                        self.floating_texts.append(FloatingText(fish.x, fish.y, "💥 EXPLOSION!", ORANGE, 'large'))
                        
                    elif fish.type == 'treasure_fish' and caught:
                        types = list(POWERUP_TYPES.keys())
                        for _ in range(2):
                            self.active_powerups[random.choice(types)] = pygame.time.get_ticks() + 10000
                        multiplier = 2 if 'double_coins' in self.active_powerups else 1
                        coins_earned += fish.coins * multiplier
                        score_earned += fish.score
                        self.fish_caught += 1
                        self.floating_texts.append(FloatingText(fish.x, fish.y, "🎁 TREASURE!", GOLD, 'large'))
                        
                    elif caught:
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
                    self.floating_texts.append(FloatingText(powerup.x, powerup.y, 
                                                           f"Got {powerup.config['name']}!", 
                                                           powerup.config['color']))
                    
        self.coins += coins_earned
        self.score += score_earned
        
        if self.score > self.highscore:
            self.highscore = self.score
            
        if self.fish_caught >= 15 + self.wave * 2:
            self.wave += 1
            self.fish_caught = 0
            self.announce_wave()
            self.save_game()
            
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
            self.floating_texts.append(FloatingText(self.turret.x, self.turret.y - 100,
                                                   f"+{POWERUP_TYPES['free_bullets']['count']} Free Bullets!", 
                                                   GOLD))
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
            
    def shoot(self, is_charged=False):
        if 'multi_shot' in self.active_powerups:
            angles = [-12, 0, 12]
            original_angle = self.turret.angle
            any_shot = False
            no_money_flag = False
            heat_immune = 'heat_immunity' in self.active_powerups
            for offset in angles:
                self.turret.angle = original_angle + offset
                bullet, new_coins, no_money, charged = self.turret.shoot(self.coins, heat_immune)
                if bullet:
                    self.bullets.append(bullet)
                    self.coins = new_coins
                    any_shot = True
                if no_money:
                    no_money_flag = True
            self.turret.angle = original_angle
            return any_shot, no_money_flag
        else:
            heat_immune = 'heat_immunity' in self.active_powerups
            if is_charged:
                bullet, new_coins, no_money, charged = self.turret.release_charge(self.coins)
            else:
                bullet, new_coins, no_money, charged = self.turret.shoot(self.coins, heat_immune)
            if bullet:
                self.bullets.append(bullet)
                self.coins = new_coins
                return True, no_money
            return False, no_money
                
    def update(self):
        if self.paused or self.state != 'playing':
            return
            
        now = pygame.time.get_ticks()
        
        if self.global_freeze and now > self.global_freeze_end:
            self.global_freeze = False
            
        if self.wave_announce_timer > 0:
            self.wave_announce_timer -= 1
            
        self.spawn_fish()
        self.spawn_powerup()
        
        for bubble in self.bubbles:
            bubble['y'] -= bubble['speed']
            if bubble['y'] < -bubble['size']:
                bubble['y'] = SCREEN_HEIGHT - 150
                bubble['x'] = random.randint(0, SCREEN_WIDTH)
        
        for bullet in self.bullets[:]:
            bullet.update()
            if not bullet.active:
                self.bullets.remove(bullet)
                
        frozen = self.global_freeze or 'freeze' in self.active_powerups
        turret_pos = (self.turret.x, self.turret.y)
        for fish in self.fishes[:]:
            fish.use_skill(self)
            if not fish.update(frozen, turret_pos):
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
        self.turret.update()
        
    def draw_background(self, surface):
        for y in range(SCREEN_HEIGHT - 120):
            progress = y / (SCREEN_HEIGHT - 120)
            r = int(0 + progress * 10)
            g = int(80 - progress * 20)
            b = int(180 - progress * 30)
            pygame.draw.line(surface, (r, g, b), (0, y), (SCREEN_WIDTH, y))
        
        for i in range(1, 7):
            y = i * (SCREEN_HEIGHT - 200) // 6
            alpha = 80 - i * 10
            s = pygame.Surface((SCREEN_WIDTH, 2), pygame.SRCALPHA)
            s.fill((100, 200, 255, alpha))
            surface.blit(s, (0, y))
        
        for bubble in self.bubbles:
            alpha = 70 + int(50 * (1 - bubble['y'] / SCREEN_HEIGHT))
            s = pygame.Surface((bubble['size'] * 2, bubble['size'] * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (255, 255, 255, alpha), 
                              (bubble['size'], bubble['size']), bubble['size'])
            pygame.draw.circle(s, (255, 255, 255, alpha + 60), 
                              (bubble['size'] - bubble['size'] // 3, 
                               bubble['size'] - bubble['size'] // 3), bubble['size'] // 4)
            surface.blit(s, (int(bubble['x'] - bubble['size']), int(bubble['y'] - bubble['size'])))
        
        sand_color = (194, 178, 128)
        pygame.draw.rect(surface, sand_color, (0, SCREEN_HEIGHT - 160, SCREEN_WIDTH, 60))
        for _ in range(60):
            rx = random.randint(0, SCREEN_WIDTH)
            ry = random.randint(SCREEN_HEIGHT - 160, SCREEN_HEIGHT - 115)
            pygame.draw.circle(surface, (174, 158, 108), (rx, ry), random.randint(1, 3))
        
        if self.global_freeze:
            s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            s.fill((150, 200, 255, 50))
            surface.blit(s, (0, 0))
            
    def draw_menu(self, surface):
        surface.fill(DEEP_BLUE)
        
        for i in range(20):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            pygame.draw.circle(surface, (50, 100, 150), (x, y), random.randint(10, 40))
        
        title = font_huge.render("🎣 FISHING MASTER", True, GOLD)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 180))
        surface.blit(title, title_rect)
        
        subtitle = font_medium.render("Deluxe Edition", True, LIGHT_BLUE)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 260))
        surface.blit(subtitle, subtitle_rect)
        
        highscore_text = font_large.render(f"High Score: {self.highscore}", True, WHITE)
        highscore_rect = highscore_text.get_rect(center=(SCREEN_WIDTH // 2, 310))
        surface.blit(highscore_text, highscore_rect)
        
        for button in self.menu_buttons:
            button.draw(surface)
            
        controls_text = font_small.render(
            "Controls: Mouse to aim | Click/Space to shoot | Hold to charge | ,/. to switch bullets | U to upgrade | S to save | P to pause",
            True, LIGHT_BLUE)
        controls_rect = controls_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
        surface.blit(controls_text, controls_rect)
        
    def draw_pause_menu(self, surface):
        s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        s.fill((0, 0, 0, 180))
        surface.blit(s, (0, 0))
        
        pause_text = font_huge.render("PAUSED", True, WHITE)
        text_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 80))
        surface.blit(pause_text, text_rect)
        
        resume_text = font_medium.render("Press P to Resume", True, LIGHT_BLUE)
        resume_rect = resume_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        surface.blit(resume_text, resume_rect)
        
        menu_text = font_medium.render("Press ESC to Main Menu", True, LIGHT_BLUE)
        menu_rect = menu_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        surface.blit(menu_text, menu_rect)
        
    def draw(self, surface):
        if self.state == 'menu':
            self.draw_menu(surface)
            return
            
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
        
        coin_text = font_large.render(f"💰 {self.coins}", True, GOLD)
        surface.blit(coin_text, (30, SCREEN_HEIGHT - 110))
        
        score_text = font_medium.render(f"Score: {self.score}", True, WHITE)
        surface.blit(score_text, (30, SCREEN_HEIGHT - 70))
        
        high_text = font_medium.render(f"🏆 {self.highscore}", True, ORANGE)
        surface.blit(high_text, (240, SCREEN_HEIGHT - 110))
        
        wave_text = font_medium.render(f"Wave {self.wave}", True, GREEN)
        surface.blit(wave_text, (240, SCREEN_HEIGHT - 70))
        
        bullet_config = BULLET_TYPES[self.turret.bullet_type]
        bullet_text = font_medium.render(f"Bullet: {bullet_config['name']}", True, bullet_config['color'])
        cost_text = font_small.render(f"Cost: {bullet_config['cost']}", True, WHITE)
        surface.blit(bullet_text, (420, SCREEN_HEIGHT - 110))
        surface.blit(cost_text, (420, SCREEN_HEIGHT - 75))
        
        if self.turret.free_bullets > 0:
            free_text = font_small.render(f"🎯 Free: {self.turret.free_bullets}", True, GREEN)
            surface.blit(free_text, (560, SCREEN_HEIGHT - 75))
            
        if self.turret.level < 5:
            upgrade_cost = TURRET_LEVELS[self.turret.level + 1]['upgrade_cost']
            can_upgrade = self.coins >= upgrade_cost
            upgrade_text = font_medium.render(f"[U]pgrade ( {upgrade_cost} )", True, GREEN if can_upgrade else RED)
            surface.blit(upgrade_text, (700, SCREEN_HEIGHT - 95))
        else:
            max_text = font_medium.render("MAX LEVEL!", True, GOLD)
            surface.blit(max_text, (700, SCREEN_HEIGHT - 95))
            
        controls_text = font_small.render("< >: Switch Bullet | S: Save | P: Pause | ESC: Quit", True, LIGHT_BLUE)
        surface.blit(controls_text, (SCREEN_WIDTH - 420, SCREEN_HEIGHT - 60))
        
        shoot_text = font_small.render("SPACE / Click: Shoot | Hold to Charge", True, WHITE)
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
                
        if self.wave_announce_timer > 0:
            wave_text = font_huge.render(self.wave_announce_text, True, GOLD)
            wave_rect = wave_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
            surface.blit(wave_text, wave_rect)
                
        if self.paused:
            self.draw_pause_menu(surface)
            
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                if self.state == 'playing':
                    self.save_game()
                self.running = False
                
            elif self.state == 'menu':
                if event.type == pygame.MOUSEMOTION:
                    for button in self.menu_buttons:
                        button.check_hover(event.pos)
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        for button in self.menu_buttons:
                            if button.click():
                                break
                                
            elif event.type == pygame.MOUSEMOTION:
                self.turret.rotate(event.pos)
                
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and not self.paused:
                    self.turret.start_charge()
                    
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1 and not self.paused:
                    if self.turret.charging:
                        charge_time = self.turret.get_charge_percent()
                        is_charged = charge_time > 0.2
                        success, no_money = self.shoot(is_charged=is_charged)
                        if no_money:
                            self.floating_texts.append(FloatingText(
                                self.turret.x, self.turret.y - 80, 
                                "Not enough coins!", RED))
                    
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and not self.paused:
                    if not self.turret.charging:
                        self.turret.start_charge()
                        
                elif event.key == pygame.K_COMMA:
                    msg = self.turret.switch_bullet(-1)
                    self.floating_texts.append(FloatingText(
                        self.turret.x, self.turret.y - 80, msg, WHITE))
                        
                elif event.key == pygame.K_PERIOD:
                    msg = self.turret.switch_bullet(1)
                    self.floating_texts.append(FloatingText(
                        self.turret.x, self.turret.y - 80, msg, WHITE))
                        
                elif event.key == pygame.K_s:
                    self.save_game()
                    self.floating_texts.append(FloatingText(
                        SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2,
                        "Game Saved!", GOLD))
                        
                elif event.key == pygame.K_u:
                    success, new_coins, msg = self.turret.upgrade(self.coins)
                    if success:
                        self.coins = new_coins
                    self.floating_texts.append(FloatingText(
                        self.turret.x, self.turret.y - 80, 
                        msg, GREEN if success else RED))
                        
                elif event.key == pygame.K_p:
                    self.paused = not self.paused
                    if self.paused:
                        self.save_game()
                        
                elif event.key == pygame.K_ESCAPE:
                    if self.state == 'playing':
                        self.save_game()
                        self.state = 'menu'
                        self.paused = False
                    else:
                        self.running = False
                    
            elif event.type == pygame.KEYUP:
                if event.key == pygame.K_SPACE and not self.paused:
                    if self.turret.charging:
                        charge_time = self.turret.get_charge_percent()
                        is_charged = charge_time > 0.2
                        success, no_money = self.shoot(is_charged=is_charged)
                        if no_money:
                            self.floating_texts.append(FloatingText(
                                self.turret.x, self.turret.y - 80, 
                                "Not enough coins!", RED))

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