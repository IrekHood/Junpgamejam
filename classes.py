from re import match

import pygame
import math
import random
from functions import *
from constants import *


class SplashParticle:
    def __init__(self, loc: list, vel: int, radius: int, frames: int, dir1: int = 0, dir2: int = 0, color: tuple = (255, 255, 255), scndcolor: tuple = (0, 0, 255), change_color: bool = False, shape: str = "circle", gravity: int = 0, drag: int = 0, time_change: bool = False):
        self.loc = loc
        self.vel = vel
        if dir1 == 0 and dir2 == 0:
            ange = math.radians(random.randint(0, 360))
            self.dir = [math.sin(ange), math.cos(ange)]
        else:
            ange = math.radians(random.randint(dir1, dir2))
            self.dir = [math.sin(ange), math.cos(ange)]
        self.radius = radius
        self.frames = frames
        self.color = list(color)
        self.shape = shape
        self.gravity = gravity
        self.drag = drag
        self.time_change = time_change
        self.scndcolor = scndcolor
        self.change_color = change_color
        self.color_alpha = [(self.scndcolor[0] - self.color[0])/self.frames, (self.scndcolor[1] - self.color[1])/self.frames, (self.scndcolor[2] - self.color[2])/self.frames]
        self.size_alpha = self.radius / self.frames

    def update(self, dt):
        self.loc[0] += self.vel * self.dir[0] * dt
        self.loc[1] += self.vel * self.dir[1] * dt
        self.frames -= 1
        if self.frames <= 0:
            return True
        if self.change_color:
            self.color[0] += self.color_alpha[0]
            self.color[1] += self.color_alpha[1]
            self.color[2] += self.color_alpha[2]
        if self.color[0] < 0:
            self.color[0] = 0
        if self.color[1] < 0:
            self.color[1] = 0
        if self.color[2] < 0:
            self.color[2] = 0
        if not self.dir[1] > 4:
            self.dir[1] += self.gravity/20
        if self.time_change:
            self.radius -= self.size_alpha
        if self.drag:
            self.vel -= self.drag * dt
            if self.vel < 0:
                self.vel = 0
                self.drag = 0


        return False

    def draw(self, screen):
        if self.shape == "circle":
            pygame.draw.circle(screen, self.color, self.loc, self.radius)
        elif self.shape == "square":
            rect = pygame.rect.Rect(int(self.loc[0]), int(self.loc[1]), self.radius, self.radius)
            pygame.draw.rect(screen, self.color, rect)
        elif self.shape == "line":
            pygame.draw.line(screen, self.color, self.loc, [self.loc[0] + self.dir[0] * float(self.radius), self.loc[1] + self.dir[1] * float(self.radius)], 1)

class Map():
    def __init__(self, sprite, offset):
        self.offset = (0, 0)
        self.sprite = sprite
        self.begin_offset = self.sprite.width/2 - 192/2 + offset, self.sprite.height/2 - 108/2 + offset # makes shure, taht the player starts at the centre

    def update(self, player_pos):
        self.offset = player_pos

    def draw(self, screen):
        screen.blit(self.sprite, (-self.begin_offset[0] - self.offset[0], -self.begin_offset[1] - self.offset[1]))


class Ability_dile(pygame.sprite.Sprite):
    def __init__(self, sprite, cover_radius, dist_from_RB_side=3):
        pygame.sprite.Sprite.__init__(self)
        self.sprite = sprite
        self.cover_radius = cover_radius
        self.dist_from_RB_side = dist_from_RB_side
        self.rotating_cover = False
        self.angle = 0
        self.prev_angle = 0
        self.begin_angle = 0
        self.cutout_angle = 90
        self.selects = [pygame.image.load("assets/fire_high.png"), pygame.image.load("assets/earth_high.png"), pygame.image.load("assets/water_high.png"), pygame.image.load("assets/linghning_high.png")]

    def calculate_mult(self, game_surface, display_surface):
        # calculate how much to stretch the game surface to fit the entirety of the display surface
        mult_x = display_surface.get_width() / game_surface.get_width()
        mult_y = display_surface.get_height() / game_surface.get_height()
        dest = (0, 0)
        mult = 0
        if mult_x > mult_y:
            mult = mult_x
        else:
            mult = mult_y

        return mult

    def draw(self, game_surface, display_surface):

        # calculate how much to stretch the game surface to fit the entirety of the display surface
        mult = self.calculate_mult(game_surface, display_surface)

        # calculate how mutch of the game screen is going to be cut off on the sides for anchored widgets
        drawing_game_rect = game_surface.get_rect().scale_by(mult, mult)
        hidden_game_sides = ((drawing_game_rect.width / 2 - display_surface.get_width() / 2) / mult,
                             (drawing_game_rect.height / 2 - display_surface.get_height() / 2) / mult)

        # anchor spinning disc to right bottom

        disc_pos = (game_surface.get_width() - hidden_game_sides[0] - self.dist_from_RB_side - self.sprite.width,
                    game_surface.get_height() - hidden_game_sides[1] - self.dist_from_RB_side - self.sprite.height)


        # draw disc, and selected stuff
        game_surface.blit(self.sprite, disc_pos)


        if self.angle > -2 * math.pi / 3 and self.angle < -math.pi / 3:
            game_surface.blit(self.selects[0], disc_pos)

        elif self.angle > -math.pi / 6 and self.angle < math.pi / 6:
            game_surface.blit(self.selects[1], disc_pos)

        elif self.angle < 2 * math.pi / 3 and self.angle > math.pi / 3:
            game_surface.blit(self.selects[2], disc_pos)

        elif self.angle < -5 * math.pi / 6 or self.angle > 5 * math.pi / 6:
            game_surface.blit(self.selects[3], disc_pos)





        # draw the cover
        cover_pos = (game_surface.get_width() - hidden_game_sides[0] - self.dist_from_RB_side - self.sprite.width / 2,
                     game_surface.get_height() - hidden_game_sides[1] - self.dist_from_RB_side - self.sprite.height / 2)
        pygame.draw.polygon(game_surface, (229, 150, 44),
                            pacman_points(cover_pos, 100, math.degrees(self.angle), self.cutout_angle, self.cover_radius))
        pygame.draw.polygon(game_surface, (255, 218, 69),
                            pacman_points(cover_pos, 1000, math.degrees(self.angle), self.cutout_angle, self.cover_radius), 3)

    def update(self, game_surface, display_surface):

        mult = self.calculate_mult(game_surface, display_surface)

        # rotate the disc based on mouse

        x = display_surface.get_width() - (self.cover_radius + 3) * mult
        y = display_surface.get_height() - (self.cover_radius + 3) * mult
        dx = pygame.mouse.get_pos()[0] - x
        dy = pygame.mouse.get_pos()[1] - y

        if pygame.mouse.get_pressed()[2] and pygame.mouse.get_pos()[
            0] > display_surface.get_width() - self.cover_radius * 2.2 * mult and pygame.mouse.get_pos()[
            1] > display_surface.get_height() - self.cover_radius * 2.2 * mult:

            if not self.rotating_cover:
                # handling rotating the cover
                self.prev_angle = self.angle

                self.begin_angle = math.atan2(dy, dx)

            self.rotating_cover = True

            current_angle = math.atan2(dy, dx)

            delta = angle_diff(current_angle, self.begin_angle)

            out_angle = self.prev_angle + delta
            if out_angle > math.pi:
                out_angle = out_angle - 2 * math.pi
            elif out_angle < -math.pi:
                out_angle = out_angle + 2 * math.pi

            self.angle = out_angle
        else:
            self.rotating_cover = False


