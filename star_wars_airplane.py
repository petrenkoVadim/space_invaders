import pygame
import gif_pygame
pygame.init()
import random

STAR_SPEED = 0.04
AIRPLANE_PLAYER_SPEED = 0.4
ENEMY_SPEED = 0.9
BULLET_SPEED = 5
BULLET_SPEED_ENEMY = 5

WIDTH = 600
HEIGHT = 800

class Button:
    def __init__(self, text, x, y, normal_color, hower_color, clicked_color, rect):
        self.text = text
        self.x = x
        self.y = y
        self.normal_color = normal_color
        self.current_color = self.normal_color
        self.hower_color = hower_color
        self.clicked_color = clicked_color
        self.rect = rect
    
    def draw(self,surface):
        pygame.draw.rect(surface, self.current_color, self.rect)
        surface.blit(self.text, (self.x+5, self.y+5))

    def howered_button(self,mouse_pos):
        if self.rect.collidepoint(mouse_pos):
            self.current_color = self.hower_color
        else:
            self.current_color = self.normal_color
    
    def is_clicked_button(self,mouse_pos,event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(mouse_pos):
                return True
        return False

class Star:
    def __init__(self, size, x, y):
        self.size = size
        self.x = x
        self.y = y
        self.speed = self.size*STAR_SPEED
    
    def update(self):
        self.y += self.speed

        if self.y >= HEIGHT:
            self.y = 0

class Bullet:
    def __init__(self, x, y, speed, owner):
        self.x = x
        self.y = y
        self.speed = speed
        self.owner = owner
        self.rect = pygame.Rect(self.x, self.y, 15, 15)

    def update(self):
        if self.owner == "player":
            self.y -= self.speed
        else:
            self.y += self.speed

        self.rect.y = self.y+6
        # pygame.draw.rect(window, "yellow", self.rect)self

class Enemy:
    def __init__(self, speed, shoot_cooldown, last_shoot):
        self.x = random.randint(10,WIDTH-100)
        self.y = -90
        self.speed = speed
        self.last_shoot = last_shoot
        self.shoot_cooldown = shoot_cooldown
        self.bullets = []

        self.rect1 = pygame.Rect(self.x, self.y, 70, 40)
        self.rect2 = pygame.Rect(self.x+25, self.y+40, 27, 40)
        
    def move(self, bullets):
        if self.y < 300:
            self.y += self.speed
        
        self.rect1.topleft = (self.x+4, self.y)
        self.rect2.topleft = (self.x + 26, self.y + 40)

        current_time = pygame.time.get_ticks()

        if current_time - self.last_shoot > self.shoot_cooldown:
            bullets.append(Bullet(self.x+37,self.y+90, BULLET_SPEED_ENEMY, "enemy"))
            self.last_shoot = current_time
        
        pygame.draw.rect(window, "red", self.rect1, 1)
        pygame.draw.rect(window, "red", self.rect2, 1)

class Explosion:
    def __init__(self, x, y, gif, start):
        self.x = x
        self.y = y
        self.start = start
        self.duration = 700
        self.gif = gif
        self.gif.reset()
    
    def is_finished(self, current_time):
        return current_time - self.start > self.duration

    def draw_explosion(self, window):
        self.gif.render(window, (self.x+30, self.y+30))
    
font = pygame.font.Font('LowresPixel-Regular.otf', 40)
reset_rect = pygame.Rect(200,400,200,100)

text_reset_button = font.render("Restart", True, "white") 
reset_button = Button(text_reset_button, 200, 400, (205,69,69),(193,66,66),(213,103,103),reset_rect)

def game_over_screen(is_game_over, player_bullets, enemy_bullets, enemies, score, spawn_cooldown, shoot_cooldown, level_cooldown, event):
    reset_button.draw(window)
    reset_button.howered_button(pygame.mouse.get_pos())

    score_label = font.render(f"{score}", True, (255, 255, 255))
    window.blit(score_label,(300,100))
     
    if reset_button.is_clicked_button(pygame.mouse.get_pos(),event):
        return False, [], [], [], 0, 0, 4000, 1400, 10000

def create_random_stars(height, width) -> list:
    stars = []
    for _ in range(0,80):
        y = random.randint(0,height)
        x = random.randint(0,width)
        size = random.randint(1,15)

        stars.append(Star(size, x, y))
    return stars

clock = pygame.time.Clock()
window = pygame.display.set_mode((600,800))

score = 0
level = 0

score_label = font.render(f"{score}", True, (0, 0, 0))
level_label = font.render(f"{level}", True, (0, 0, 0))
boom_gif = gif_pygame.load("images/explosion_gif.gif")

starter_airplane = pygame.image.load("images/ship.png").convert_alpha()
airplane = pygame.transform.scale(starter_airplane, (90, 90))

starter_enemy_airplane = pygame.image.load("images/enemy_ship.png").convert_alpha()
enemy_airplane_rotated = pygame.transform.scale(starter_enemy_airplane, (90, 90))
enemy_airplane = pygame.transform.rotate(enemy_airplane_rotated,180)

bullet_img = pygame.image.load("images/bullet.png").convert_alpha()
bullet_img_enemy = pygame.image.load("images/enemy_bullet.png").convert_alpha()

airplane_pos = {
    "x":300,
    "y":690
}
airplane_rect_1 = pygame.Rect(airplane_pos["x"]+35, airplane_pos["y"], 20, 40)
airplane_rect_2 = pygame.Rect(airplane_pos["x"], airplane_pos["y"]+40, 90, 40)

player_bullets = []
enemy_bullets = []

explosions = [] 

friction = 0.92
vx = 0
vy = 0

starter_star = pygame.image.load("images/star.png").convert_alpha()
stars = create_random_stars(HEIGHT,WIDTH)

last_shoot_player_time = 0
last_shoot_enemy_time = 0
cooldown = 600
enemy_shoot_cooldown = 1400

last_enemy_spawn_time = 0
enemy_spawn_cooldown = 4000

enemies = [Enemy(ENEMY_SPEED, enemy_shoot_cooldown, last_shoot_enemy_time)]

level_cooldown = 10000
last_level_increase_time = 0

is_game_over = False

running = True
while running:
    current_time = pygame.time.get_ticks()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if current_time - last_shoot_player_time > cooldown: 
                    new_bullet = Bullet(airplane_pos["x"]+37, airplane_pos["y"], BULLET_SPEED, "player")
                    player_bullets.append(new_bullet)
                    last_shoot_player_time = current_time

    window.fill('Black')

    if is_game_over == False:
        if current_time - last_enemy_spawn_time > enemy_spawn_cooldown:
            new_enemy = Enemy(ENEMY_SPEED, enemy_shoot_cooldown, last_shoot_enemy_time)
            enemies.append(new_enemy)
            last_enemy_spawn_time = current_time

        if current_time - last_level_increase_time > level_cooldown:
            level+=1
            enemy_spawn_cooldown -= 100
            ENEMY_SPEED+=0.2
            enemy_shoot_cooldown -= 100
            print("level: ",level)
            last_level_increase_time = current_time

        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT]:
            vx -= AIRPLANE_PLAYER_SPEED
        if keys[pygame.K_RIGHT]:
            vx += AIRPLANE_PLAYER_SPEED
        if keys[pygame.K_UP]:
            vy -= AIRPLANE_PLAYER_SPEED
        if keys[pygame.K_DOWN]:
            vy += AIRPLANE_PLAYER_SPEED 

        vy *= friction
        vx *= friction

        if 10 <= airplane_pos["x"] + vx <= 500 and 10 <= airplane_pos["y"]+vy <= 700: 
            airplane_pos["x"] += vx
            airplane_pos["y"] += vy

        airplane_rect_1.topleft = (airplane_pos["x"]+36, airplane_pos["y"])
        airplane_rect_2.topleft = (airplane_pos["x"],airplane_pos["y"]+40)

        for enemy in enemies:
            window.blit(enemy_airplane,(enemy.x, enemy.y))
            enemy.move(enemy_bullets)

        for explode in explosions[:]:
            if explode.is_finished(current_time):
                explosions.remove(explode)
            else:
                explode.draw_explosion(window)
            
        for pl_bullet in player_bullets:
            window.blit(bullet_img,(pl_bullet.x, pl_bullet.y))
            pl_bullet.update()

        for en_bullet in enemy_bullets:
            window.blit(bullet_img_enemy,(en_bullet.x, en_bullet.y))
            en_bullet.update()
            for rect in (airplane_rect_1,airplane_rect_2):
                if en_bullet.rect.colliderect(rect):
                    is_game_over = True

        for star in stars:
            star_img = pygame.transform.scale(starter_star, (star.size, star.size))
            window.blit(star_img,(star.x, star.y))
            star.update()

        for bullet in player_bullets[:]:
            for enemy in enemies[:]:
                for enemy_rect in (enemy.rect1, enemy.rect2):
                    if bullet.rect.colliderect(enemy_rect):
                        gif = boom_gif.copy()
                        gif.reset()
                        explosions.append(Explosion(enemy.x, enemy.y, boom_gif, current_time))
                        player_bullets.remove(bullet)
                        enemies.remove(enemy)
                        score += 10
                        break

        window.blit(airplane,(airplane_pos["x"], airplane_pos["y"]))
        window.blit(score_label,(530, 700))
        window.blit(level_label,(460, 600))
        score_label = font.render(f"{score}", True, (255, 255, 255))
        level_label = font.render(f"level:{level}", True, (255, 255, 255))
        pygame.draw.rect(window, "red", airplane_rect_1, 1)
        pygame.draw.rect(window, "red", airplane_rect_2, 1)
    else:
        res = game_over_screen(is_game_over,player_bullets,enemy_bullets,enemies, score, enemy_spawn_cooldown, enemy_shoot_cooldown, level_cooldown, event)
        if res is not None:
            is_game_over, player_bullets, enemy_bullets, enemies, score, level, enemy_spawn_cooldown, enemy_shoot_cooldown, level_cooldown = res
            last_level_increase_time = 0
            last_enemy_spawn_time = current_time
            last_shoot_enemy_time = 0
            last_shoot_player_time = 0
            ENEMY_SPEED = 0.9

    pygame.display.update()
    clock.tick(60)

