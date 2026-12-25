
import pygame, random, math

pygame.init()
WIDTH, HEIGHT = 700, 500
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Космическая игра")
clock = pygame.time.Clock()

background = pygame.transform.scale(pygame.image.load("galaxy.jpg").convert(), (WIDTH, HEIGHT))
rocket_img = pygame.transform.scale(pygame.image.load("rocket.png").convert_alpha(), (90, 90))
bullet_img = pygame.transform.scale(pygame.image.load("bullet.png").convert_alpha(), (15, 30))
asteroid_img = pygame.image.load("asteroid.png").convert_alpha()
ufo_img = pygame.image.load("ufo.png").convert_alpha()
boss_img = pygame.image.load("boss.png").convert_alpha()
heart_img = pygame.transform.scale(pygame.image.load("Heart.png").convert_alpha(), (70, 70))

font = pygame.font.SysFont("Arial", 36)
big_font = pygame.font.SysFont("Arial", 65)

try:
    pygame.mixer.init()
    pygame.mixer.music.load("space.ogg")
    pygame.mixer.music.set_volume(0.3)
    pygame.mixer.music.play(-1)
    fire_sound = pygame.mixer.Sound("fire.ogg")
except pygame.error:
    fire_sound = None


class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = rocket_img
        self.rect = self.image.get_rect(center=(350, 450))
        self.speed = 5
        self.lives = 3
        self.invulnerable = 0

    def update(self):
        keys = pygame.key.get_pressed()
        self.rect.x += (keys[pygame.K_d] - keys[pygame.K_a]) * self.speed
        self.rect.y += (keys[pygame.K_s] - keys[pygame.K_w]) * self.speed
        self.rect.clamp_ip(screen.get_rect())

    def fire(self):
        bullets.add(Bullet(self.rect.centerx, self.rect.top))
        if fire_sound:
            fire_sound.play()

    def damage(self):
        if self.invulnerable <= 0:
            self.lives -= 1
            self.invulnerable = 1500


class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = bullet_img
        self.rect = self.image.get_rect(centerx=x, bottom=y)
        self.damage = 1

    def update(self):
        self.rect.y -= 11
        if self.rect.bottom < 0:
            self.kill()