class Fire_attack():
    def __init__(self):
        self.epicenter = (0, 0)
        self.dist_from_player = 7
        self.damage = 0.5
        self.shape_poligon = None
        self.world_poligon = None
        self.particles_count = 20
        self.particles_list = []
        self.delay = 1500  # in milliseconds
        self.delay_bonus = 0
        self.delay_cooldown = 0
        self.duration = 200
        self.duration_cooldown = 0
        self.offset = None
        self.prev_player_pos = None


    def manage_particles(self, player_pos, dt):
        if self.prev_player_pos is None:
            self.prev_player_pos = player_pos

            # manage particles
        delete_list = []
        for particle in self.particles_list:
            if particle.update(dt):
                delete_list.append(particle)
            particle.loc[0] += - player_pos[0] + self.prev_player_pos[0]
            particle.loc[1] += - player_pos[1] + self.prev_player_pos[1]

        for particle in delete_list:
            self.particles_list.remove(particle)

        if player_pos[0] - self.prev_player_pos[0] or player_pos[1] - self.prev_player_pos[1]:
            self.prev_player_pos = player_pos

    def create_particles(self, game_surface):
        # create particles
        for i in range(10):
            dir = angle_from_vector(pygame.Vector2(self.epicenter[0] - game_surface.get_width() / 2,
                                                   self.epicenter[1] - game_surface.get_height() / 2)) + 90  # offest
            diff = 45

            self.particles_list.append(
                SplashParticle(list(self.epicenter), random.randint(100, 170), 2, random.randint(5, 15),
                               dir1=int(dir - diff), dir2=int(dir + diff), color=(230, 0, 0), scndcolor=(255, 230, 230),
                               change_color=True))
            if i % 3:
                self.particles_list.append(SplashParticle(list(self.epicenter), random.randint(100, 170), 2,
                                                          random.randint(5, 15), dir1=int(dir - diff),
                                                          dir2=int(dir + diff), color=(179, 49, 16),
                                                          scndcolor=(235, 134, 108),
                                                          change_color=True, drag=1))
                self.particles_list.append(SplashParticle(list(self.epicenter), random.randint(100, 170), 2,
                                                          random.randint(5, 15), dir1=int(dir - diff),
                                                          dir2=int(dir + diff), color=(100, 0, 0), drag=1))

    def update(self, player_pos, list_of_enemies, game_surface, dt):

        # update collision loc
        if self.offset is None:
            self.offset = player_pos
        elif self.shape_poligon and self.world_poligon:
            for i, point in enumerate(self.shape_poligon):
                self.world_poligon[i] = point[0] - player_pos[0] + self.offset[0], point[1] - player_pos[1] + self.offset[1]
                for enemy in list_of_enemies:
                    if polygon_rect_collision(self.world_poligon, enemy.rect):
                        enemy.hit(self.damage, self)
            self.create_particles(game_surface)


        self.manage_particles(player_pos, dt)

        if pygame.time.get_ticks() - self.duration_cooldown > self.duration:
            self.offset = None
            self.world_poligon = None

    def draw(self, game_surface):

        for particle in self.particles_list:
            particle.draw(game_surface)

        if self.world_poligon and DEBUG:
            pygame.draw.circle(game_surface, (200, 200, 0), self.epicenter, 2)
            pygame.draw.polygon(game_surface, (255, 0, 0), self.world_poligon, 1)

    def start_attack(self, game_surface, display_surface):
        dir_vect = pygame.Vector2(pygame.mouse.get_pos()[0] - display_surface.get_width()/2, pygame.mouse.get_pos()[1] - display_surface.get_height()/2)
        if dir_vect.length() > 0:
            # do math
            dir_vect = dir_vect.normalize()
            self.epicenter = (game_surface.get_width()/2 + dir_vect.x * self.dist_from_player, game_surface.get_height()/2 + dir_vect.y * self.dist_from_player)
            # calculate collision poligon
            self.shape_poligon = [(self.epicenter[0] + dir_vect.y * 7, self.epicenter[1] - dir_vect.x * 7),
                                    (self.epicenter[0] - dir_vect.y * 7, self.epicenter[1] + dir_vect.x * 7),
                                    (self.epicenter[0] - dir_vect.y * 30 + dir_vect.x * 30, self.epicenter[1] + dir_vect.x * 30 + dir_vect.y * 30),
                                    (self.epicenter[0] + dir_vect.y * 30 + dir_vect.x * 30, self.epicenter[1] - dir_vect.x * 30 + dir_vect.y * 30)]

            self.world_poligon = list(self.shape_poligon)


            # do delay
            self.delay_cooldown = pygame.time.get_ticks()
            self.duration_cooldown = pygame.time.get_ticks()

    def input(self, game_surface, display_surface):
        if pygame.time.get_ticks() - self.delay_cooldown > self.delay - self.delay_bonus:
            if pygame.mouse.get_pressed()[0]:
                # start attacking
                self.start_attack(game_surface, display_surface)
                return False
        return True

