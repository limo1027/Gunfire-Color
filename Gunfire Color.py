import pygame
import sys
import math
import random
import os
import ast
import datetime

def load_embedded_image(filename):
    """Nuitka打包后加载嵌入图片的正确方法"""
    try:
        # Nuitka打包后，资源文件会在exe同目录
        if getattr(sys, 'frozen', False):
            # 打包环境：exe所在目录
            base_path = os.path.dirname(sys.executable)
        else:
            base_path = os.path.dirname(__file__)

        # 构建路径
        image_path = os.path.join(base_path, filename)

        # 加载图片
        if os.path.exists(image_path):
            image = pygame.image.load(image_path)
            return image
        else:
            raise FileNotFoundError

    except Exception as e:
        # 创建备用图标
        return create_fallback_icon()

def create_fallback_icon():
    """创建备用图标"""
    icon = pygame.Surface((32, 32))
    icon.fill((50, 150, 255))  # 蓝色背景
    # 简单游戏图标：枪+塔
    pygame.draw.rect(icon, (200, 200, 200), (10, 14, 12, 4))  # 枪管
    pygame.draw.rect(icon, (150, 100, 50), (8, 12, 4, 8))     # 枪托
    pygame.draw.rect(icon, (100, 200, 100), (22, 18, 4, 8))   # 塔
    return icon

def set_weapon():
    player.weapons["HALFHEAL"] = {"damage": 0, "cooldown": 25, "color": (255, 100, 100), "size": 7, "use_ammo": 1}

def change_level():
    game_state.current_level = 666
    global tower_spots, goal
    tower_spots, goal = create_level(666)
    
# 初始化 Pygame
pygame.init()
pygame.mixer.init()
# 屏幕设置
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("枪火平台 - Gunfire Platform")
icon = load_embedded_image("logo.png")
pygame.display.set_icon(icon)
# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 120, 255)
YELLOW = (255, 255, 0)
PURPLE = (180, 0, 255)
ORANGE = (255, 165, 0)
CYAN = (0, 255, 255)
GRAY = (128, 128, 128)
BROWN = (139, 69, 19)
PINK = (255, 192, 203)
DARK_GREEN = (0, 100, 0)
LIGHT_BLUE = (173, 216, 230)
DARK_BLUE = (0, 0, 139)
DARK_RED = (130, 0, 0)
GOLD = (255, 215, 0)
MAGENTA = (255, 0, 255)

# 时钟
clock = pygame.time.Clock()
FPS = 60
buff_count = 3
dt = 60 / FPS
# 字体
font = pygame.font.SysFont("simhei", 24)
small_font = pygame.font.SysFont("simhei", 18)
title_font = pygame.font.SysFont("simhei", 60)
menu_font = pygame.font.SysFont("simhei", 36)

# ============================================
# 游戏状态
# ============================================

class GameState:
    def __init__(self):
        self.current_screen = "MAIN_MENU"  # MAIN_MENU, DIFFICULTY, INSTRUCTIONS, GAME, GAME_OVER, VICTORY
        self.current_level = 1
        self.max_level = 8
        self.game_over = False
        self.victory = False
        self.show_tower_menu = False
        self.selected_tower_spot = None
        self.difficulty = "NORMAL"  # EASY, NORMAL, HARD
        self.stop = False
    def set_difficulty(self, difficulty):
        try:
            del self.runner
        except:
            pass
        self.difficulty = difficulty
        # 根据难度调整游戏参数
        if difficulty == "EASY":
            self.player_start_money = 300
            self.player_start_health = 150
            self.enemy_damage_multiplier = 0.7
            self.buff_multiplier = 2.0
        elif difficulty == "NORMAL":
            self.player_start_money = 200
            self.player_start_health = 100
            self.enemy_damage_multiplier = 1.0
            self.buff_multiplier = 0.8
        elif difficulty == "HARD":
            self.player_start_money = 150
            self.player_start_health = 80
            self.enemy_damage_multiplier = 1.3
            self.buff_multiplier = 0.2
game_state = GameState()

class Achievement:
    def __init__(self):
        self.grenade_kill_towers = 0
        self.check_floor = False
        self.achievements = {
        "爆破专家": {"description": "用手雷击破3个塔", "cheak_unlocked": lambda: self.grenade_kill_towers >= 3, "unlocked": False},
        "经济适用": {"description": "不建造任何塔通关第四关", "cheak_unlocked": lambda: game_state.current_level == 4 and len(monster_towers) == 0 and len(towers) == 0, "unlocked": False},
        "守财奴": {"description": "结束时金钱大于20000元", "cheak_unlocked": lambda: game_state.victory and player.money >= 20000, "unlocked": False},
        "流连忘返": {"description": "磨蹭了10分钟以上才过关", "cheak_unlocked": lambda: (player.time > 36000 and game_state.victory), "unlocked": False},
        "平台之争": {"description": "不碰到地面的情况下过第一、二关", "cheak_unlocked": lambda: (not self.check_floor) and game_state.current_level == 3, "unlocked": False},
        "极致身法": {"description": "在无尽模式下到达第100波", "cheak_unlocked": lambda: game_state.current_screen == "SURVIVAL" and ssr.wave >= 100, "unlocked": False},
        "探险者": {"description": "解锁全部隐藏内容", "cheak_unlocked": lambda: game_state.current_level == 666 and len(player.weapons) == 6 and buff_count == 360, "unlocked": False},
        "行者": {"description": "在大地图中移动10000像素", "cheak_unlocked": lambda: getattr(game_state, "runner", 0) >= 10000 , "unlocked": False},
                             }

    def update(self):
        if player.rect.centery >= SCREEN_HEIGHT - 40:
            self.check_floor = True
        for _, value in self.achievements.items():
            if not value["unlocked"]:
                if value["cheak_unlocked"]():
                    value["unlocked"] = True
                    pygame.mixer.Sound("ding.wav").play()
                

    def save(self):
        with open("game.pak", mode='w', encoding='utf-8') as f:
            f.write(str([key for key, value in self.achievements.items() if value.get('unlocked')]))



    def load(self):
        try:

            with open("game.pak", mode='r', encoding="utf-8") as f:
                content = str(f.read()).split("-" * 60)[-1]

            unlocked_list = ast.literal_eval(content.strip())
            for achievement_name in unlocked_list:
                if achievement_name in self.achievements:
                    self.achievements[achievement_name]["unlocked"] = True

        except FileNotFoundError:
            pass

ach = Achievement()
ach.load()
# ============================================
# 按钮类
# ============================================
class Button:
    def __init__(self, x, y, width, height, text, color, hover_color, text_color=WHITE):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.is_hovered = False

    def draw(self, surface):
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.rect, 3, border_radius=10)

        text_surf = menu_font.render(self.text, True, self.text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def check_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos)
        return self.is_hovered

    def is_clicked(self, pos, click):
        return self.rect.collidepoint(pos) and click

# ============================================
# 游戏精灵类
# ============================================
class Particle(pygame.sprite.Sprite):
    def __init__(self, color, x, y, dx, dy):
        super().__init__()
        self.image = pygame.Surface((10, 10), pygame.SRCALPHA)
        self.alpha = 255
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.lifetime = random.randint(20, 30)
        self.y_velocity = 0
        self.speed = random.randint(2, 5)
        self.dx = dx
        self.dy = dy

    def update(self):
        self.y_velocity += 0.15 * dt
        self.lifetime -= 1 * dt

        # 移动
        self.rect.x += self.dx * self.speed
        self.rect.y += self.dy * self.speed + self.y_velocity
        self.dx = self.dx + random.uniform(-0.03, 0.03)
        self.speed *= 0.97
        if self.lifetime == 0:
            self.kill()



class TextSprite(pygame.sprite.Sprite):
    """文本精灵 - 可动态更新"""
    def __init__(self, font, text="", color=(255, 255, 255),
                 position=(0, 0), bg_color=None):
        super().__init__()
        self.font = font
        self._text = text
        self.color = color
        self.bg_color = bg_color
        self.position = position

        # 初始渲染
        self.image = self.font.render(self._text, True, self.color, self.bg_color)
        self.rect = self.image.get_rect(topleft=self.position)

    @property
    def text(self):
        return self._text

    @text.setter
    def text(self, value):
        """设置文本时自动更新Surface"""
        if self._text != value and game_state.current_screen == "GAME":
            self._text = str(value)
            self.image = self.font.render(self._text, True, self.color, self.bg_color)
            self.rect = self.image.get_rect(topleft=self.position)

    def draw(self, screen):
        """绘制（兼容Group.draw()）"""
        screen.blit(self.image, self.rect)


