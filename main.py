import pygame
import math
from functions import *
from classes import *
from constants import *


# surface managers
game_surface = pygame.Surface((192, 108))
scaled_surface = pygame.surface

# pygame setup
pygame.init()
display_surface = pygame.display.set_mode((pygame.display.get_desktop_sizes()[0][0]/3, pygame.display.get_desktop_sizes()[0][1]/3), pygame.RESIZABLE)  #1st monitor
clock = pygame.time.Clock()
running = True
dt = 0

# load sprites
disc_sprite = pygame.image.load('assets/circle.png')
cover_radius = 32

player_sprite = pygame.image.load('assets/player.png')

enemy_sprite = pygame.image.load('assets/enemy.png')
enemy_speed_sprite = pygame.image.load('assets/enemy_speed.png')
enemy_shooter_sprite = pygame.image.load('assets/enemy_shooter.png')
enemy_sniper_sprite = pygame.image.load('assets/enemy_sniper.png')
enemy_big_sprite = pygame.transform.scale_by(pygame.image.load('assets/enemy_big.png'), 2)

map_sprite = pygame.image.load('assets/map.png')

# handeling the cover
Disc = Ability_dile(disc_sprite, cover_radius)

# player
Player = Player(player_sprite, Disc)

#enemies
enemy_list = [Walker_enemy((20, 20), enemy_sprite),
              Runner_enemy((60, 10), enemy_speed_sprite),
              Shooter_enemy((10, 50), enemy_shooter_sprite),
              Big_enemy((100, 100), enemy_big_sprite),
              Laser_enemy((150, 100), enemy_sniper_sprite)]

# map
Map = Map(map_sprite, 0)

# have to add switching between modes

while running:
    # poll for events

    # pygame.QUIT event means the user clicked X to close your window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

    # fill the screen with a color to wipe away anything from last frame
    game_surface.fill("purple")


    # Update ------------------------------------------------------------------------------------------------------------------------
    Disc.update(game_surface, display_surface)
    Player.update(game_surface, display_surface, dt, enemy_list)
    Map.update(Player.rect.center)
    for enemy in enemy_list:
        enemy.update(game_surface, display_surface, dt, enemy_list, Player)


    # render ------------------------------------------------------------------------------------------------------------------------
    Map.draw(game_surface)
    Disc.draw(game_surface, display_surface)
    Player.draw(game_surface, display_surface)
    for enemy in enemy_list:
        enemy.draw(game_surface, display_surface, Player.rect.center)




    # calculate how much to stretch the game surface to fit the entirety of the display surface
    mult_x = display_surface.get_width() / game_surface.get_width()
    mult_y = display_surface.get_height() / game_surface.get_height()
    dest = (0, 0)
    mult = 0
    if mult_x > mult_y:
        mult = mult_x
    else:
        mult = mult_y

    # apply stretching

    scaled_surface = pygame.transform.scale_by(game_surface, mult)

    if mult_x > mult_y:
        dest = (0, (display_surface.get_height() - scaled_surface.get_height())/2)
    else:
        dest = ((display_surface.get_width() - scaled_surface.get_width())/2, 0)

    # blit the surface, so the middle is alwais in the middle
    display_surface.blit(scaled_surface, dest)

    # flip() the display to put your work on screen
    pygame.display.flip()

    dt = clock.tick(60) / 1000

pygame.quit()