class Earth_attack():
    def __init__(self):
        self.epicenter = (0, 0)
        self.dist_from_player = 3
        self.damage = 50
        self.shape_poligon = None
        self.world_poligon = None
        self.particles_count = 20
        self.particles_list = []
        self.delay = 1900  # in milliseconds
        self.delay_cooldown = 0
        self.delay_bonus = 0
        self.duration = 200
        self.duration_cooldown = 0
        self.offset = None
        self.prev_player_pos = None

    def manage_particles(self, player_pos, dt):
        if self.prev_player_pos is None:
            self.prev_player_pos = player_pos

            # manage particles
        delete_list = []
        for particle in self.particles_list:
            if particle.update(dt):
                delete_list.append(particle)
            particle.loc[0] += - player_pos[0] + self.prev_player_pos[0]
            particle.loc[1] += - player_pos[1] + self.prev_player_pos[1]

        for particle in delete_list:
            self.particles_list.remove(particle)

        if player_pos[0] - self.prev_player_pos[0] or player_pos[1] - self.prev_player_pos[1]:
            self.prev_player_pos = player_pos

    def create_particles(self, game_surface):
        # create particles
        for i in range(5):
            shade_of_gray = random.randint(0, 60)
            self.particles_list.append(
                SplashParticle(random_point_in_polygon(self.world_poligon), random.randint(30, 70), random.randint(3, 6), random.randint(5, 15),
                               dir1=0, dir2=360, color=(62 + shade_of_gray, 39 + shade_of_gray, 35 + shade_of_gray), drag=400, shape="square"))


    def update(self, player_pos, list_of_enemies, game_surface, dt):

        # update collision loc
        if self.offset is None:
            self.offset = player_pos
        elif self.shape_poligon and self.world_poligon:
            for i, point in enumerate(self.shape_poligon):
                self.world_poligon[i] = point[0] - player_pos[0] + self.offset[0], point[1] - player_pos[1] + self.offset[1]
                for enemy in list_of_enemies:
                    if polygon_rect_collision(self.world_poligon, enemy.rect):
                        enemy.hit(self.damage, self)

            self.create_particles(game_surface)

        self.manage_particles(player_pos, dt)

        if pygame.time.get_ticks() - self.duration_cooldown > self.duration:
            self.offset = None
            self.world_poligon = None

    def draw(self, game_surface):
        for particle in self.particles_list:
            particle.draw(game_surface)


        if self.world_poligon and DEBUG:
            pygame.draw.circle(game_surface, (200, 200, 0), self.epicenter, 2)
            pygame.draw.polygon(game_surface, (255, 0, 0), self.world_poligon, 1)

    def start_attack(self, game_surface, display_surface):
        dir_vect = pygame.Vector2(pygame.mouse.get_pos()[0] - display_surface.get_width()/2, pygame.mouse.get_pos()[1] - display_surface.get_height()/2)
        if dir_vect.length() > 0:
            # do math
            dir_vect = dir_vect.normalize()
            self.epicenter = (game_surface.get_width()/2 + dir_vect.x * self.dist_from_player, game_surface.get_height()/2 + dir_vect.y * self.dist_from_player)
            # calculate collision poligon
            self.shape_poligon = ((self.epicenter[0] + dir_vect.y * 20, self.epicenter[1] - dir_vect.x * 20),
                                      (self.epicenter[0] - dir_vect.y * 20, self.epicenter[1] + dir_vect.x * 20),
                                      (self.epicenter[0] - dir_vect.y * 20 + dir_vect.x * 30, self.epicenter[1] + dir_vect.x * 20 + dir_vect.y * 30),
                                      (self.epicenter[0] + dir_vect.y * 20 + dir_vect.x * 30, self.epicenter[1] - dir_vect.x * 20 + dir_vect.y * 30))

            self.world_poligon = list(self.shape_poligon)


            # do delay
            self.delay_cooldown = pygame.time.get_ticks()
            self.duration_cooldown = pygame.time.get_ticks()

    def input(self, game_surface, display_surface):
        if pygame.time.get_ticks() - self.delay_cooldown > self.delay - self.delay_bonus:
            if pygame.mouse.get_pressed()[0]:
                # start attacking
                self.start_attack(game_surface, display_surface)
                return False
        return True