class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.time = 0
        self.image = pygame.Surface((30, 50))
        self.image.fill(BLUE)
        self.rect = self.image.get_rect()
        self.rect.center = (100, 300)

        # 玩家属性
        self.speed = 5
        self.jump_power = 16
        self.y_velocity = 0
        self.max_jump = 2
        self.jumps = 2
        self.is_jumping = False
        self.health = game_state.player_start_health
        self.max_health = game_state.player_start_health
        self.money = game_state.player_start_money

        # 武器系统
        self.current_weapon = "PISTOL"
        self.weapons = {
        "PISTOL": {
            "damage": 18,      # 15→18，稍微提升
            "cooldown": 12,    # 15→12，射速更快
            "color": YELLOW, 
            "size": 8,
            "description": "异次元手枪"
        },
        "SHOTGUN": {
            "damage": 4,       # 5→4，降低单发伤害
            "cooldown": 28,    # 25→28，增加冷却
            "color": ORANGE, 
            "size": 6, 
            "spread": 3,       # 5→3，减少散射范围
            "description": "近距离爆发"
        },
        "SNIPER": {
            "damage": 75,     # 80→100，提高爆发伤害
            "cooldown": 45,    # 35→45，增加冷却作为平衡
            "color": CYAN, 
            "size": 9,
            "description": "远程高伤",
        },
        "SPLIT": {
            "damage": 25,      # 30→25，降低主弹伤害
            "cooldown": 45,    # 40→45，增加冷却
            "color": BLUE, 
            "size": 7,
            "description": "分裂攻击",
            
        },
        "TRACKER": {
            "damage": 18,      # 20→18，略降
            "cooldown": 40,    # 35→40，增加冷却
            "color": MAGENTA, 
            "size": 7,
            "description": "自动追踪"
        },
        "HEAL": {
            "damage": 10,      # 20→18，略降
            "cooldown": 20,    # 35→40，增加冷却
            "color": GREEN, 
            "size": 4,
            "description": "攻击回血"
        },        
    }
        self.shoot_cooldown = 0
        self.time = 0

        # 技能
        self.skills = {
            "GRENADE": {"cooldown": 90, "current": 0, "damage": 100, "radius": 80},
            "ADDSPOT": {"cooldown": 90, "current": 0, "damage": 0, "radius": 80, "cost": 200}
        }
    def move_x(self, step):
        if game_state.current_screen == "GAME" or game_state.current_screen == "SURVIVAL":
            self.rect.x += step * dt
        elif game_state.current_screen == "BIGMAP":
            bm.move_x(-1 * step * dt)
            
    def move_y(self, step):
        if game_state.current_screen == "GAME" or game_state.current_screen == "SURVIVAL":
            self.rect.y += step
        elif game_state.current_screen == "BIGMAP":
            bm.move_y(-1 * step * dt)

    def handle_events(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_a]:
            self.move_x(-self.speed)
        if keys[pygame.K_d]:
            self.move_x(self.speed)

        # 武器切换
        if keys[pygame.K_1]:
            self.current_weapon = "PISTOL"
        if keys[pygame.K_2]:
            self.current_weapon = "SHOTGUN"
        if keys[pygame.K_3]:
            self.current_weapon = "SNIPER"
        if keys[pygame.K_4]:
            self.current_weapon = "SPLIT"
        if keys[pygame.K_5]:
            self.current_weapon = "TRACKER"
        if keys[pygame.K_6] and "HALFHEAL" in self.weapons:
            self.current_weapon = "HALFHEAL"
        if keys[pygame.K_7] and "HEAL" in self.weapons:
            self.current_weapon = "HEAL"

        # 使用技能
        if keys[pygame.K_q] and self.skills["GRENADE"]["current"] == 0:
            self.throw_grenade()
        if keys[pygame.K_f] and self.skills["ADDSPOT"]["current"] == 0 and self.money >= self.skills["ADDSPOT"]["cost"]:
            self.add_spot()


    def check_hit(self, platforms):
        horizontal_collision = False
        for platform in platforms:
            if self.rect.colliderect(platform.rect) and (platform.color == worldsystem.color or platform.color == "gray"):
                # 判断是从左侧还是右侧碰撞
                if self.old_x + self.rect.width <= platform.rect.left:  # 从左侧碰撞
                    self.rect.right = platform.rect.left
                    horizontal_collision = True
                elif self.old_x >= platform.rect.right:  # 从右侧碰撞
                    self.rect.left = platform.rect.right
                    horizontal_collision = True
        # ========== 垂直碰撞检测 ==========
        for platform in platforms:
            if self.rect.colliderect(platform.rect) and (platform.color == worldsystem.color or platform.color == "gray"):
                # 判断是从上方还是下方碰撞
                if self.old_y + self.rect.height <= platform.rect.top:  # 从上方落下
                    self.rect.bottom = platform.rect.top
                    self.y_velocity = 0
                    self.jumps = self.max_jump
                elif self.old_y >= platform.rect.bottom:  # 从下方碰撞（头顶）
                    self.rect.top = platform.rect.bottom
                    self.y_velocity = 0  # 停止上升
            

        # 边界检查
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
        if self.rect.top < 0:
            self.rect.top = 0
        if self.rect.bottom > SCREEN_HEIGHT:
            self.rect.bottom = SCREEN_HEIGHT
            self.y_velocity = 0
            self.jumps = self.max_jump
            self.health = 0
    
    def update(self, platforms):
        # 水平移动
        self.old_x, self.old_y = self.rect.x, self.rect.y
        self.handle_events()
        # 冷却更新
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1 * dt

        for skill in self.skills.values():
            if skill["current"] > 0:
                skill["current"] -= 1 * dt

        # 射击
        if pygame.mouse.get_pressed()[0] and self.shoot_cooldown == 0 and not game_state.show_tower_menu:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            self.shoot(mouse_x, mouse_y)
            if help_text.text == "按下鼠标左键发射子弹":
                help_text.text = ""
                help_text.rect.x = 250
                help_text.rect.y = 250
            elif help_text == "非常好，现在试着按下数字键来切换武器":
                help_text.text = ""
                help_text.rect.x = 250
                help_text.rect.y = 250
            self.shoot_cooldown = self.weapons[self.current_weapon]["cooldown"]

        # 重力与跳跃
        self.y_velocity += 0.5 * dt
        self.rect.y += self.y_velocity * dt

        # 平台碰撞
        self.check_hit(platforms)

        self.time += 1 * dt
        
    def jump(self):
        if not self.jumps == 0:
            self.y_velocity = -self.jump_power
            self.jumps -= 1

    def shoot(self, target_x, target_y):
        weapon = self.weapons[self.current_weapon]
        if self.current_weapon == "SHOTGUN":
            # 霰弹枪散射
            for i in range(-2, 2):
                angle_offset = i * (weapon["spread"] * math.pi / 180)
                start_x, start_y = self.rect.center
                dx = target_x - start_x
                dy = target_y - start_y
                distance = max(1, math.sqrt(dx * dx + dy * dy))

                angle = math.atan2(dy, dx) + angle_offset
                dx = math.cos(angle)
                dy = math.sin(angle)

                bullet = Bullet(start_x, start_y, dx, dy, weapon, self.current_weapon)
                all_sprites.add(bullet)
                bullets.add(bullet)
        else:
            # 普通武器
            start_x, start_y = self.rect.center
            dx = target_x - start_x
            dy = target_y - start_y
            distance = max(1, math.sqrt(dx * dx + dy * dy))
            dx, dy = dx / distance, dy / distance
            bullet = Bullet(start_x, start_y, dx, dy, weapon, self.current_weapon)
            all_sprites.add(bullet)
            bullets.add(bullet)

    def throw_grenade(self):
        mouse_x, mouse_y = pygame.mouse.get_pos()
        start_x, start_y = self.rect.center
        dx = mouse_x - start_x
        dy = mouse_y - start_y
        distance = max(1, math.sqrt(dx * dx + dy * dy))
        dx, dy = dx / distance, dy / distance

        grenade = Grenade(start_x, start_y, dx, dy, self.skills["GRENADE"])
        all_sprites.add(grenade)
        grenades.add(grenade)
        self.skills["GRENADE"]["current"] = self.skills["GRENADE"]["cooldown"]

    def add_spot(self):
        tower_spots.append((self.rect.left, self.rect.top-10))
        self.skills["ADDSPOT"]["current"] = self.skills["ADDSPOT"]["cooldown"]
        self.money -= self.skills["ADDSPOT"]["cost"]

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, dx, dy, weapon_data, weapon_type):
        super().__init__()
        self.weapon_type = weapon_type
        self.damage = weapon_data["damage"]
        self.image = pygame.Surface((weapon_data["size"], weapon_data["size"]))
        self.image.fill(weapon_data["color"])
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.weapon_data = weapon_data
        self.speed = 12 if weapon_type == "SNIPER" else 8
        self.dx = dx
        self.dy = dy
        self.lifetime = 90

        if weapon_type == "TRACKER":
            distance = max(1, math.sqrt(dx * dx + dy * dy))
            self.direction_x = dx / distance
            self.direction_y = dy / distance
            self.turn_speed = 0.1
            self.target = False
            self.lifetime = float('inf')

    def update(self, *args):
        if self.weapon_type == "TRACKER":
            if not self.target or not self.target.alive():
                self.find_nearest_enemy()

            else:
                target_x, target_y = self.target.rect.center
                dx = target_x - self.rect.centerx
                dy = target_y - self.rect.centery
                distance = max(1, math.sqrt(dx * dx + dy * dy))

                # 计算目标方向
                target_dir_x = dx / distance
                target_dir_y = dy / distance

                # 逐渐转向目标方向
                self.direction_x += (target_dir_x - self.direction_x) * self.turn_speed
                self.direction_y += (target_dir_y - self.direction_y) * self.turn_speed

                # 标准化方向向量
                norm = max(1, math.sqrt(self.direction_x**2 + self.direction_y**2))
                self.direction_x /= norm
                self.direction_y /= norm
                self.dx = self.direction_x
                self.dy = self.direction_y
        self.rect.x += self.dx * self.speed * dt
        self.rect.y += self.dy * self.speed * dt
        self.lifetime -= 1 * dt
        if self.lifetime <= 0:
            self.kill()

        if (self.rect.right < 0 or self.rect.left > SCREEN_WIDTH or
            self.rect.bottom < 0 or self.rect.top > SCREEN_HEIGHT):
            if self.weapon_type == "SNIPER":
                player.weapons["SNIPER"]["damage"] = 55
            self.kill()

    def find_nearest_enemy(self):
        """寻找最近的敌人"""
        min_distance = float('inf')
        nearest_enemy = None
        for enemy in enemies:
            dx = enemy.rect.centerx - self.rect.centerx
            dy = enemy.rect.centery - self.rect.centery
            distance = math.sqrt(dx * dx + dy * dy)

            if distance < min_distance:  # 追踪范围
                min_distance = distance
                nearest_enemy = enemy
                self.dx = dx / distance
                self.dy = dy / distance
                self.target = nearest_enemy


class Grenade(pygame.sprite.Sprite):
    def __init__(self, x, y, dx, dy, grenade_data):
        super().__init__()
        self.image = pygame.Surface((15, 15))
        self.image.fill(RED)
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.dx = dx
        self.y_velocity = dy
        self.speed = 15
        self.timer = 60
        self.damage = grenade_data["damage"]
        self.radius = grenade_data["radius"]
        self.bounce_count = 0
        self.max_bounces = 3

    def update(self, *args):
        # 应用重力
        # 保存旧位置用于碰撞检测
        old_x, old_y = self.rect.x, self.rect.y
        self.y_velocity += 0.01 * dt

        # 移动
        self.rect.x += self.dx * self.speed * dt 
        self.rect.y += self.y_velocity * self.speed * dt 

        # 平台碰撞检测
        for platform in platforms:
            if self.rect.colliderect(platform.rect) and (platform.color == worldsystem.color or platform.color == "gray"):
                # 从上方碰撞平台
                if old_y + self.rect.height <= platform.rect.top and self.rect.bottom >= platform.rect.top:
                    self.rect.bottom = platform.rect.top
                    self.y_velocity = -self.y_velocity

                # 从下方碰撞平台
                elif old_y >= platform.rect.bottom and self.rect.top <= platform.rect.bottom:
                    self.rect.top = platform.rect.bottom
                    self.y_velocity = -self.y_velocity
                # 从左侧碰撞平台
                elif old_x + self.rect.width <= platform.rect.left and self.rect.right >= platform.rect.left:
                    self.rect.right = platform.rect.left
                    self.dx = -self.dx
                # 从右侧碰撞平台
                elif old_x >= platform.rect.right and self.rect.left <= platform.rect.right:
                    self.rect.left = platform.rect.right
                    self.dx = -self.dx

        # 边界碰撞
        if self.rect.left < 0:
            self.rect.left = 0
            self.dx = -self.dx * 1
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
            self.dx = -self.dx * 1
        if self.rect.top < 0:
            self.rect.top = 0
            self.y_velocity = -self.y_velocity * 1

        # 如果手雷弹跳次数过多或碰到地面，立即爆炸
        if pygame.key.get_pressed()[pygame.K_s] or self.rect.y > SCREEN_HEIGHT - 70:
            self.explode()
            return



    def explode(self):
        explosion = Explosion(self.rect.centerx, self.rect.centery, self.radius, self.damage)
        all_sprites.add(explosion)
        explosions.add(explosion)
        self.kill()

class Explosion(pygame.sprite.Sprite):
    def __init__(self, x, y, radius, damage):
        super().__init__()
        self.radius = radius
        self.damage = damage
        self.image = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(self.image, (255, 165, 0, 128), (radius, radius), radius)
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.timer = 20

    def update(self, *args):
        self.timer -= 1 * dt 
        if self.timer <= 0:
            self.kill()

        if self.timer == 14:
            # 对敌人造成伤害
            for enemy in all_sprites:
                dist = math.sqrt((self.rect.centerx - enemy.rect.centerx) ** 2 +
                                (self.rect.centery - enemy.rect.centery) ** 2)
                if dist < self.radius and hasattr(enemy, "health"):
                    enemy.health -= self.damage
                    if enemy.health <= 0:
                        enemy.kill()
                        