class Enemy(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.transform.scale(ufo_img, (90, 90))
        self.rect = self.image.get_rect(x=random.randint(0, 610), y=random.randint(-150, -50))
        self.speed = random.randint(1, 2)

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > HEIGHT:
            self.rect.x = random.randint(0, 610)
            self.rect.y = random.randint(-150, -50)
            return True
        return False


class Asteroid(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        size = random.randint(40, 70)
        self.image = pygame.transform.scale(asteroid_img, (size, size))
        self.rect = self.image.get_rect(x=random.randint(0, WIDTH-size), y=-size)
        self.speed = random.randint(2, 4)
        self.dx = random.choice([-1, 0, 1])

    def update(self):
        self.rect.y += self.speed
        self.rect.x += self.dx
        if self.rect.left < 0 or self.rect.right > WIDTH:
            self.dx *= -1
        if self.rect.top > HEIGHT:
            self.kill()


class Heart(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = heart_img
        self.rect = self.image.get_rect(x=random.randint(20, WIDTH-80), y=-70)
        self.speed = 2

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > HEIGHT:
            self.kill()


class EnemyBullet(pygame.sprite.Sprite):
    def __init__(self, x, y, player):
        super().__init__()
        self.image = pygame.Surface((20, 20), pygame.SRCALPHA)
        pygame.draw.circle(self.image, (255, 20, 100), (10, 10), 10)
        pygame.draw.circle(self.image, (255, 180, 230), (10, 10), 5)
        self.rect = self.image.get_rect(center=(x, y))
        dx = player.rect.centerx-x
        dy = player.rect.centery-y
        distance = max(1, math.hypot(dx, dy))
        self.vx = dx/distance*3
        self.vy = dy/distance*3
        self.x, self.y = float(x), float(y)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.rect.center = (int(self.x), int(self.y))
        if not screen.get_rect().colliderect(self.rect):
            self.kill()


class Boss(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.transform.scale(boss_img, (180, 150))
        self.rect = self.image.get_rect(centerx=350, y=25)
        self.health = 20
        self.max_health = 20
        self.direction = 1
        self.timer = 0
        self.float_time = 0

    def update(self, player):
        self.rect.x += 3*self.direction
        if self.rect.left <= 0 or self.rect.right >= WIDTH:
            self.direction *= -1
        self.float_time += 0.05
        self.rect.y = 25 + int(math.sin(self.float_time)*10)
        self.timer += 1
        if self.timer >= 90:
            enemy_bullets.add(EnemyBullet(self.rect.centerx, self.rect.bottom, player))
            self.timer = 0


player = Player()
sprites = pygame.sprite.Group(player)
bullets = pygame.sprite.Group()
enemies = pygame.sprite.Group()
asteroids = pygame.sprite.Group()
enemy_bullets = pygame.sprite.Group()
boss_group = pygame.sprite.Group()
hearts = pygame.sprite.Group()

for i in range(5):
    enemies.add(Enemy())

score, missed = 0, 0
boss_started = win = lose = False
asteroid_timer = 0
heart_timer = 0
restart_rect = pygame.Rect(225, 300, 250, 65)
running = True

while running:
    dt = clock.tick(60)
    now = pygame.time.get_ticks()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and not win and not lose:
            player.fire()

        if event.type == pygame.MOUSEBUTTONDOWN and (win or lose):
            if restart_rect.collidepoint(event.pos):
                player = Player()
                sprites = pygame.sprite.Group(player)
                bullets.empty()
                enemies.empty()
                asteroids.empty()
                enemy_bullets.empty()
                boss_group.empty()
                hearts.empty()

                for i in range(5):
                    enemies.add(Enemy())

                score, missed = 0, 0
                boss_started = win = lose = False
                asteroid_timer = 0
                heart_timer = 0

    if not win and not lose:
        player.update()

        if player.invulnerable > 0:
            player.invulnerable -= dt

        bullets.update()
        asteroids.update()
        enemy_bullets.update()
        hearts.update()

        asteroid_timer += dt
        if asteroid_timer >= 2200:
            asteroids.add(Asteroid())
            asteroid_timer = 0

        heart_timer += dt
        if heart_timer >= 7000 and player.lives < 3:
            hearts.add(Heart())
            heart_timer = 0

        if not boss_started:
            for enemy in enemies:
                if enemy.update():
                    missed += 1

            hits = pygame.sprite.groupcollide(enemies, bullets, True, True)
            if hits:
                score += len(hits)
                for i in range(len(hits)):
                    enemies.add(Enemy())

            if score >= 10:
                boss_started = True
                enemies.empty()
                boss_group.add(Boss())
        else:
            for boss in boss_group:
                boss.update(player)
                hits = pygame.sprite.spritecollide(boss, bullets, True)
                boss.health -= sum(b.damage for b in hits)
                if boss.health <= 0:
                    boss.kill()
                    win = True

        if pygame.sprite.spritecollide(player, hearts, True):
            player.lives = min(3, player.lives + 1)

        if pygame.sprite.spritecollide(player, asteroids, True):
            player.damage()

        if pygame.sprite.spritecollide(player, enemies, True):
            player.damage()

        if pygame.sprite.spritecollide(player, enemy_bullets, True):
            player.damage()

        if pygame.sprite.spritecollide(player, boss_group, False):
            player.damage()

        if player.lives <= 0 or missed >= 3:
            lose = True

    screen.blit(background, (0, 0))
    asteroids.draw(screen)
    enemies.draw(screen)
    bullets.draw(screen)
    enemy_bullets.draw(screen)
    boss_group.draw(screen)
    hearts.draw(screen)

    if player.invulnerable <= 0 or (now // 150) % 2 == 0:
        sprites.draw(screen)

    screen.blit(font.render("Счет: " + str(score), True, (255,255,255)), (10,10))
    screen.blit(font.render("Пропущено: " + str(missed), True, (255,255,255)), (10,50))
    screen.blit(font.render("Жизни: " + str(player.lives), True, (255,100,150)), (10,90))

    if boss_started and boss_group:
        boss = boss_group.sprites()[0]
        pygame.draw.rect(screen, (70,0,0), (175,10,350,20))
        pygame.draw.rect(screen, (190,0,255), (175,10,max(0,int(350*boss.health/boss.max_health)),20))
        screen.blit(font.render("BOSS", True, (255,255,255)), (310,35))

    if win:
        screen.blit(big_font.render("YOU WIN!", True, (0,255,100)), (230,220))

    if lose:
        screen.blit(big_font.render("GAME OVER!", True, (255,0,0)), (160,220))

    if win or lose:
        color = (70, 200, 120)

        if restart_rect.collidepoint(pygame.mouse.get_pos()):
            color = (100, 255, 160)

        pygame.draw.rect(screen, color, restart_rect, border_radius=15)
        text = font.render("Играть заново", True, (255, 255, 255))
        screen.blit(text, text.get_rect(center=restart_rect.center))

    pygame.display.update()

pygame.quit()