class Lightning_attack():
    def __init__(self):
        self.epicenter = (0, 0)
        self.dist_from_player = 120
        self.damage = 50
        self.shape_poligon = None
        self.world_poligon = None
        self.particles_count = 20
        self.particles_list = []
        self.delay = 2500  # in milliseconds
        self.delay_bonus = 0
        self.delay_cooldown = 0
        self.duration = 200
        self.duration_cooldown = 0
        self.offset = None
        self.prev_player_pos = None
        self.laser_color = (0, 250, 0)
        self.inside_color = (250, 255, 250)
    def manage_particles(self, player_pos, dt):
        if self.prev_player_pos is None:
            self.prev_player_pos = player_pos

            # manage particles
        delete_list = []
        for particle in self.particles_list:
            if particle.update(dt):
                delete_list.append(particle)
            particle.loc[0] += - player_pos[0] + self.prev_player_pos[0]
            particle.loc[1] += - player_pos[1] + self.prev_player_pos[1]

        for particle in delete_list:
            self.particles_list.remove(particle)

        if player_pos[0] - self.prev_player_pos[0] or player_pos[1] - self.prev_player_pos[1]:
            self.prev_player_pos = player_pos

    def create_particles(self, game_surface):
        # create particles
        for i in range(20):
            dir_vector = pygame.Vector2(self.epicenter[0] - game_surface.get_width() / 2,self.epicenter[1] - game_surface.get_height() / 2).normalize()
            direction = int(angle_from_vector(dir_vector) + 90)  # offest

            distance = random.randint(6, self.dist_from_player)
            part_pos = [game_surface.get_width() / 2 + dir_vector.x * distance, game_surface.get_height() / 2 + dir_vector.y * distance]
            lifespan = random.randint(10, 20)

            self.particles_list.append(SplashParticle(part_pos, 15, 2, lifespan, color=self.laser_color))
            self.particles_list.append(SplashParticle(part_pos, 15, 1, lifespan, color=self.inside_color))

    def update(self, player_pos, list_of_enemies, game_surface, dt):

        # update collision loc
        if self.offset is None:
            self.offset = player_pos
        elif self.shape_poligon and self.world_poligon:
            for i, point in enumerate(self.shape_poligon):
                self.world_poligon[i] = point[0] - player_pos[0] + self.offset[0], point[1] - player_pos[1] + self.offset[1]
                for enemy in list_of_enemies:
                    if polygon_rect_collision(self.world_poligon, enemy.rect):
                        enemy.hit(self.damage, self)



        self.manage_particles(player_pos, dt)

        if pygame.time.get_ticks() - self.duration_cooldown > self.duration:
            self.offset = None
            self.world_poligon = None

    def draw(self, game_surface):

        for particle in self.particles_list:
            particle.draw(game_surface)

        if self.world_poligon:
            pygame.draw.line(game_surface, self.laser_color, self.world_poligon[0], self.world_poligon[1], 3)
            pygame.draw.line(game_surface, self.inside_color, self.world_poligon[0], self.world_poligon[1], 1)

        if self.world_poligon and DEBUG:
            pygame.draw.circle(game_surface, (200, 200, 0), self.epicenter, 2)

            pygame.draw.polygon(game_surface, (255, 0, 0), self.world_poligon, 1)

    def start_attack(self, game_surface, display_surface):
        dir_vect = pygame.Vector2(pygame.mouse.get_pos()[0] - display_surface.get_width()/2, pygame.mouse.get_pos()[1] - display_surface.get_height()/2)
        if dir_vect.length() > 0:
            # do math
            dir_vect = dir_vect.normalize()
            self.epicenter = (game_surface.get_width()/2 + dir_vect.x * self.dist_from_player, game_surface.get_height()/2 + dir_vect.y * self.dist_from_player)
            # calculate collision poligon
            centre = (game_surface.get_width()/2, game_surface.get_height()/2)
            self.shape_poligon = [centre,
                                  self.epicenter,
                                  centre]

            self.world_poligon = list(self.shape_poligon)

            # spawn particles
            self.create_particles(game_surface)


            # do delay
            self.delay_cooldown = pygame.time.get_ticks()
            self.duration_cooldown = pygame.time.get_ticks()

    def input(self, game_surface, display_surface):
        if pygame.time.get_ticks() - self.delay_cooldown > self.delay - self.delay_bonus:
            if pygame.mouse.get_pressed()[0]:
                # start attacking
                self.start_attack(game_surface, display_surface)
                return False
        return True

class Water_attack():
    def __init__(self):
        self.epicenter = (0, 0)
        self.dist_from_player = 3
        self.damage = 20
        self.projectiles = []  #format - pos, dir
        self.projectile_size = 4
        self.projectile_speed = 50
        self.particles_count = 20
        self.particles_list = []
        self.delay = 700  # in milliseconds
        self.delay_bonus = 0
        self.delay_cooldown = 0
        self.duration = 4
        self.duration_cooldown = 0
        self.offset = None
        self.prev_player_pos = None
        self.projectile_color = (79, 195, 247)
        self.projectile_outline = (130, 243, 255)

        self.offset = [0, 0]

    def manage_particles(self, player_pos, dt):
        if self.prev_player_pos is None:
            self.prev_player_pos = player_pos

            # manage particles
        delete_list = []
        for particle in self.particles_list:
            if particle.update(dt):
                delete_list.append(particle)
            particle.loc[0] += - player_pos[0] + self.prev_player_pos[0]
            particle.loc[1] += - player_pos[1] + self.prev_player_pos[1]

        for particle in delete_list:
            self.particles_list.remove(particle)

        if player_pos[0] - self.prev_player_pos[0] or player_pos[1] - self.prev_player_pos[1]:
            self.prev_player_pos = player_pos

    def create_particles(self, part_pos, part_dir):

        direction = int(angle_from_vector(pygame.Vector2(-part_dir[0], -part_dir[1]))) + 90
        spread = 90

        # create particles
        if pygame.time.get_ticks() % 400:
            self.particles_list.append(
                SplashParticle(list(part_pos), random.randint(10, 17), 2, random.randint(5, 15),
                               dir1=direction - spread, dir2=direction + spread, color=self.projectile_color, scndcolor=self.projectile_outline,
                               change_color=True))

    def update(self, player_pos, list_of_enemies, game_surface, dt):

        # update collision loc
        self.offset[0] -= player_pos[0]
        self.offset[1] -= player_pos[1]


        for projectile in self.projectiles:
            #move them
            projectile[0][0] = projectile[0][0] + projectile[1][0] * self.projectile_speed * dt + self.offset[0]
            projectile[0][1] = projectile[0][1] + projectile[1][1] * self.projectile_speed * dt + self.offset[1]


            #spawn some particles
            self.create_particles(projectile[0], projectile[1])


            for enemy in list_of_enemies:
                if circle_rect_collision(projectile[0], self.projectile_size, enemy.rect):
                    if enemy.alive:
                        enemy.hit(self.damage, self)
                        for i in range(10):
                            self.particles_list.append(SplashParticle(list(projectile[0]), random.randint(32, 47), 2, random.randint(10, 20),
                                   dir1=0, dir2=360, color=self.projectile_color, scndcolor=self.projectile_outline,
                                   change_color=True))
                        if projectile in self.projectiles:
                            self.projectiles.remove(projectile)

        self.manage_particles(player_pos, dt)

        self.offset = list(player_pos)




    def draw(self, game_surface):

        for particle in self.particles_list:
            particle.draw(game_surface)

        for i in self.projectiles:
            pygame.draw.circle(game_surface, self.projectile_color, i[0], self.projectile_size)
            pygame.draw.circle(game_surface, self.projectile_outline, i[0], self.projectile_size, 1)

        if DEBUG:
            pygame.draw.circle(game_surface, (200, 200, 0), self.epicenter, 2)
            for projectile in self.projectiles:
                pygame.draw.circle(game_surface, (255, 0, 0), projectile[0], self.projectile_size, 1)

    def start_attack(self, game_surface, display_surface):
        dir_vect = pygame.Vector2(pygame.mouse.get_pos()[0] - display_surface.get_width()/2, pygame.mouse.get_pos()[1] - display_surface.get_height()/2)
        if dir_vect.length() > 0:
            # do math
            dir_vect = dir_vect.normalize()
            self.epicenter = (game_surface.get_width()/2 + dir_vect.x * self.dist_from_player, game_surface.get_height()/2 + dir_vect.y * self.dist_from_player)

            # calculate collision poligon
            self.projectiles.append((list(self.epicenter), dir_vect.copy()))


            # do delay
            self.delay_cooldown = pygame.time.get_ticks()
            self.duration_cooldown = pygame.time.get_ticks()

    def input(self, game_surface, display_surface):
        if pygame.time.get_ticks() - self.delay_cooldown > self.delay - self.delay_bonus:
            if pygame.mouse.get_pressed()[0]:
                # start attacking
                self.start_attack(game_surface, display_surface)
                return False
        return True