class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, enemy_type="NORMAL", color="gray"):
        super().__init__()
        self.world_color = color
        self.enemy_type = enemy_type
        self.shield = 0
        self._health = 0
        if enemy_type == "NORMAL":
            self.speed = 2
            self.health = 60
            self.color = RED
            self.attack_damage = 5 * game_state.enemy_damage_multiplier
            self.attack_cooldown_max = 60  # 近战攻击冷却
            self.shoot_cooldown_max = 0    # 不能射击

        elif enemy_type == "FAST":
            self.speed = 5.5
            self.health = 15
            self.color = ORANGE
            self.attack_damage = 3 * game_state.enemy_damage_multiplier
            self.attack_cooldown_max = 40
            self.shoot_cooldown_max = 0
            self.shield = 2

        elif enemy_type == "TANK":
            self.speed = 1.2
            self.health = 100
            self.color = BROWN
            self.attack_damage = 10 * game_state.enemy_damage_multiplier
            self.attack_cooldown_max = 80
            self.shoot_cooldown_max = 0

        # 新增：射手敌人（会发射子弹）
        elif enemy_type == "SHOOTER":
            self.speed = 1.8
            self.health = 40
            self.color = DARK_GREEN
            self.attack_damage = 8 * game_state.enemy_damage_multiplier
            self.attack_cooldown_max = 60  # 近战攻击冷却较长
            self.shoot_cooldown_max = 90    # 射击冷却
            self.shoot_range = 500          # 射击范围
            self.bullet_type = "NORMAL"     # 子弹类型

        # 新增：高攻敌人（狙击手）
        elif enemy_type == "SNIPER":
            self.speed = 1.0
            self.health = 60
            self.color = DARK_BLUE
            self.attack_damage = 25 * game_state.enemy_damage_multiplier  # 高近战伤害
            self.attack_cooldown_max = 120
            self.shoot_cooldown_max = 400   # 射击冷却较长
            self.shoot_range = 400          # 超远射程
            self.bullet_type = "SNIPER"     # 高伤害子弹

        # 新增：特殊敌人（吸血鬼）
        elif enemy_type == "LEECH":
            self.speed = 1.0
            self.health = 80
            self.color = DARK_RED
            self.attack_damage = 8 * game_state.enemy_damage_multiplier
            self.attack_cooldown_max = 60
            self.shoot_cooldown_max = 0

        elif enemy_type == "HACKER":
            self.speed = 3.0
            self.health = 80
            self.color = (80, 120, 200)
            self.attack_damage = 8 * game_state.enemy_damage_multiplier
            self.attack_cooldown_max = 60
            self.shoot_cooldown_max = 0
            self.range = 300
            self.shield = 1

        self.attack_cooldown = 0
        self.shoot_cooldown = 0 if self.shoot_cooldown_max > 0 else 0
        self.attack_damage = round(self.attack_damage)
        self.image = pygame.Surface((30, 50), pygame.SRCALPHA)
        self._health = self.health
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.max_health = self.health

    @property
    def health(self):
        return self._health

    @health.deleter
    def health(self):
        del self._health

    @health.setter
    def health(self, value):
        # 简单规则：如果新值比旧值小，就是受到伤害
        if value <= self._health:
            # 应用你的伤害系数（比如0.5）
            damage = self._health - value
            actual_damage = damage - self.shield * 0.3 * damage
            self._health = self._health - actual_damage
        else:
            # 治疗或直接设置
            self._health = value

    def update(self, *args):
        target = self.get_target()
        # 计算到玩家的距离
        self.current_speed = self.speed
        pygame.draw.rect(self.image, (0, 0, 0, 0), [0, 5, 30, 15])
        pygame.draw.rect(self.image, (*self.color, 255 if self.world_color == worldsystem.color or self.world_color == "gray"else 128), [0, 20, 30, 50],)
        pygame.draw.rect(self.image, RED, [0, 0, 30, 5])
        pygame.draw.rect(self.image, GREEN, [0, 0, 30*self.health//self.max_health, 5])
        if self.enemy_type in ["SHOOTER", "SNIPER"]:
            # 添加一个眼睛标记
            eye_color = WHITE if self.enemy_type == "SHOOTER" else YELLOW
            pygame.draw.circle(self.image, eye_color, (10, 30), 4)
            pygame.draw.circle(self.image, BLACK, (10, 30), 2)
        if hasattr(self, "on_fire") and self.on_fire and self.fire_time > 0:
            self.health -= 0.5 / (1 - 0.3 * self.shield)
            self.fire_time -= 1 * dt 
            pygame.draw.rect(self.image, (255, 50, 0), [0, 20, 30, 50])
            if self.health < 0:
                self.kill()

        if hasattr(self, "on_cold") and self.on_cold and self.cold_time > 0:
            self.current_speed = self.speed * 0.7
            self.cold_time -= 1 * dt 
            pygame.draw.rect(self.image, (0, 255, 255), [0, 20, 30, 50])

        dx = target.rect.centerx - self.rect.centerx
        dy = target.rect.centery - self.rect.centery
        distance = max(1, math.sqrt(dx * dx + dy * dy))

        # 如果敌人是射手或狙击手，在射程内则保持边动边射击
        if self.enemy_type in ["SHOOTER", "SNIPER"] and distance < self.shoot_range:

            # 射击逻辑
            if self.shoot_cooldown == 0:
                self.shoot_at_player()
                self.shoot_cooldown = self.shoot_cooldown_max



        # 普通移动（追踪玩家）
        self.rect.x += (dx / distance) * self.current_speed * dt 
        self.rect.y += (dy / distance) * self.current_speed * dt 

        # 攻击冷却更新
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1

        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

        # 近战攻击检测
        if pygame.sprite.collide_rect(self, player) and self.attack_cooldown == 0:
            if self.enemy_type == "LEECH":
                player.max_health -= self.attack_damage
                player.health = min(player.max_health, player.health)
            else:
                player.health -= self.attack_damage - self.attack_damage * 0.3 * self.shield
            self.kill()
            
    def get_target(self):
        if self.enemy_type == "HACKER":
            for tower in towers:
                dist = math.sqrt((self.rect.centerx - tower.rect.centerx) ** 2 +
                                (self.rect.centery - tower.rect.centery) ** 2)
                if dist < self.range:
                    tower.use_catch = False

            return player
        else:
            return player
        
    def shoot_at_player(self):
        """向玩家发射子弹"""
        if self.enemy_type in ["SHOOTER", "SNIPER"]:
            bullet = EnemyBullet(
                self.rect.centerx,
                self.rect.centery,
                player.rect.centerx,
                player.rect.centery,
                self.bullet_type
            )
            all_sprites.add(bullet)
            enemy_bullets.add(bullet)

    def kill(self):
        player.money += 25 * game_state.buff_multiplier
        super().kill()


class EnemyBullet(pygame.sprite.Sprite):
    def __init__(self, x, y, target_x, target_y, bullet_type="NORMAL"):
        super().__init__()
        self.bullet_type = bullet_type

        if bullet_type == "NORMAL":
            self.damage = 15 * game_state.enemy_damage_multiplier
            self.speed = 5
            self.color = RED
            self.size = 8
        elif bullet_type == "SNIPER":
            self.damage = 25 * game_state.enemy_damage_multiplier
            self.speed = 7
            self.color = CYAN
            self.size = 6

        self.image = pygame.Surface((self.size, self.size))
        self.image.fill(self.color)
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)

        # 计算射击方向（面向玩家）
        dx = target_x - x
        dy = target_y - y
        distance = max(1, math.sqrt(dx * dx + dy * dy))
        self.dx = dx / distance
        self.dy = dy / distance
        
    def shoot_at_player(self):
        """向玩家发射子弹"""
        bullet = EnemyBullet(
            self.rect.centerx,
            self.rect.centery,
            player.rect.centerx,
            player.rect.centery,
            "NORMAL"
            )
        bullet.dx, bullet.dy = self.dx, self.dy
        all_sprites.add(bullet)
        enemy_bullets.add(bullet)
    def update(self, *args):
        self.rect.x += self.dx * self.speed * dt 
        self.rect.y += self.dy * self.speed * dt 

        # 边界检查
        if (self.rect.right < 0 or self.rect.left > SCREEN_WIDTH or
            self.rect.bottom < 0 or self.rect.top > SCREEN_HEIGHT):
            self.kill()

        # 检查是否击中玩家
        for i in pygame.sprite.spritecollide(self, towers, False):
            if i.tower_type == "SHIELD" and self.bullet_type == "NORMAL":
                self.kill()
            else:
                self.shoot_at_player()
                self.kill()
                
        if pygame.sprite.collide_rect(self, player):
            player.health -= self.damage
            self.kill()

class HideThing:
    def __init__(self, event, do):
        self.event = event
        self.do = do
    def update(self):
        if self.event():
            self.do()

class SurvivalSpawner:
    def __init__(self):
        self.wave = 1
        self.spawned_count = 0
        self.spawn_timer = 0
        self.spawn_interval = 60  # 1秒

    def update(self):
        self.spawn_timer += 1 * dt 

        if (self.spawn_timer >= self.spawn_interval and
            self.spawned_count < 5):

            # 简单生成逻辑
            enemy_type = self.get_enemy_type_for_wave()
            enemy = Enemy(
                random.choice([-50, SCREEN_WIDTH + 50]),  # 从两侧生成
                random.randint(100, SCREEN_HEIGHT - 100),
                enemy_type
            )
            enemies.add(enemy)
            all_sprites.add(enemy)

            self.spawned_count += 1
            self.spawn_timer = 0

        # 检查波次结束
        if self.spawned_count >= 5 and len(enemies) < 3:
            self.next_wave()

    def get_enemy_type_for_wave(self):
        if self.wave <= 3:
            return "NORMAL"
        elif self.wave <= 6:
            return random.choice(["NORMAL", "FAST"])
        elif self.wave <= 9:
            return random.choice(["NORMAL", "FAST", "TANK"])
        elif self.wave <= 15:
            types = ["NORMAL", "FAST", "TANK", "SHOOTER", "LEECH"]
            weights = [0.3, 0.3, 0.2, 0.15, 0.05]
            return random.choices(types, weights)[0]
        elif self.wave <= 35:
            types = ["NORMAL", "FAST", "TANK", "SHOOTER", "SNIPER", "LEECH"]
            weights = [0.1, 0.2, 0.3, 0.2, 0.1, 0.1]
            return random.choices(types, weights)[0]
        elif self.wave <= 55:
            types = ["FAST", "TANK", "SHOOTER", "SNIPER", "LEECH"]
            weights = [0.2, 0.3, 0.2, 0.2, 0.1]
            return random.choices(types, weights)[0]
        elif self.wave <= 60:
            types = ["FAST", "TANK", "SHOOTER", "SNIPER", "LEECH"]
            weights = [0.1, 0.1, 0.2, 0.4, 0.2]
            return random.choices(types, weights)[0]
        elif self.wave <= 70:
            types = ["FAST", "HACKER", "SNIPER", "LEECH"]
            weights = [0.1, 0.3, 0.4, 0.2]
            return random.choices(types, weights)[0]
        else:
            types = ["HACKER", "SNIPER", "LEECH"]
            weights = [0.3, 0.5, 0.2]
            return random.choices(types, weights)[0]
    def next_wave(self):
        self.wave += 1
        self.spawned_count = 0
        self.spawn_interval = max(1, 60 / self.wave)

class WorldSystem:
    def __init__(self):
        self.worlds = ["red", "blue"]
        self.current_world = "red"
        self.color = self.current_world
    def switch_world(self):
        current_index = self.worlds.index(self.current_world)
        next_index = (current_index + 1) % len(self.worlds)
        self.current_world = self.worlds[next_index]
        self.color = self.current_world

class WORLDMAP(SurvivalSpawner):
    def __init__(self, enemys=True):
        super().__init__()
        self.platforms = []
        self.tower_spots = []
        self.enemys = enemys
        self.runner = 0
        
    def move_x(self, step):
        global tower_spots
        tower_spots = [(x + step, y) for (x, y) in tower_spots]
        for sprite in all_sprites:
            if type(sprite) is Player:
                pass
            else:
                sprite.rect.x += step
        self.runner += step
        if hasattr(game_state, "runner"):
            game_state.runner = abs(self.runner)

                
    def generate_non_overlap_platform(self, max_attempts=20):
        """生成不重叠的平台"""
        for attempt in range(max_attempts):
            # 随机位置和大小
            x = random.randint(-100, SCREEN_WIDTH + 100)
            y = random.randint(100, SCREEN_HEIGHT - 100)
            width = random.randint(120, 200)
            height = 20
            
            # 创建临时rect检查碰撞
            new_rect = pygame.Rect(x, y, width, height)
            
            # 检查与现有平台是否重叠（留一些间距）
            overlaps = False
            for existing in self.platforms:
                # 扩大检查范围，留出至少30像素的间距
                expanded_rect = existing.rect.inflate(120, 120)
                if new_rect.colliderect(expanded_rect):
                    overlaps = True
                    break
            
            # 如果不重叠，生成平台
            if not overlaps:
                return Platform(x, y, width, height, "NORMAL", random.choice(["red", "blue"]))
            
    def move_y(self, step):
        self.tower_spots = [(x, y + step) for (x, y) in self.tower_spots]
        for sprite in all_sprites:
            if type(sprite) is Player:
                pass
            else:
                sprite.rect.y += step
    def update(self):
        if self.enemys:
            self.spawn_timer += 1 * dt 

            if (self.spawn_timer >= self.spawn_interval):
                if random.random() < 0.5:
                    pass
                else:
                    # 简单生成逻辑
                    enemy_type = self.get_enemy_type_for_wave()
                    enemy = Enemy(
                        random.choice([-50, SCREEN_WIDTH + 50]),  # 从两侧生成
                        random.randint(100, SCREEN_HEIGHT - 100),
                        enemy_type
                    )
                    enemies.add(enemy)
                    all_sprites.add(enemy)

                self.spawned_count += 1
                self.spawn_timer = 0

            # 检查波次结束
            if self.spawned_count >= 5 and len(enemies) < 3:
                self.next_wave()
                
        if len([i for i in self.platforms if self.is_in_screen(i.rect)]) < 10:
            platform = self.generate_non_overlap_platform()
            if not platform:
                return
            platforms.add(platform)
            self.platforms.append(platform)
            all_sprites.add(platform)
        

    def is_in_screen(self, rect):
        return -100 < rect[0] < SCREEN_WIDTH + 100 and -100 < rect[1] < SCREEN_HEIGHT + 100

    def draw(self, surface):
        for i in all_sprites:
            if is_in_screen(i.rect):
                surface.blit(i)
    
class DefenseTower(pygame.sprite.Sprite):
    def __init__(self, x, y, tower_type="BASIC"):
        super().__init__()
        self.tower_type = tower_type
        if tower_type == "BASIC":
            self.range = 150
            self.damage = 20
            self.cooldown_time = 20
            self.color = GREEN
            self.cost = 50
            self.health = 60
        elif tower_type == "RAPID":
            self.range = 200
            self.damage = 3
            self.cooldown_time = 20
            self.color = CYAN
            self.cost = 200
            self.health = 65

        elif tower_type == "SNIPER":
            self.range = 300
            self.damage = 35
            self.cooldown_time = 35
            self.color = PINK
            self.cost = 300
            self.health = 70

        elif tower_type == "TRACKER":
            self.range = 250
            self.damage = 10
            self.cooldown_time = 20
            self.color = PURPLE
            self.cost = 350
            self.health = 60

        elif tower_type == "COLD":
            self.range = 380
            self.damage = 2
            self.cooldown_time = 30
            self.color = (0, 190, 255)
            self.cost = 500
            self.slow_amount = 0.5
            self.slow_duration = 120
            self.health = 30

        elif tower_type == "HEAL":  # 新增治疗塔
            self.range = 0  # 治疗塔不需要范围
            self.heal_amount = 5  # 每秒治疗量
            self.cooldown_time = 60  # 每秒触发一次
            self.color = (0, 255, 100)  # 亮绿色
            self.cost = 350
            self.pulse_timer = 0
            self.damage = 0
            self.health = 50

        elif tower_type == "SHIELD":
            self.range = 150
            self.cooldown_time = 35
            self.damage = 10
            self.color = (0, 191, 255)  # 橙色
            self.cost = 450
            self.health = 1000

        elif tower_type == "FIRE":
            self.range = 200
            self.cooldown_time = 40
            self.damage = 10
            self.color = (255, 100, 50)
            self.cost = 500
            self.health = 30

        elif tower_type == "BUFF":
            self.range = 300
            self.color = DARK_BLUE
            self.cost = 450
            self.cooldown_time = 0
            self.damage = 0
            self.health = 30
            
        self.max_health = self.health
        self.shoot_cooldown = 0
        self.use_catch = True
        self.image = pygame.Surface((40, 80), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y - 20

    def update(self, *args):
        self.image.fill((0,0,0,0))
        pygame.draw.rect(self.image, self.color, [0, 20, 40, 60])
        pygame.draw.rect(self.image, RED, [0, 0, 40, 5])
        pygame.draw.rect(self.image, GREEN, [0, 0, 40*self.health//self.max_health, 5])
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1 * dt 

        if self.tower_type == "HEAL":
            # 治疗塔：不需要检测敌人，直接治疗玩家
            if self.shoot_cooldown == 0:
                self.heal_player()
                self.shoot_cooldown = self.cooldown_time

            # 视觉效果：脉动效果
            self.pulse_timer += 1 * dt 
            if self.pulse_timer % 10 == 0:
                pygame.draw.rect(self.image, self.color, [0, 20, 40, 60])
            elif self.pulse_timer % 10 == 5:
                # 闪烁效果
                bright_color = tuple(min(c + 50, 255) for c in self.color)
                pygame.draw.rect(self.image, bright_color, [0, 20, 40, 60])
        elif self.tower_type == "SHIELD":
            pass

        elif self.tower_type == "BUFF":

            min_dist = float('inf')
            for tower in towers:
                dist = math.sqrt((self.rect.centerx - tower.rect.centerx) ** 2 +
                                (self.rect.centery - tower.rect.centery) ** 2)
                if dist < self.range and not tower is self:
                    if hasattr(tower, 'original_damage'):
                        tower.damage = tower.original_damage * 2

                    else:
                        tower.original_damage = tower.damage
                        tower.damage = tower.damage * 2

        elif self.shoot_cooldown == 0:  # 其他攻击塔的逻辑
            target = None
            min_dist = float('inf')
            for enemy in enemies:
                dist = math.sqrt((self.rect.centerx - enemy.rect.centerx) ** 2 +
                                (self.rect.centery - enemy.rect.centery) ** 2)
                if dist < self.range and dist < min_dist:
                    target = enemy
                    min_dist = dist

            if target:
                self.shoot(target)
                self.shoot_cooldown = self.cooldown_time
        if self.health <= 0:
            self.kill()
    def heal_player(self):
        """治疗玩家"""
        if player.health < player.max_health:
            player.health = min(player.health + self.heal_amount, player.max_health)


    def shoot(self, target):
        dx = target.rect.centerx - self.rect.centerx
        dy = target.rect.centery - self.rect.centery
        distance = max(1, math.sqrt(dx * dx + dy * dy))
        dx, dy = dx / distance, dy / distance
        tower_bullet = TowerBullet(self.rect.centerx, self.rect.centery, dx, dy, self.tower_type, self.damage, True if self.tower_type == "TRACKER" else self.use_catch)
        if self.tower_type == "RAPID":
            count = random.randint(3, 8)
            damage = self.damage / count * 2
            for i in range(count):
                angle_offset = i * 10
                start_x, start_y = self.rect.center
                dx = target.rect.x - start_x
                dy = target.rect.y - start_y
                distance = max(1, math.sqrt(dx * dx + dy * dy))
                
                angle = math.atan2(dy, dx) + angle_offset
                dx = math.cos(angle)
                dy = math.sin(angle)
                bullet = TowerBullet(start_x, start_y, dx, dy, self.tower_type, damage, self.use_catch)
                all_sprites.add(bullet)
                tower_bullets.add(bullet)
        all_sprites.add(tower_bullet)
        tower_bullets.add(tower_bullet)



class TowerBullet(pygame.sprite.Sprite):
    def __init__(self, x, y, dx, dy, tower_type, damage, use_catch):
        super().__init__()
        self.damage = damage
        self.tower_type = tower_type
        if tower_type == "BASIC":
            self.color = GREEN
        elif tower_type == "TRACKER":
            self.color = PURPLE

        elif tower_type == "RAPID":
            self.color = CYAN

        elif tower_type == "SNIPER":
            self.color = PINK

        elif self.tower_type == "SHIELD":
            self.color = (138, 43, 226)

        elif self.tower_type == "FIRE":
            self.color = (255, 100, 50)

        elif self.tower_type == "COLD":
            self.color = (0, 190, 255)

        self.speed = 7
        self.dx = dx
        self.dy = dy
        distance = max(1, math.sqrt(dx * dx + dy * dy))
        self.direction_x = dx / distance
        self.direction_y = dy / distance
        self.turn_speed = 0.1 if use_catch else -0.1
        self.target = False
        self.image = pygame.Surface((6, 6))
        self.image.fill(self.color)
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
    def update(self, *args):
        if not self.target or not self.target.alive():
            self.find_nearest_enemy()

        else:
            target_x, target_y = self.target.rect.center
            dx = target_x - self.rect.centerx
            dy = target_y - self.rect.centery
            distance = max(1, math.sqrt(dx * dx + dy * dy))

            # 计算目标方向
            target_dir_x = dx / distance
            target_dir_y = dy / distance
            self.dx, self.dy = target_dir_x, target_dir_y


            # 逐渐转向目标方向
            self.direction_x += (target_dir_x - self.direction_x) * self.turn_speed
            self.direction_y += (target_dir_y - self.direction_y) * self.turn_speed

            # 标准化方向向量
            norm = max(1, math.sqrt(self.direction_x**2 + self.direction_y**2))
            self.direction_x /= norm
            self.direction_y /= norm

            self.dx = self.direction_x
            self.dy = self.direction_y
        self.rect.x += self.dx * self.speed * dt 
        self.rect.y += self.dy * self.speed * dt 

        if (self.rect.right < 0 or self.rect.left > SCREEN_WIDTH or
            self.rect.bottom < 0 or self.rect.top > SCREEN_HEIGHT):
            self.kill()

    def find_nearest_enemy(self):
        """寻找最近的敌人"""
        min_distance = float('inf')
        nearest_enemy = None

        for enemy in enemies:
            if enemy.image.get_alpha() == 128:
                continue
            
            dx = enemy.rect.centerx - self.rect.centerx
            dy = enemy.rect.centery - self.rect.centery
            distance = math.sqrt(dx * dx + dy * dy)

            if distance < min_distance:  # 追踪范围
                min_distance = distance
                nearest_enemy = enemy

        self.target = nearest_enemy


    def apply(self, enemy):
        if self.tower_type == "FIRE":
            enemy.on_fire = True
            enemy.fire_time = 180

        elif self.tower_type == "COLD":
            enemy.on_cold = True
            enemy.cold_time = 180
            
        elif self.tower_type == "SNIPER":
            enemy.shield = 0
            
        elif self.tower_type == "RAPID":
            enemy.rect.x -= self.dx * 10
            enemy.rect.y -= self.dy * 10


# 塔类型定义
TOWER_TYPES = {
    "BASIC": {"name": "Basic Tower", "cost": 50, "color": GREEN, "description": "标准攻击塔"},
    "RAPID": {"name": "Rapid Tower", "cost": 200, "color": CYAN, "description": "快速射击，低伤害"},
    "SNIPER": {"name": "Sniper Tower", "cost": 300, "color": PINK, "description": "远程高伤害(可破甲)"},
    "TRACKER": {"name": "Tracker Tower", "cost": 250, "color": PURPLE, "description": "保证追踪"},
    "HEAL": {"name": "Heal Tower", "cost": 350, "color": (0, 255, 100), "description": "每秒治疗玩家5点"},
    "SHIELD":{"name": "Shield Tower", "cost": 450, "color": (0, 191, 255), "description": "玩家在一定范围内不受伤害"},
    "FIRE": {"name": "Fire Bullet Tower", "cost": 500, "color": (255, 100, 50), "description": "子弹持续攻击"},
    "COLD": {"name": "Cold Bullet Tower", "cost": 500, "color": (0, 255, 190), "description": "子弹减速"},
    "BUFF": {"name": "Buff for Other Tower", "cost": 600, "color": DARK_BLUE, "description": "给别的塔加攻击"}
}

class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, width, height, platform_type="NORMAL", color="gray"):
        super().__init__()
        self.platform_type = platform_type
        self.image = pygame.Surface((width, height), pygame.SRCALPHA)
        self.color = color
        if platform_type == "NORMAL":
            self.image.fill(self.color)
        elif platform_type == "MOVING":
            self.image.fill(self.color)
            self.move_speed = 2
            self.move_range = 100
            self.start_x = x
            self.direction = 1

        self.color = color
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

    def update(self, *args):
        if self.platform_type == "MOVING":
            self.rect.x += self.move_speed * self.direction * dt 
            if self.rect.x > self.start_x + self.move_range or self.rect.x < self.start_x:
                self.direction *= -1
        if self.color != worldsystem.color:
            self.image.set_alpha(128)
        else:
            self.image.set_alpha(255)

class MonsterTower(pygame.sprite.Sprite):
    def __init__(self, x, y, level=1):
        super().__init__()
        self.level = level
        # 根据难度调整怪物塔血量
        difficulty_multiplier = 1.0
        if game_state.difficulty == "EASY":
            difficulty_multiplier = 0.7
        elif game_state.difficulty == "HARD":
            difficulty_multiplier = 1.3
        self.max_health = (200 + (level - 1) * 30) * difficulty_multiplier
        self.health = (200 + (level - 1) * 30) * difficulty_multiplier
        self.spawn_cooldown = 0
        self.spawn_time = round(max(60, 180 - (level - 1) * 21 / game_state.enemy_damage_multiplier))

        self.image = pygame.Surface((50, 90), pygame.SRCALPHA)
        pygame.draw.rect(self.image, PURPLE, [0, 20, 50, 70])
        pygame.draw.rect(self.image, (0, 0, 0, 0), [0, 5, 50, 15])
        self.rect = self.image.get_rect()
        self.rect.x = x - 20
        self.rect.y = y - 20

    def update(self, *args):
        if self.spawn_cooldown == 0:
            # 根据关卡生成不同类型的敌人
            rand = random.random()
            if self.level >= 7 and rand < 0.2:
                enemy_type = "HACKER"
            if self.level >= 6 and rand < 0.05:
                enemy_type = "LEECH"
            elif self.level >= 5 and rand < 0.1:  # 6关出现狙击手
                enemy_type = "SNIPER"
            elif self.level >= 4 and rand < 0.2:  # 5关出现射手
                enemy_type = "SHOOTER"
            elif self.level >= 3 and rand < 0.25:  # 4关出现坦克
                enemy_type = "TANK"
            elif self.level >= 2 and rand < 0.35:  # 3关出现快速敌人
                enemy_type = "FAST"
            else:
                enemy_type = "NORMAL"

            enemy = Enemy(self.rect.x, self.rect.centery - 15, enemy_type, random.choice(["gray", "blue", "red"]))
            enemies.add(enemy)
            all_sprites.add(enemy)
            self.spawn_cooldown = self.spawn_time
        else:
            self.spawn_cooldown -= 1 * dt 
        pygame.draw.rect(self.image, RED, [0, 0, 50, 5])
        pygame.draw.rect(self.image, GREEN, [0, 0, 50*self.health//self.max_health, 5])
    def kill(self):
        player.money += 100 * game_state.buff_multiplier
        super().kill()
        
class Goal(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((60, 100))
        self.image.fill((0, 255, 0))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

    def update(self, *args):
        pass


# ============================================
# 界面绘制函数
# ============================================

def draw_main_menu():
    screen.fill(DARK_BLUE)

    # 标题
    title_text = title_font.render("枪火平台", True, (255, 50, 50))  # 火焰红
    subtitle_text = font.render("Gunfire Platform", True, (255, 200, 0))
    screen.blit(title_text, (SCREEN_WIDTH//2 - title_text.get_width()//2, 100))
    screen.blit(subtitle_text, (SCREEN_WIDTH//2 - subtitle_text.get_width()//2, 180))

    # 绘制一些装饰性的塔
    pygame.draw.rect(screen, GREEN, (200, 250, 40, 60))
    pygame.draw.rect(screen, CYAN, (400, 250, 40, 60))
    pygame.draw.rect(screen, PINK, (600, 250, 40, 60))
    pygame.draw.rect(screen, BLUE, (800, 250, 40, 60))

    # 版本信息

def draw_difficulty_selection():
    screen.fill(DARK_BLUE)

    title_text = title_font.render("选择难度", True, GOLD)
    screen.blit(title_text, (SCREEN_WIDTH//2 - title_text.get_width()//2, 100))

    # 难度说明
    difficulties = [
        "简单模式：",
        "  • 初始生命值：150",
        "  • 初始金钱：300",
        "  • 敌人伤害：70%",
        "  • 推荐给新手玩家",
        "",
        "普通模式：",
        "  • 初始生命值：100",
        "  • 初始金钱：200",
        "  • 敌人伤害：100%",
        "  • 标准游戏体验",
        "",
        "困难模式：",
        "  • 初始生命值：80",
        "  • 初始金钱：150",
        "  • 敌人伤害：130%",
        "  • 挑战极限的玩家"
    ]

    for i, line in enumerate(difficulties):
        color = GREEN if "简单" in line else YELLOW if "普通" in line else RED if "困难" in line else WHITE
        text = small_font.render(line, True, color)
        screen.blit(text, (SCREEN_WIDTH//2 - 400, 100 + i * 25))

def draw_tower_menu(spot_x, spot_y):
    menu_width = 200
    menu_height = 580
    menu_x = spot_x
    menu_y = spot_y

    if menu_x + menu_width > SCREEN_WIDTH:
        menu_x = SCREEN_WIDTH - menu_width
    if menu_y < menu_height:
        menu_y = menu_height + 30
    if menu_y + menu_height > SCREEN_HEIGHT:
        menu_y = SCREEN_HEIGHT - menu_height - 30

    menu_bg = pygame.Surface((menu_width, menu_height), pygame.SRCALPHA)
    menu_bg.fill((50, 50, 50, 230))
    screen.blit(menu_bg, (menu_x, menu_y))

    pygame.draw.rect(screen, WHITE, (menu_x, menu_y, menu_width, menu_height), 2)

    title_text = small_font.render("选择防御塔", True, WHITE)
    screen.blit(title_text, (menu_x + 10, menu_y + 10))

    button_height = 60
    for i, (tower_id, tower_info) in enumerate(TOWER_TYPES.items()):
        button_y = menu_y + 40 + i * button_height
        button_rect = pygame.Rect(menu_x + 10, button_y, menu_width - 20, button_height - 10)

        can_afford = player.money >= tower_info["cost"]
        button_color = tower_info["color"] if can_afford else GRAY

        pygame.draw.rect(screen, button_color, button_rect)
        pygame.draw.rect(screen, WHITE, button_rect, 2)

        name_text = small_font.render(tower_info["name"], True, BLACK if can_afford else WHITE)
        cost_text = small_font.render(f"￥{tower_info['cost']}", True, BLACK if can_afford else WHITE)
        desc_text = small_font.render(tower_info["description"], True, BLACK if can_afford else WHITE)

        screen.blit(name_text, (button_rect.x + 5, button_rect.y + 5))
        screen.blit(cost_text, (button_rect.x + 5, button_rect.y + 20))
        screen.blit(desc_text, (button_rect.x + 5, button_rect.y + 35))

        tower_buttons[tower_id] = button_rect

def draw_pause_menu():
    """绘制暂停菜单"""
    # 半透明黑色覆盖层
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))  # 180/255透明度
    screen.blit(overlay, (0, 0))

    # 暂停标题
    pause_title = title_font.render("游戏暂停", True, GOLD)
    screen.blit(pause_title, (SCREEN_WIDTH//2 - pause_title.get_width()//2, 100))

    # 当前关卡和状态信息
    level_info = font.render(f"当前关卡: {game_state.current_level}", True, WHITE)
    screen.blit(level_info, (SCREEN_WIDTH//2 - level_info.get_width()//2, 170))

    # 玩家信息
    if player:
        health_info = font.render(f"生命值: {player.health}/{player.max_health}", True, WHITE)
        money_info = font.render(f"金钱: {player.money}", True, WHITE)
        screen.blit(health_info, (SCREEN_WIDTH//2 - health_info.get_width()//2, 200))
        screen.blit(money_info, (SCREEN_WIDTH//2 - money_info.get_width()//2, 230))



# ============================================
# 初始化
# ============================================

all_sprites = pygame.sprite.Group()
platforms = pygame.sprite.Group()
enemies = pygame.sprite.Group()
bullets = pygame.sprite.Group()
tower_bullets = pygame.sprite.Group()
towers = pygame.sprite.Group()
monster_towers = pygame.sprite.Group()
grenades = pygame.sprite.Group()
explosions = pygame.sprite.Group()
enemy_bullets = pygame.sprite.Group()
particles = pygame.sprite.Group()
worldsystem = WorldSystem()
# 按钮和菜单
tower_buttons = {}
main_menu_buttons = []
difficulty_buttons = []
help_text = None
# 创建按钮
def create_buttons():
    global main_menu_buttons, difficulty_buttons

    # 主菜单按钮
    button_width, button_height = 320, 60
    center_x = SCREEN_WIDTH // 2 - button_width // 2

    main_menu_buttons = [
        Button(center_x, 300, button_width, button_height, "开始游戏", GREEN, LIGHT_BLUE),
        Button(center_x, 380, button_width, button_height, "成就", BLUE, LIGHT_BLUE),
        Button(center_x, 460, button_width, button_height, "退出游戏", RED, LIGHT_BLUE)
    ]

    # 难度选择按钮
    difficulty_buttons = [
        Button(center_x, 100, button_width, button_height, "简单模式", GREEN, LIGHT_BLUE),
        Button(center_x, 180, button_width, button_height, "普通模式", BLUE, LIGHT_BLUE),
        Button(center_x, 260, button_width, button_height, "困难模式", RED, LIGHT_BLUE),
        Button(center_x, 340, button_width, button_height, "无限模式", YELLOW, LIGHT_BLUE),
        Button(center_x, 420, button_width, button_height, "大地图模式(公测)", PURPLE, LIGHT_BLUE),
        Button(center_x, 500, button_width, button_height, "大地图模式(跑酷)", CYAN, LIGHT_BLUE),
        Button(center_x, 580, button_width, button_height, "返回主菜单", GRAY, LIGHT_BLUE)
    ]


# ============================================
# 关卡设计 (使用之前的6个关卡)
# ============================================


def create_level(level_num):
    # 清空所有精灵组
    all_sprites.empty()
    platforms.empty()
    enemies.empty()
    bullets.empty()
    tower_bullets.empty()
    towers.empty()
    monster_towers.empty()
    grenades.empty()
    explosions.empty()

    # 重新创建玩家
    global player, help_text
    if level_num == 1:
        player.rect.center = (100, 300)
        player.health = player.max_health
        player.money = game_state.player_start_money
    else:
        player.rect.center = (100, 300)


    all_sprites.add(player)

    # 创建地面
    ground = Platform(0, SCREEN_HEIGHT - 40, SCREEN_WIDTH, 40, "NORMAL")
    platforms.add(ground)
    all_sprites.add(ground)
    if level_num == 0:
        help_text = TextSprite(font)
        player.rect.center = (500, 300)
        goal = Goal(-500, -140)
        tower_spots = []
        #all_sprites.add(goal)
        
    elif level_num == 1:
        platform1 = Platform(200, 450, 100, 20, "NORMAL", color="red")
        platform2 = Platform(400, 350, 100, 20, "NORMAL", color="blue")
        platform3 = Platform(600, 250, 100, 20, "NORMAL", color="red")

        platforms.add(platform1, platform2, platform3)
        all_sprites.add(platform1, platform2, platform3)
        tower_spots = []

        help_text = TextSprite(font, "移动到箭头（使用a/d键移动)     ↑", WHITE, (50, 660))
        all_sprites.add(help_text)

        goal = Goal(800, 100)
        all_sprites.add(goal)

    elif level_num == 2:
        platform1 = Platform(200, 450, 200, 20, "NORMAL", "red")
        platform2 = Platform(500, 350, 150, 20, "NORMAL", "red")
        platform3 = Platform(300, 250, 100, 20, "NORMAL", "blue")
        mt = MonsterTower(800, SCREEN_HEIGHT - 110, 1)
        platforms.add(platform1, platform2, platform3)
        all_sprites.add(platform1, platform2, platform3)
        tower_spots = []
        mt = MonsterTower(800, SCREEN_HEIGHT - 110, 1)
        monster_towers.add(mt)
        all_sprites.add(mt)
        goal = Goal(500, 140)
        all_sprites.add(goal)
        help_text = TextSprite(font, "按下鼠标左键发射子弹", WHITE, (50, 660))
        all_sprites.add(help_text)


    elif level_num == 3:
        # 第一关：基础教学
        platform1 = Platform(200, 450, 200, 20, "NORMAL", "red")
        platform2 = Platform(500, 350, 150, 20, "NORMAL", "red")
        platform3 = Platform(300, 250, 100, 20, "NORMAL", "blue")

        platforms.add(platform1, platform2, platform3)
        all_sprites.add(platform1, platform2, platform3)

        mt = MonsterTower(800, SCREEN_HEIGHT - 110, 1)
        monster_towers.add(mt)
        all_sprites.add(mt)

        goal = Goal(900, SCREEN_HEIGHT - 140)
        all_sprites.add(goal)

        tower_spots = [
            (400, SCREEN_HEIGHT - 100),
            (600, SCREEN_HEIGHT - 100),
            (350, 200),
        ]
        help_text = TextSprite(font, "走到这种绿色的方框旁按e键造塔↑", WHITE, (50, 660))
        all_sprites.add(help_text)


    elif level_num == 4:
        # 第二关：移动平台
        platform1 = Platform(200, 450, 150, 20, "MOVING", "red")
        platform2 = Platform(400, 400, 200, 20, "MOVING", "blue")
        platform3 = Platform(150, 300, 100, 20, "NORMAL", "red")
        platform4 = Platform(600, 300, 150, 20, "MOVING", "blue")
        platform5 = Platform(350, 200, 100, 20, "NORMAL", "red")

        platforms.add(platform1, platform2, platform3, platform4, platform5)
        all_sprites.add(platform1, platform2, platform3, platform4, platform5)

        mt1 = MonsterTower(800, SCREEN_HEIGHT - 110, 2)
        mt2 = MonsterTower(900, 300, 2)
        monster_towers.add(mt1, mt2)
        all_sprites.add(mt1, mt2)

        goal = Goal(950, SCREEN_HEIGHT - 140)
        all_sprites.add(goal)

        tower_spots = [
            (300, SCREEN_HEIGHT - 100),
            (500, SCREEN_HEIGHT - 100),
            (250, 150),
            (700, 250),
        ]

    elif level_num == 5:
        # 第三关：弹跳平台
        platform1 = Platform(200, 500, 100, 20, "NORMAL")
        platform2 = Platform(400, 450, 150, 20, "NORMAL")
        platform3 = Platform(200, 350, 100, 20, "NORMAL")
        platform4 = Platform(500, 350, 200, 20, "NORMAL")
        platform5 = Platform(300, 250, 100, 20, "NORMAL")
        platform6 = Platform(600, 200, 150, 20, "NORMAL")

        platforms.add(platform1, platform2, platform3, platform4, platform5, platform6)
        all_sprites.add(platform1, platform2, platform3, platform4, platform5, platform6)

        mt1 = MonsterTower(800, SCREEN_HEIGHT - 110, 3)
        mt2 = MonsterTower(850, 350, 3)
        mt3 = MonsterTower(900, 150, 3)
        monster_towers.add(mt1, mt2, mt3)
        all_sprites.add(mt1, mt2, mt3)

        goal = Goal(950, 100)
        all_sprites.add(goal)

        tower_spots = [
            (400, SCREEN_HEIGHT - 100),
            (600, SCREEN_HEIGHT - 100),
            (350, 200),
            (750, 300),
            (200, 100),
        ]

    elif level_num == 6:
        # 第四关：混合机关
        platform1 = Platform(200, 500, 100, 20, "MOVING")
        platform2 = Platform(400, 450, 150, 20, "NORMAL")
        platform3 = Platform(150, 350, 100, 20, "NORMAL")
        platform4 = Platform(500, 350, 200, 20, "MOVING")
        platform5 = Platform(300, 250, 100, 20, "NORMAL")
        platform6 = Platform(600, 200, 150, 20, "NORMAL")

        platforms.add(platform1, platform2, platform3, platform4, platform5, platform6)
        all_sprites.add(platform1, platform2, platform3, platform4, platform5, platform6)

        mt1 = MonsterTower(800, SCREEN_HEIGHT - 110, 4)
        mt2 = MonsterTower(700, 400, 4)
        mt3 = MonsterTower(900, 250, 4)
        mt4 = MonsterTower(850, 100, 4)
        monster_towers.add(mt1, mt2, mt3, mt4)
        all_sprites.add(mt1, mt2, mt3, mt4)

        goal = Goal(950, 50)
        all_sprites.add(goal)

        tower_spots = [
            (400, SCREEN_HEIGHT - 100),
            (600, SCREEN_HEIGHT - 100),
            (350, 200),
            (750, 300),
            (200, 100),
            (500, 500),
        ]

    elif level_num == 7:
        # 第五关：复杂迷宫
        platform1 = Platform(100, 500, 150, 20, "MOVING")
        platform2 = Platform(300, 450, 100, 20, "NORMAL")
        platform3 = Platform(500, 500, 150, 20, "MOVING")
        platform4 = Platform(200, 350, 100, 20, "NORMAL")
        platform5 = Platform(400, 350, 200, 20, "NORMAL")
        platform6 = Platform(600, 300, 100, 20, "NORMAL")
        platform7 = Platform(300, 200, 150, 20, "MOVING")
        platform8 = Platform(500, 150, 100, 20, "NORMAL")

        platforms.add(platform1, platform2, platform3, platform4, platform5, platform6, platform7, platform8)
        all_sprites.add(platform1, platform2, platform3, platform4, platform5, platform6, platform7, platform8)

        mt1 = MonsterTower(800, SCREEN_HEIGHT - 110, 5)
        mt2 = MonsterTower(900, 400, 5)
        mt3 = MonsterTower(750, 250, 5)
        mt4 = MonsterTower(850, 100, 5)
        mt5 = MonsterTower(950, 300, 5)
        monster_towers.add(mt1, mt2, mt3, mt4, mt5)
        all_sprites.add(mt1, mt2, mt3, mt4, mt5)

        goal = Goal(750, 50)
        all_sprites.add(goal)

        tower_spots = [
            (200, SCREEN_HEIGHT - 100),
            (400, SCREEN_HEIGHT - 100),
            (600, SCREEN_HEIGHT - 100),
            (250, 300),
            (450, 200),
            (700, 400),
            (300, 100),
        ]

    elif level_num == 8:
        # 第六关：最终Boss关

        platform1 = Platform(30, 250, 20, 400, "NORMAL")

        platform2 = Platform(30, 250, 400, 20, "NORMAL")

        platform3 = Platform(30, 650, 400, 20, "NORMAL")
        platform4 = Platform(430, 250, 20, 400, "NORMAL")

        platforms.add(platform1, platform2, platform3, platform4)
        all_sprites.add(platform1, platform2, platform3, platform4)

        mt1 = MonsterTower(800, SCREEN_HEIGHT - 110, 7)
        mt2 = MonsterTower(900, 400, 7)
        monster_towers.add(mt1, mt2)
        all_sprites.add(mt1, mt2)

        goal = Goal(100, 500)
        all_sprites.add(goal)

        tower_spots = []
        
    elif level_num == 666:
        all_sprites.add(TextSprite(font, "什么，你居然来到了这里!", WHITE, (50, 660)))
        tower_spots = []
        goal = Goal(100, 500)
        
    elif level_num == 999:
        # 第九百九十九关：无限模式关
        platform1 = Platform(100, 500, 120, 20, "MOVING")
        platform2 = Platform(250, 450, 100, 20, "NORMAL")
        platform3 = Platform(400, 500, 120, 20, "MOVING")
        platform4 = Platform(550, 450, 100, 20, "NORMAL")
        platform5 = Platform(700, 500, 120, 20, "MOVING")
        platform6 = Platform(150, 350, 100, 20, "NORMAL")
        platform7 = Platform(350, 350, 150, 20, "NORMAL")
        platform8 = Platform(600, 350, 100, 20, "NORMAL")
        platform9 = Platform(250, 200, 120, 20, "MOVING")
        platform10 = Platform(450, 200, 120, 20, "MOVING")
        platform11 = Platform(650, 200, 120, 20, "MOVING")

        platforms.add(platform1, platform2, platform3, platform4, platform5, platform6, platform7, platform8, platform9, platform10, platform11)
        all_sprites.add(platform1, platform2, platform3, platform4, platform5, platform6, platform7, platform8, platform9, platform10, platform11)

        goal = Goal(-750, -50)
        all_sprites.add(goal)
        help_text = TextSprite(font)
        tower_spots = [
            (200, SCREEN_HEIGHT - 100),
            (400, SCREEN_HEIGHT - 100),
            (600, SCREEN_HEIGHT - 100),
            (150, 300),
            (350, 300),
            (550, 300),
            (250, 150),
            (450, 150),
            (650, 150),
        ]
    return tower_spots, goal
# ============================================
# 定时更新函数
# ============================================


class SequenceDetector:
    def __init__(self, target_sequenve=[pygame.K_1, pygame.K_2, pygame.K_4, pygame.K_5, pygame.K_1, pygame.K_4, pygame.K_q, pygame.K_w, pygame.K_e, pygame.K_SCROLLLOCK]):
        self.target_sequence = target_sequenve
        self.current_index = 0
        self.last_key_time = 0
        self.timeout = 1000  # 2秒内要按完
        self.sequence_activated = False
        self.last = None

    def update(self):
        current_time = pygame.time.get_ticks()

        # 如果超时，重置
        if current_time - self.last_key_time > self.timeout and self.current_index > 0:
            self.current_index = 0

        # 检测按键事件

    def check_sequence(self, key):
        current_time = pygame.time.get_ticks()
        if key == self.last:
            return
        self.last = key
        # 检查是否按对了序列中的当前键
        if key == self.target_sequence[self.current_index]:
            self.current_index += 1
            self.last_key_time = current_time

            # 播放按键音效（可选）

            # 序列完成
            if self.current_index >= len(self.target_sequence):
                self.sequence_activated = True
                self.on_sequence_complete()
                self.current_index = 0
        else:
            # 按错了，重置
            self.current_index = 0

    def on_sequence_complete(self):
        # 激活特殊效果
        player.health = 500
        player.max_health = 500
        global buff_count
        buff_count = 360

# ============================================
# 初始化
# ============================================

create_buttons()

# ============================================
# 游戏主循环
# ============================================
keys = SequenceDetector()
ran = random.randint(1, 10)
hl = HideThing(lambda: game_state.current_level == 3 and player.rect.colliderect((570, 0, 30, 50)), set_weapon)
ht = HideThing(lambda: game_state.current_level == 8 and
               len(monster_towers) == 0 and
               (random.seed(ran) or
                (datetime.datetime.now().weekday() == random.randint(0, 6)))
               and not game_state.victory, change_level)
hide_level = SequenceDetector()
running = True
while running:
    clock.tick(FPS)
    mouse_pos = pygame.mouse.get_pos()
    mouse_click = False

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            mouse_click = True

        elif event.type == pygame.KEYDOWN:
            if game_state.current_screen == "ACHIEVEMENT":
                if event.key == pygame.K_ESCAPE:
                    game_state.current_screen = "MAIN_MENU"
            if game_state.current_screen in ["GAME", "SURVIVAL", "BIGMAP"]:
                keys.check_sequence(event.key)
                if event.key == pygame.K_z:
                    worldsystem.switch_world()
                if event.key == pygame.K_SPACE:
                    player.jump()
                    if help_text.text == "很好，现在按下空格键跳跃":
                        help_text.text = "看起来有些地方是半透明的，按z键看看"
                if event.key == pygame.K_e and not game_state.show_tower_menu:
                    for spot in tower_spots:
                        spot_rect = pygame.Rect(spot[0], spot[1], 40, 60)
                        if (player.rect.colliderect(spot_rect) and
                            not any(t.rect.colliderect(spot_rect) for t in towers)):
                            game_state.show_tower_menu = True
                            game_state.selected_tower_spot = spot
                            break
                elif event.key == pygame.K_ESCAPE:
                    game_state.current_screen = "MAIN_MENU"
                if event.key == pygame.K_p:
                    game_state.stop = not game_state.stop
                if event.key == pygame.K_z:
                    if game_state.show_tower_menu:
                        game_state.show_tower_menu = False
                        game_state.selected_tower_spot = None
                        tower_buttons.clear()
                if event.key == pygame.K_r and (game_state.game_over or game_state.victory):
                    game_state.current_screen = "MAIN_MENU"

            elif event.key == pygame.K_ESCAPE:
                if game_state.current_screen == "DIFFICULTY":
                    game_state.current_screen = "MAIN_MENU"



    # 界面更新和绘制
    if game_state.current_screen == "MAIN_MENU":
        draw_main_menu()
        for button in main_menu_buttons:
            button.check_hover(mouse_pos)
            button.draw(screen)
            if button.is_clicked(mouse_pos, mouse_click):
                if button.text == "开始游戏":
                    game_state.current_screen = "DIFFICULTY"
                elif button.text == "成就":
                    game_state.current_screen = "ACHIEVEMENT"
                elif button.text == "退出游戏":
                    running = False
                    
    elif game_state.current_screen == "ACHIEVEMENT":
        y = 150
        screen.fill(DARK_BLUE)
        text = title_font.render("成就界面", True, WHITE)
        screen.blit(text, (330, 50))
        for name, data in ach.achievements.items():
            color = GREEN if data['unlocked'] else RED
            text = font.render(f"{name}: {'已解锁' if data['unlocked'] else '未解锁'} ---- ({data['description']})", True, color)
            screen.blit(text, (100, y))
            y += 40
        text = font.render("按Esc退出", True, WHITE)
        screen.blit(text, (100, y))
        y += 40
        unlocked = len([data for data in ach.achievements.values() if data['unlocked']])
        pygame.draw.rect(screen, GREEN, (100, y, 200, 20), width=2)
        pygame.draw.rect(screen, GREEN, (100, y, unlocked / len(ach.achievements.keys()) * 200, 20))
        text = font.render(f"{unlocked} / {len(ach.achievements.keys())}", True, WHITE)
        screen.blit(text, (320, y))

    elif game_state.current_screen == "DIFFICULTY":
        draw_difficulty_selection()
        for button in difficulty_buttons:
            button.check_hover(mouse_pos)
            button.draw(screen)
            if button.is_clicked(mouse_pos, mouse_click):
                if button.text == "简单模式":
                    game_state.set_difficulty("EASY")
                    game_state.current_screen = "GAME"
                    game_state.game_over = False
                    game_state.victory = False
                    game_state.current_level = 1
                    player = Player()
                    tower_spots, goal = create_level(1)
                elif button.text == "普通模式":
                    game_state.set_difficulty("NORMAL")
                    game_state.current_screen = "GAME"
                    game_state.victory = False
                    game_state.game_over = False
                    player = Player()
                    game_state.current_level = 1
                    tower_spots, goal = create_level(1)
                elif button.text == "困难模式":
                    game_state.set_difficulty("HARD")
                    game_state.current_screen = "GAME"
                    game_state.victory = False
                    game_state.game_over = False
                    game_state.current_level = 1
                    player = Player()
                    tower_spots, goal = create_level(1)
                elif button.text == "无限模式":
                    game_state.set_difficulty("NORMAL")
                    game_state.current_screen = "SURVIVAL"
                    game_state.victory = False
                    game_state.game_over = False
                    game_state.current_level = 1
                    player = Player()
                    tower_spots, goal = create_level(999)
                    ssr = SurvivalSpawner()
                elif button.text == "大地图模式(公测)":
                    game_state.set_difficulty("NORMAL")
                    game_state.current_screen = "BIGMAP"
                    game_state.victory = False
                    game_state.game_over = False
                    game_state.current_level = 0
                    player = Player()
                    tower_spots, goal = create_level(0)
                    bm = WORLDMAP()
                elif button.text == "大地图模式(跑酷)":
                    game_state.set_difficulty("NORMAL")
                    game_state.current_screen = "BIGMAP"
                    game_state.victory = False
                    game_state.game_over = False
                    game_state.current_level = 0
                    game_state.runner = 0
                    player = Player()
                    tower_spots, goal = create_level(0)
                    bm = WORLDMAP(False) 
                elif button.text == "返回主菜单":
                    game_state.current_screen = "MAIN_MENU"

    elif game_state.current_screen in ["GAME", "SURVIVAL", "BIGMAP"]:
        # 游戏逻辑更新
        ach.update()
        if not game_state.game_over and not game_state.victory and not game_state.stop:
            ht.update()
            hl.update()
            player.update(platforms)
            bullets.update()
            enemies.update()
            towers.update()
            tower_bullets.update()
            monster_towers.update()
            platforms.update()
            grenades.update()
            explosions.update()
            enemy_bullets.update()
            keys.update()
            particles.update()
            # 处理敌人减速效果
            for enemy in enemies:
                if hasattr(enemy, 'slow_timer'):
                    enemy.slow_timer -= 1
                    if enemy.slow_timer <= 0 and hasattr(enemy, 'original_speed'):
                        enemy.speed = enemy.original_speed
                        delattr(enemy, 'slow_timer')
                        delattr(enemy, 'original_speed')

            # 碰撞检测
            for bullet in bullets:
                hit_enemies = pygame.sprite.spritecollide(bullet, enemies, False)
                
                for enemy in hit_enemies:
                    if enemy.enemy_type != "LEECH" or random.random() < 0.7:
                        if not (enemy.world_color == worldsystem.color or enemy.world_color == "gray") and not (bullet.weapon_type in ("PISTOL", "TRACKER")):
                            continue
                        if bullet.weapon_type == "HALFHEAL":
                            bullet.damage = max(20, enemy.health // (player.health * 2 / player.max_health))
                        enemy.health -= bullet.damage

                        # 在这里添加分裂效果！
                        if bullet.weapon_type == "SPLIT":
                            for i in range(buff_count):
                                # -30度, 0度, +30度
                                angle_offset = math.radians(-30 + max(1, i * 90/buff_count))

                                # 计算新角度（基于子弹击中方向）
                                hit_angle = math.atan2(bullet.dy, bullet.dx)
                                new_angle = hit_angle + angle_offset

                                # 从敌人身后一点位置发射（模拟穿透后分裂）
                                offset_distance = -30
                                spawn_x = enemy.rect.centerx - math.cos(hit_angle) * offset_distance
                                spawn_y = enemy.rect.centery - math.sin(hit_angle) * offset_distance

                                mini_bullet = Bullet(
                                    spawn_x,
                                    spawn_y,
                                    math.cos(new_angle),
                                    math.sin(new_angle),
                                    {"damage": 15, "color": (50, 255, 50), "size": 6},
                                    "SPLIT"
                                )
                                all_sprites.add(mini_bullet)
                                bullets.add(mini_bullet)


                        bullet.kill()

                        for i in range(1):
                            # 粒子从敌人身上随机位置生成
                            particle_x = enemy.rect.centerx + random.randint(-15, 15)
                            particle_y = enemy.rect.centery + random.randint(-15, 15)

                            # 计算从敌人向外辐射的方向（模拟冲击波）
                            # 方法1：从敌人中心向外
                            dx_to_center = particle_x - enemy.rect.centerx
                            dy_to_center = particle_y - enemy.rect.centery
                            distance = max(1, math.sqrt(dx_to_center**2 + dy_to_center**2))


                            # 加上子弹方向的推力
                            bullet_influence_dx = bullet.dx * 1  # 子弹方向的次要影响
                            bullet_influence_dy = bullet.dy * 1

                            # 组合方向
                            combined_dx = bullet_influence_dx
                            combined_dy = bullet_influence_dy

                            # 标准化
                            norm = max(1, math.sqrt(combined_dx**2 + combined_dy**2))
                            combined_dx /= norm
                            combined_dy /= norm

                            # 添加随机扰动
                            combined_dx += random.uniform(-0.2, 0.2)
                            combined_dy += random.uniform(-0.2, 0.2)

                            particle = Particle(
                                enemy.color,
                                particle_x,
                                particle_y,
                                combined_dx,
                                combined_dy,

                            )
                            all_sprites.add(particle)
                            particles.add(particle)
                    else:
                        enemy.rect.centery += 10
                    if enemy.health <= 0:
                        if bullet.weapon_type == "HEAL":
                            player.health += 5 + enemy.max_health // 10
                            player.health = min(player.max_health, player.health)
                        elif bullet.weapon_type == "SNIPER":
                            # 狙击枪：下一发子弹伤害提升
                            player.weapons["SNIPER"]["damage"] = 2*player.weapons["SNIPER"]["damage"]
                        enemy.kill()
                    else:
                        if bullet.weapon_type == "SNIPER":
                            # 狙击枪：下一发子弹伤害提升
                            player.weapons["SNIPER"]["damage"] = 55                       



                hit_monster_towers = pygame.sprite.spritecollide(bullet, monster_towers, False)
                for mt in hit_monster_towers:
                    if bullet.weapon_type == "HALFHEAL":
                        bullet.damage = max(20, mt.health // (player.health * 2 / player.max_health))
                    mt.health -= bullet.damage
                    bullet.kill()
                    if mt.health <= 0:
                        if bullet.weapon_type == "HEAL":
                            player.health += 2
                            player.health = min(player.max_health, player.health)
                        mt.kill()


            for t_bullet in tower_bullets:
                hit_enemies = pygame.sprite.spritecollide(t_bullet, enemies, False)

                for enemy in hit_enemies:
                    if enemy.enemy_type != "LEECH" or random.random() < 0.7:
                        enemy.health -= t_bullet.damage

                    t_bullet.apply(enemy)
                    if t_bullet.tower_type != "SNIPER" or random.random() < 0.7:
                        t_bullet.kill()
                    if enemy.health <= 0:
                        enemy.kill()


            for enemy in enemies:
                hit_towers = pygame.sprite.spritecollide(enemy, towers, False)
                for tower in hit_towers:

                    tower.health -= enemy.attack_damage
                    enemy.kill()
                    
            # 玩家 vs 目标点
            if pygame.sprite.collide_rect(player, goal) and len(monster_towers) == 0:
                if game_state.current_level < game_state.max_level:
                    game_state.current_level += 1
                    tower_spots, goal = create_level(game_state.current_level)
                else:
                    game_state.victory = True

            # 游戏结束检查
            if player.health <= 0:
                game_state.game_over = True

            if game_state.current_screen == "SURVIVAL":
                ssr.update()
            if game_state.current_screen == "BIGMAP":
                bm.update()
            if player.rect.colliderect((400, 600, 100, 60)) and game_state.current_level == 1 and help_text.text == "移动到箭头（使用a/d键移动)     ↑":
                help_text.text = "很好，现在按下空格键跳跃"

        # 绘制游戏
        screen.fill(BLACK)
        all_sprites.draw(screen)

        # 绘制塔基
        for spot in tower_spots:
            spot_rect = pygame.Rect(spot[0], spot[1], 40, 60)
            if (player.rect.colliderect(spot_rect) and
                not any(t.rect.colliderect(spot_rect) for t in towers) and
                not game_state.show_tower_menu):
                pygame.draw.rect(screen, YELLOW, (spot[0], spot[1], 40, 60), 3)
            else:
                pygame.draw.rect(screen, GREEN, (spot[0], spot[1], 40, 60), 2)

        # 绘制塔选择菜单
        if game_state.show_tower_menu and game_state.selected_tower_spot:
            draw_tower_menu(game_state.selected_tower_spot[0], game_state.selected_tower_spot[1])
            # 处理菜单点击
            if mouse_click:
                for tower_id, button_rect in tower_buttons.items():
                    if button_rect.collidepoint(mouse_pos):
                        tower_info = TOWER_TYPES[tower_id]
                        if player.money >= tower_info["cost"]:
                            new_tower = DefenseTower(
                                game_state.selected_tower_spot[0],
                                game_state.selected_tower_spot[1],
                                tower_id
                            )
                            towers.add(new_tower)
                            all_sprites.add(new_tower)
                            player.money -= tower_info["cost"]
                            game_state.show_tower_menu = False
                            game_state.selected_tower_spot = None
                            tower_buttons.clear()
                            help_text.text = "非常好，现在试着按下数字键来切换武器"
                        break

        # 绘制系统
        money_text = font.render(f"金钱: {player.money}", True, WHITE)
        health_text = font.render("生命: ", True, WHITE)
        health_num = font.render(f"{player.health}/{player.max_health}", True, WHITE)
        level_text = font.render(f"关卡: {game_state.current_level}/{game_state.max_level}" if game_state.current_screen == "GAME" else (f"波次: {ssr.wave}" if game_state.current_screen == "SURVIVAL" else "") , True, WHITE)
        difficulty_text = font.render(f"难度: {game_state.difficulty}", True, WHITE)
        weapon_text = small_font.render(f"武器: {player.current_weapon}", True, WHITE)
        monster_towers_text = small_font.render(f"怪物塔: {len(monster_towers)}" if game_state.current_screen == "GAME" else "", True, PURPLE)
        enemies_text = small_font.render(f"敌人: {len(enemies)}", True, RED)
        color_text = font.render(f"当前世界: {worldsystem.color}", True, worldsystem.color)
        
        
        screen.blit(money_text, (10, 10))
        screen.blit(health_text, (10, 50))
        screen.blit(health_num, (180, 50))
        screen.blit(level_text, (10, 90))
        screen.blit(difficulty_text, (10, 130))
        screen.blit(weapon_text, (10, 160))
        screen.blit(enemies_text, (10, 190))
        screen.blit(monster_towers_text, (10, 220))
        screen.blit(color_text, (10, 250))
         # 目标提示
        if game_state.current_screen == "SURVIVAL":
            goal_text = small_font.render("击杀所有怪物!", True, PURPLE)
        elif len(monster_towers) > 0:
            goal_text = small_font.render("先摧毁所有怪物塔!", True, YELLOW)
            
        else:
            goal_text = small_font.render("前往绿色目标点!", True, GREEN)
        screen.blit(goal_text, (10, 280))
        
        bar_width = 100
        bar_height = 20
        fill = (player.health / player.max_health) * bar_width
        if (player.health / player.max_health) > 0.5:
            R = int((1 - (player.health / player.max_health)) * 2 * 255)  # 0→255
            G = 255
        else:
            R = 255
            G = max(int((player.health / player.max_health) * 2 * 255), 0)  # 255→0
        B = 0
        pygame.draw.rect(screen, (R,G,B), (70, 50, fill, bar_height))
        pygame.draw.rect(screen, GREEN, (70, 50, bar_width, bar_height), 3)

        # 技能冷却显示
        grenade_cooldown = player.skills["GRENADE"]["current"]
        if len(grenades) != 0:
            grenade_text = small_font.render("按S键引爆手雷", True, YELLOW)
        elif grenade_cooldown > 0:
            grenade_text = small_font.render(f"手雷: {grenade_cooldown//60 + 1}秒", True, RED)
        else:
            grenade_text = small_font.render("按Q键发射手雷", True, GREEN)
        screen.blit(grenade_text, (10, 320))

        # 建造提示
        build_hint = small_font.render("靠近塔基按E建造", True, YELLOW)
        screen.blit(build_hint, (10, 350))

        if game_state.show_tower_menu:
            menu_hint = small_font.render("按Z取消", True, RED)
            screen.blit(menu_hint, (10, 360))

       
        stop_hint = small_font.render("按P键暂停", True, YELLOW)
        screen.blit(stop_hint, (10, 390))
        if hasattr(game_state, "runner"):
            move_hint = small_font.render(f"行进距离{game_state.runner}", True, YELLOW)
            screen.blit(move_hint, (10, 420))
        # 帧率提示
        fps_text = small_font.render(f"FPS: {clock.get_fps()}", True, BLUE)
        screen.blit(fps_text, (SCREEN_WIDTH - 250, 10))
        # 返回主菜单提示
        esc_text = small_font.render("按ESC返回主菜单", True, GRAY)
        screen.blit(esc_text, (SCREEN_WIDTH - 250, 40))

        # 游戏结束画面
        if game_state.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 200))
            screen.blit(overlay, (0, 0))

            game_over_text = font.render("游戏结束", True, RED)
            restart_text = font.render("按R键返回主菜单", True, WHITE)
            screen.blit(game_over_text, (SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT//2 - 50))
            screen.blit(restart_text, (SCREEN_WIDTH//2 - 150, SCREEN_HEIGHT//2 + 20))

        # 胜利画面
        if game_state.victory:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 200))
            screen.blit(overlay, (0, 0))

            victory_text = font.render("恭喜通关！", True, GREEN)
            level_text = font.render(f"完成所有 {game_state.max_level} 个关卡", True, YELLOW)
            restart_text = font.render("按R键返回主菜单", True, WHITE)

            screen.blit(victory_text, (SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT//2 - 80))
            screen.blit(level_text, (SCREEN_WIDTH//2 - 150, SCREEN_HEIGHT//2 - 30))
            screen.blit(restart_text, (SCREEN_WIDTH//2 - 150, SCREEN_HEIGHT//2 + 20))
        if game_state.stop:
            draw_pause_menu()
    pygame.display.flip()
    

ach.save()
pygame.quit()
sys.exit()