class Player(pygame.sprite.Sprite):
    def __init__(self, dile:Ability_dile):
        pygame.sprite.Sprite.__init__(self)

        self.rect = pygame.rect.Rect(0, 0, 5, 5)
        self.outline_color = (255, 255, 255)
        self.fade_faktor = 1
        self.rect.center = (0, 0)
        self.x, self.y = (0, 0)
        self.Dile = dile

        #health
        self.max_health = 100
        self.health = self.max_health
        self.alive = True
        self.shields = 1

        #attacking
        self.attacks = [Fire_attack(), Earth_attack(), Water_attack(), Lightning_attack(), None]
        self.colors = [(230, 60, 60), (82, 59, 55), (69, 175, 227), (60, 220, 60)]

        self.attack_index = 1

        # delay alteration
        self.switch_bonus = 0
        self.attacks_withought_switch = 0
        self.switch_state = False
        self.current_attack = self.attack_index
        self.enhanced_attack = None

        # arena
        self.arena_radius = 284

        self.invincibility_delay = 500
        self.invincibility_timer = 0

    def draw(self, game_surface:pygame.surface.Surface, display_surface):
        if self.alive:
            if self.attack_index != 4:
                pygame.draw.circle(game_surface, darken_color(self.colors[self.attack_index], self.fade_faktor), (game_surface.get_width()/2, game_surface.get_height()/2), self.rect.width)
            else:
                pygame.draw.circle(game_surface, (150, 150, 150), (game_surface.get_width()/2, game_surface.get_height()/2), self.rect.width)

            if pygame.time.get_ticks() - self.invincibility_timer > self.invincibility_delay:
                pygame.draw.circle(game_surface, (0, 0, 0), (game_surface.get_width()/2, game_surface.get_height()/2), self.rect.width, 1)
            else:
                pygame.draw.circle(game_surface, self.outline_color, (game_surface.get_width()/2, game_surface.get_height()/2), self.rect.width, 1)


        for attack in self.attacks:
            if attack:
                attack.draw(game_surface)

        # draw bonus circle
        pygame.draw.circle(game_surface, (180, 180, 180), (game_surface.get_width() - 60, game_surface.get_height() - 40), 9)

        if self.attacks_withought_switch:
            angle = 0
            cutout = 0

            if self.attacks_withought_switch == 1:
                angle = 135
                cutout = 270
            elif self.attacks_withought_switch == 2:
                angle = 180
                cutout = 180
            elif self.attacks_withought_switch == 3:
                angle = 225
                cutout = 90

            poligon = pacman_points((game_surface.get_width() - 60, game_surface.get_height() - 40), 20, angle, cutout, 8)

            if self.switch_state:
                pygame.draw.polygon(game_surface, (242, 207, 116), poligon)
            else:
                pygame.draw.polygon(game_surface, (190, 237, 114), poligon)


        pygame.draw.circle(game_surface, (255, 218, 69), (game_surface.get_width() - 60, game_surface.get_height() - 40), 9, 2)


        # draw health
        bar_center = game_surface.get_width() - 70, game_surface.get_height() - 15
        pygame.draw.circle(game_surface, (80, 20, 20), bar_center, 11)

        cutout = 360 - 360 * self.health / self.max_health
        if self.alive:
            if cutout:
                angle = cutout / 2
                poligon = pacman_points(bar_center, 20, angle, cutout,
                                        10)
                pygame.draw.polygon(game_surface, (200, 40, 40), poligon)

            else:
                pygame.draw.circle(game_surface, (200, 40, 40),bar_center, 11)

        pygame.draw.circle(game_surface, (255, 218, 69), bar_center, 11, 2)



        if DEBUG:
            pygame.draw.circle(game_surface, (255, 0, 0),(game_surface.get_width() / 2, game_surface.get_height() / 2), self.rect.width, 1)

    def update(self, game_surface, display_surface, dt, enemies):

        if self.alive:
            #input

            keys = pygame.key.get_pressed()
            speed = 50

            if keys[pygame.K_w]:
                self.y -= speed * dt
            if keys[pygame.K_s]:
                self.y += speed * dt
            if keys[pygame.K_a]:
                self.x -= speed * dt
            if keys[pygame.K_d]:
                self.x += speed * dt

            # select correct attack
            if self.Dile.angle > -2*math.pi/3 and self.Dile.angle < -math.pi/3:
                self.attack_index = 0
                #print("fire")

            elif self.Dile.angle > -math.pi/6 and self.Dile.angle < math.pi/6:
                self.attack_index = 1
                #print("earth")

            elif self.Dile.angle < 2*math.pi/3 and self.Dile.angle > math.pi/3:
                self.attack_index = 2
                #print("water")

            elif self.Dile.angle < -5*math.pi/6 or self.Dile.angle > 5*math.pi/6:
                self.attack_index = 3
                #print("light")
            else:
                self.attack_index = 4

            for attack in self.attacks:
                if attack:
                    attack.update([self.x, self.y], enemies, game_surface, dt)

            if self.attack_index != 4:

                # fade inside of player if on delay
                if pygame.time.get_ticks() - self.attacks[self.attack_index].delay_cooldown - self.attacks[self.attack_index].delay_bonus < self.attacks[self.attack_index].delay:
                    self.fade_faktor = 0.5
                else:
                    self.fade_faktor = 1


                if not self.attacks[self.attack_index].input(game_surface, display_surface):

                    if self.current_attack != self.attack_index:
                        if self.attacks_withought_switch:
                            self.attacks[self.attack_index].delay_bonus = 500
                            self.switch_state = True

                    if self.switch_state:
                        self.attacks_withought_switch = max(self.attacks_withought_switch - 1, 0)
                        if self.attacks_withought_switch == 0:
                            self.switch_state = False
                            self.attacks[self.attack_index].delay_bonus = 0

                    else:
                        self.attacks_withought_switch = min(self.attacks_withought_switch + 1, 4)

                    self.current_attack = self.attack_index

        # make sure player stays in arena
        if math.dist((self.x, self.y), (0, 0)) + self.rect.width + 1 > self.arena_radius: # +1 because magic
            pushback_direction = pygame.Vector2(-self.x, -self.y).normalize()
            pushback_amount = (math.dist((self.x, self.y), (0, 0)) + self.rect.width + 1) - self.arena_radius
            self.x += pushback_direction.x * pushback_amount
            self.y += pushback_direction.y * pushback_amount

        # manage positioning based on input
        self.rect.center = (self.x, self.y)


    def hit(self, damage, inicialisaord):
        if pygame.time.get_ticks() - self.invincibility_timer > self.invincibility_delay:
            self.invincibility_timer = pygame.time.get_ticks()
            self.health -= damage
            if self.health <= 0:
                self.health = 0
                self.alive = False



class Base_enemy():
    def __init__(self, pos:tuple):
        self.color = (230, 0, 0)
        self.outline = (255, 100, 100)
        self.darken_factor = 1
        self.size = 8
        self.rect = pygame.Rect((0, 0), (self.size, self.size))
        self.rect.center = pos
        self.x, self.y = pos
        self.speed = 15
        self.offset = [0, 0]
        self.particle_color = (222, 97, 20)

        self.max_health = 100
        self.health = self.max_health
        self.alive = True

        self.damage = 10

        self.knockback_dir = pygame.math.Vector2(0, 0)
        self.strenght = 0
        self.knockback_drag = 2
        self.game_surf = pygame.Surface((self.rect.width, self.rect.height))

        self.invincibility_delay = 400
        self.invincibility_timer = 0


        self.particles_list = []
        self.prev_player_pos = None

    def manage_particles(self, player_pos, dt):
        if self.prev_player_pos is None:
            self.prev_player_pos = player_pos

            # manage particles
        delete_list = []
        for particle in self.particles_list:
            if particle.update(dt):
                delete_list.append(particle)
            particle.loc[0] += - player_pos[0] + self.prev_player_pos[0]
            particle.loc[1] += - player_pos[1] + self.prev_player_pos[1]

        for particle in delete_list:
            self.particles_list.remove(particle)

        if player_pos[0] - self.prev_player_pos[0] or player_pos[1] - self.prev_player_pos[1]:
            self.prev_player_pos = player_pos

    def create_particles(self, part_pos):

        # create particles
        for i in range(10):
            self.particles_list.append(
                SplashParticle(list(part_pos), random.randint(5, 25), 2, random.randint(15, 30),
                               dir1=0, dir2=360, color=self.color, scndcolor=self.outline,
                               change_color=True))

    def move_toward_player(self, game_surface, dt, player):
        self.offset[0] -= player.x
        self.offset[1] -= player.y

        direction = pygame.Vector2(game_surface.get_width()/2 - self.rect.center[0], game_surface.get_height()/2 - self.rect.center[1])
        if direction.length() > 0: # !!!! has an edge-case, if enemy gets to the middle of the screen, it stops moving

            direction = direction.normalize()

            #move use floats for better precition
            self.x, self.y = self.x + direction.x * self.speed * dt + self.offset[0], self.y + direction.y * self.speed * dt + self.offset[1]

            # knockback
            if self.strenght > 0:

                self.x += self.knockback_dir.x * self.strenght * dt
                self.y += self.knockback_dir.y * self.strenght * dt
                self.strenght = max(self.strenght - self.knockback_drag, 0)

        else:
            print(self.offset)
            self.x += self.offset[0]
            self.y += self.offset[1]

            # knockback
            if self.strenght > 0:

                self.x += self.knockback_dir.x * self.strenght * dt
                self.y += self.knockback_dir.y * self.strenght * dt
                self.strenght = max(self.strenght - self.knockback_drag, 0)


        # actual move
        self.rect.center = (self.x, self.y)

    def update(self, game_surface, display_surface, dt, enemies, player):

        self.manage_particles((player.x, player.y), dt)

        if self.alive:
            self.game_surf = game_surface

            self.move_toward_player(game_surface, dt, player)
            self.offset = [player.x, player.y]

            rect = player.rect
            rect.center = (game_surface.get_width() / 2, game_surface.get_height() / 2)

            if circle_rect_collision(rect.center, rect.width, self.rect):
                player.hit(self.damage, self)
                self.hit(0, player)

            for enem in enemies:
                if not enem is self and enem.rect.colliderect(self.rect):
                    enem.hit(0, self)
                    self.hit(0, enem)

    def draw(self, game_surface, display_surface, offset):

        for particle in self.particles_list:
            particle.draw(game_surface)

        if self.alive:
            pygame.draw.rect(game_surface, darken_color(self.color, self.darken_factor), self.rect)
            pygame.draw.rect(game_surface, darken_color(self.outline, self.darken_factor), self.rect, 1)

        if DEBUG:
            pygame.draw.rect(game_surface, (255, 0, 0), self.rect, 1)

    def hit(self, damage, inicialisator):
        if self.alive:
            if isinstance(inicialisator, Base_enemy):
                self.knockback_dir = pygame.math.Vector2(-(inicialisator.x - self.x),-(inicialisator.y - self.y)).normalize()
                self.strenght = 30
            else:
                if pygame.time.get_ticks() - self.invincibility_timer > self.invincibility_delay or isinstance(inicialisator, Water_attack) or isinstance(inicialisator, Fire_attack):
                    self.invincibility_timer = pygame.time.get_ticks()
                    self.knockback_dir = pygame.math.Vector2(-(self.game_surf.get_width()/2 - self.x), -(self.game_surf.get_height()/2 - self.y)).normalize()
                    self.strenght = 60
                    self.alive = self.damage_self(damage)

    def damage_self(self, damage):
        self.health -= damage
        self.darken_factor = min(self.health / self.max_health + 0.1, 1)
        if self.health <= 0:
            self.create_particles((self.x, self.y))
            self.create_particles((self.x, self.y))
            return False
        self.create_particles((self.x, self.y))
        return True


class miniboi(Base_enemy):
    def __init__(self, pos:tuple):
        super().__init__(pos)
        self.max_health = 10
        self.health = self.max_health

        self.size = 3
        self.rect = pygame.Rect((0, 0), (self.size, self.size))

        self.color = 62, 39, 35
        self.outline = 62+ 60, 39+ 60, 35+60


class Walker_enemy(Base_enemy):
    def __init__(self, pos:tuple):
        super().__init__(pos)

class Runner_enemy(Base_enemy):
    def __init__(self, pos:tuple):
        super().__init__(pos)
        self.speed = 30
        self.max_health = 65
        self.health = self.max_health

        self.color = (250, 255, 250)
        self.outline = (0, 250, 0)
        self.size = 5
        self.rect = pygame.Rect((0, 0), (self.size, self.size))


class Shooter_enemy(Base_enemy):
    def __init__(self, pos:tuple):
        super().__init__(pos)
        self.shoot_radius = 50
        self.shooting = False
        self.shoot_timer = 0
        self.shoot_length = 1400
        self.health = self.max_health

        self.bullets = []  # format ..., [pos, dir], ...
        self.bullet_speed = 60
        self.bullet_size = 4

        self.original_speed = self.speed

        self.bullet_damage = 20
        self.projectile_color = (255, 100, 100)
        self.projectile_outline = (255, 30, 30)

        self.color = (79, 195, 247)
        self.outline = (130, 243, 255)
        self.size = 12
        self.rect = pygame.Rect((0, 0), (self.size, self.size))

    def update(self, game_surface, display_surface, dt, enemies, player):

        self.manage_particles((player.x, player.y), dt)

        if self.alive:

            if math.dist((game_surface.get_width()/2, game_surface.get_height()/2), self.rect.center) < self.shoot_radius and not self.shooting:
                self.speed = 3
                if pygame.time.get_ticks() - self.shoot_timer > self.shoot_length:
                    self.shoot(game_surface)
            else:
                self.speed = self.original_speed

            if pygame.time.get_ticks() - self.shoot_timer > self.shoot_length:
                self.shooting = False

            self.move_toward_player(game_surface, dt, player)

        rect = player.rect
        rect.center = (game_surface.get_width() / 2, game_surface.get_height() / 2)

        for bullet in self.bullets:
            bullet[0][0] = bullet[0][0] + bullet[1][0] * dt * self.bullet_speed + self.offset[0]
            bullet[0][1] = bullet[0][1] + bullet[1][1] * dt * self.bullet_speed + self.offset[1]
            if math.dist(bullet[0], rect.center) > 300:
                self.bullets.remove(bullet)
            if circle_rect_collision(bullet[0], self.bullet_size, rect):
                player.hit(self.bullet_damage, self)
                self.bullets.remove(bullet)

        self.offset = [player.x, player.y]

        if self.alive:

            if circle_rect_collision(rect.center, rect.width, self.rect):
                player.hit(self.damage, self)
                self.hit(0, player)

            for enem in enemies:
                if not enem is self and enem.rect.colliderect(self.rect):
                    enem.hit(0, self)
                    self.hit(0, enem)


    def draw(self, game_surface, display_surface, offset):

        for i in self.bullets:
            pygame.draw.circle(game_surface, self.projectile_color, i[0], self.bullet_size)
            pygame.draw.circle(game_surface, self.projectile_outline, i[0], self.bullet_size, 1)

        for particle in self.particles_list:
            particle.draw(game_surface)

        if self.alive:
            pygame.draw.rect(game_surface, darken_color(self.color, self.darken_factor), self.rect)
            pygame.draw.rect(game_surface, darken_color(self.outline, self.darken_factor), self.rect, 1)

        if DEBUG:
            pygame.draw.rect(game_surface, (255, 0, 0), self.rect, 1)





        if DEBUG:
            pygame.draw.rect(game_surface, (255, 0, 0), self.rect, 1)
            pygame.draw.circle(game_surface, (255, 0, 0), self.rect.center, self.shoot_radius, 1)
            for bullet in self.bullets:
                pygame.draw.circle(game_surface, (255, 0, 0), bullet[0], self.bullet_size, 1)

    def shoot(self, game_surface):
        self.shooting = True
        self.shoot_timer = pygame.time.get_ticks()

        bullet_direction = pygame.Vector2(game_surface.get_width()/2 - self.rect.center[0], game_surface.get_height()/2 - self.rect.center[1]).normalize()

        self.bullets.append([list(self.rect.center), bullet_direction])


class Big_enemy(Base_enemy):
    def __init__(self, pos:tuple):
        super().__init__(pos)
        self.speed = 10
        self.max_health = 300
        self.health = self.max_health

        self.damage = 20

        self.color = 62, 39, 35
        self.outline = 62+ 60, 39+ 60, 35+60
        self.size = 15
        self.rect = pygame.Rect((0, 0), (self.size, self.size))

    def draw(self, game_surface, display_surface, offset):

        for particle in self.particles_list:
            particle.draw(game_surface)

        if self.alive:
            pygame.draw.rect(game_surface, darken_color(self.color, self.darken_factor), self.rect)
            pygame.draw.rect(game_surface, darken_color(self.outline, self.darken_factor), self.rect, 1)

        if DEBUG:
            pygame.draw.rect(game_surface, (255, 0, 0), self.rect, 1)

class Laser_enemy(Base_enemy):
    def __init__(self, pos:tuple):
        super().__init__(pos)
        self.speed = 20
        self.health = 50
        self.health = self.max_health

        self.laser_timer = 0
        self.laser_delay = 0
        self.shooting = False
        self.dir_vector = pygame.Vector2(0, 0)

        self.pre_shoot_timer = 0
        self.pre_shoot_delay = 800

        self.charging = False
        self.shoot_offset = (0, 0)

        self.laser_damage = 35

        self.shoot_radius = 50

        self.original_speed = self.speed

        self.viz_frames = 0
        self.laser_color = (250, 0, 0)
        self.inside_color = (255, 250, 250)

        self.color = (0, 250, 0)
        self.outline = (250, 255, 250)
        self.size = 10
        self.rect = pygame.Rect((0, 0), (self.size, self.size))

    def update(self, game_surface, display_surface, dt, enemies, player):

        self.manage_particles((player.x, player.y), dt)

        if self.alive:

            if math.dist((game_surface.get_width()/2, game_surface.get_height()/2), self.rect.center) < self.shoot_radius or self.charging:
                self.speed = 0
                if pygame.time.get_ticks() - self.laser_timer > self.laser_delay:
                    if not self.charging:
                        self.dir_vector = pygame.Vector2(
                            (game_surface.get_width() / 2 - self.rect.centerx),
                            game_surface.get_height() / 2 - self.rect.centery).normalize()

                        self.pre_shoot_timer = pygame.time.get_ticks()
                    self.charging = True
                    if pygame.time.get_ticks() - self.pre_shoot_timer > self.pre_shoot_delay:
                        self.shoot(game_surface)
                else:
                    self.charging = False
            else:
                if not self.charging:
                    self.speed = self.original_speed


            self.move_toward_player(game_surface, dt, player)


            self.offset = [player.x, player.y]

            # hitting

            rect = player.rect
            rect.center = (game_surface.get_width() / 2, game_surface.get_height() / 2)

            if self.viz_frames:
                if polygon_rect_collision((self.rect.center, (self.rect.centerx + self.dir_vector[0] * 200, self.rect.centery + self.dir_vector[1] * 200), self.rect.center), rect):
                    player.hit(self.laser_damage, self)

            if circle_rect_collision(rect.center, rect.width, self.rect):
                player.hit(self.damage, self)
                self.hit(0, player)

            for enem in enemies:
                if not enem is self and enem.rect.colliderect(self.rect):
                    enem.hit(0, self)
                    self.hit(0, enem)




    def draw(self, game_surface, display_surface, offset):

        for particle in self.particles_list:
            particle.draw(game_surface)

        if self.alive:
            if self.charging:
                pygame.draw.line(game_surface, self.laser_color, self.rect.center, (self.rect.centerx + self.dir_vector[0] * 200, self.rect.centery + self.dir_vector[1] * 200), 1)

            if self.viz_frames > 0:
                self.viz_frames -= 1
                pygame.draw.line(game_surface, self.laser_color, self.rect.center, (self.rect.centerx + self.dir_vector[0] * 200, self.rect.centery + self.dir_vector[1] * 200), 3)
                pygame.draw.line(game_surface, self.inside_color, self.rect.center, (self.rect.centerx + self.dir_vector[0] * 200, self.rect.centery + self.dir_vector[1] * 200), 1)

            pygame.draw.rect(game_surface, darken_color(self.color, self.darken_factor), self.rect)
            pygame.draw.rect(game_surface, darken_color(self.outline, self.darken_factor), self.rect, 1)
            rect = pygame.Rect((0, 0), (2, 2))
            rect.center = self.rect.center
            pygame.draw.rect(game_surface, darken_color(self.outline, self.darken_factor), rect, 2)


        if DEBUG:
            pygame.draw.rect(game_surface, (255, 0, 0), self.rect, 1)
            pygame.draw.circle(game_surface, (255, 0, 0), self.rect.center, self.shoot_radius, 1)

    def shoot(self, game_surface):
        self.laser_timer = pygame.time.get_ticks()
        self.pre_shoot_timer = pygame.time.get_ticks()
        self.laser_delay = 2000
        self.viz_frames = 30


class Button():
    def __init__(self, x, y, text, font):

        self.font = font
        self.text = text
        self.text_surface = font.render(self.text, False, (0, 0, 0))
        self.padding = 4

        self.surface = pygame.Surface((self.text_surface.get_width() + self.padding * 2, self.text_surface.get_height() + self.padding * 2))

        self.rect = self.surface.get_rect()
        self.rect.center = x, y

        self.color = (200, 100, 100)
        self.hover_color = (200, 150, 150)
        self.outline_color = (0, 0, 0)


    def manage(self, blit_surface, scalar=1, just_clicked=False):

        return_val = False
        self.surface.fill(self.color)

        scaled_rect = pygame.Rect(self.rect.x * scalar, self.rect.y * scalar, self.rect.width * scalar, self.rect.height * scalar)

        if scaled_rect.collidepoint(pygame.mouse.get_pos()):
            self.surface.fill(self.hover_color)
            if just_clicked:                 # <-- was pygame.mouse.get_pressed()[0]
                return_val = self.clic()

        self.surface.blit(self.text_surface, (self.padding, self.padding))

        pygame.draw.rect(self.surface, self.outline_color, (0, 0, self.rect.width, self.rect.height), 2)

        blit_surface.blit(self.surface, (self.rect.x, self.rect.y))

        return return_val

    def clic(self):
        return True
