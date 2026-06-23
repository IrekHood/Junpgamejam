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
fade_surface = display_surface.copy()
fade_surface.fill((15, 3, 33))
fade_surface.set_alpha(0)
clock = pygame.time.Clock()
running = True
dt = 0

# load sprites
disc_sprite = pygame.image.load('assets/disc.png')
cover_radius = 47/2

enemy_sprite = pygame.image.load('assets/enemy.png')
enemy_speed_sprite = pygame.image.load('assets/enemy_speed.png')
enemy_shooter_sprite = pygame.image.load('assets/enemy_shooter.png')
enemy_sniper_sprite = pygame.image.load('assets/enemy_sniper.png')
enemy_big_sprite = pygame.transform.scale_by(pygame.image.load('assets/enemy_big.png'), 2)

map_sprite = pygame.image.load('assets/map.png')

tutorial_sprite = pygame.image.load('assets/tutorial.png')

# handeling the cover
Disc = Ability_dile(disc_sprite, cover_radius)

# player
Player = Player(Disc)


# fonts
font = pygame.font.Font('fonts/PIXY.ttf', 9)

#enemies
enemy_list = []

# map
Map = Map(map_sprite, 0)

# game variables

current_level = 1
tutorial = False
clicking = False




# game_state

game_states = 0

# 0 = menu
menu_transition_timer = -5001
map_scaleup = 15
# 0 = main menu
# 1 = game
gamein_transition_timer = -5000
gamein_transition_delay = 2000

# 2 = pause menu
# 3 = level transtition
level_transition_timer = 0
level_transition_delay = 7000
# 4 = end screen
# 5 = settings

# have to add switching between modes

# buttons
# menu_buttons

Button_play = Button(game_surface.get_width()/2, game_surface.get_height()/2 - 25, "start game", font)
Button_continue = Button(game_surface.get_width()/2, game_surface.get_height()/2 - 25, "continue", font)

Button_quit = Button(game_surface.get_width()/2, game_surface.get_height()/2 + 25, "quit game", font)

Button_settings = Button(game_surface.get_width()/2, game_surface.get_height()/2, "settings", font)

#pause buttons
Button_resume = Button(game_surface.get_width()/2, game_surface.get_height()/2 - 20, "resume", font)

Button_to_menu = Button(game_surface.get_width()/2, game_surface.get_height()/2 + 20, "menu", font)

while running:
    # poll for events

    # pygame.QUIT event means the user clicked X to close your window
    events = pygame.event.get()
    for event in events:
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            if event.key == pygame.K_RIGHT:
                game_states = game_states + 1
                level_transition_timer = pygame.time.get_ticks()
                if game_states > 3:
                    game_states = 0
        if event.type == pygame.VIDEORESIZE:
            fade_surface = display_surface.copy()
            fade_surface.fill((0, 0, 0))

    mouse_down = pygame.mouse.get_pressed()[0]
    just_clicked = mouse_down and not clicking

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

    # main menu
    if game_states == 0:
        game_surface.fill((15, 3, 33))
        scaled_map_surface = pygame.transform.scale_by(map_sprite, mult / map_scaleup)
        game_surface.blit(scaled_map_surface, (game_surface.get_width()/2 - scaled_map_surface.get_width()/2, game_surface.get_height()/2 - scaled_map_surface.get_height()/2))

        if pygame.time.get_ticks() - menu_transition_timer > 2600 and map_scaleup != mult:
            if current_level > 1:
                if Button_continue.manage(game_surface, mult, just_clicked):
                    menu_transition_timer = pygame.time.get_ticks()
            else:
                if Button_play.manage(game_surface, mult, just_clicked):
                    menu_transition_timer = pygame.time.get_ticks()
            if Button_quit.manage(game_surface, mult, just_clicked):
                running = False
            if Button_settings.manage(game_surface, mult, just_clicked):
                game_states = 3
        else:
            map_scaleup = max(14 - 15 * ((pygame.time.get_ticks() - menu_transition_timer) / 2000), mult)
            if map_scaleup == mult:
                if tutorial:
                    game_states = 1
                    map_scaleup = 15
                else:
                    game_surface.blit(tutorial_sprite, (0, 0))
                    if check_any_button(events):
                        tutorial = True
                        game_states = 3
                        map_scaleup = 15


    # game
    if game_states == 1:
        # fill the screen with a color to wipe away anything from last frame
        game_surface.fill((15, 3, 33))
        if current_level > 1:
            if fade_surface.get_alpha() > 0 and pygame.time.get_ticks() - gamein_transition_timer < gamein_transition_delay:
                gamein_transition_timer = pygame.time.get_ticks()

            if pygame.time.get_ticks() - gamein_transition_timer < gamein_transition_delay:
                fade_surface.set_alpha(255 - 255 * ((pygame.time.get_ticks() - gamein_transition_timer) / gamein_transition_delay))
            else:
                fade_surface.set_alpha(0)


        # Update ------------------------------------------------------------------------------------------------------------------------
        Disc.update(game_surface, display_surface)
        Player.update(game_surface, display_surface, dt, enemy_list)
        Map.update(Player.rect.center)
        for enemy in enemy_list:
            enemy.update(game_surface, display_surface, dt, enemy_list, Player)


        # render ------------------------------------------------------------------------------------------------------------------------
        Map.draw(game_surface)
        for enemy in enemy_list:
            enemy.draw(game_surface, display_surface, Player.rect.center)
        Player.draw(game_surface, display_surface)
        Disc.draw(game_surface, display_surface)


    # pause menu
    if game_states == 2:
        if Button_resume.manage(game_surface, mult, just_clicked):
            game_states = 1

        if Button_to_menu.manage(game_surface, mult, just_clicked):
            game_states = 0

    # transition between_levels
    if game_states == 3:
        if pygame.time.get_ticks() - level_transition_timer < level_transition_delay:
            if pygame.time.get_ticks() - level_transition_timer < level_transition_delay - 3600: # fade to inbetween
                fade_surface.set_alpha(255 * (pygame.time.get_ticks() - level_transition_timer) / (level_transition_delay - 3500))
            else:
                game_surface.fill((15, 3, 33))
                if fade_surface.get_alpha() > 200:
                    scaled_surface.fill((15, 3, 33))
                fade_surface.set_alpha(0)

                # draw the map

                pygame.draw.line(game_surface, (100, 100, 100), (game_surface.get_width()/2 - 13 - 40, game_surface.get_height()/2 + 2), (game_surface.get_width()/2 + 13 + 40, game_surface.get_height()/2 + 2), 3)

                if current_level == 1:
                    pygame.draw.line(game_surface, OUTLINE_COLOR,
                                     (game_surface.get_width() / 2 - 13 - 40, game_surface.get_height() / 2 + 2),
                                     (game_surface.get_width() / 2 - 13 - 20, game_surface.get_height() / 2 + 2), 3)

                if current_level == 2:
                    pygame.draw.line(game_surface, OUTLINE_COLOR,
                                     (game_surface.get_width() / 2 - 13 - 40, game_surface.get_height() / 2 + 2),
                                     (game_surface.get_width() / 2 + 13 + 20, game_surface.get_height() / 2 + 2), 3)
                if current_level == 3:
                    pygame.draw.line(game_surface, OUTLINE_COLOR,
                                     (game_surface.get_width() / 2 - 13 - 40, game_surface.get_height() / 2 + 2),
                                     (game_surface.get_width() / 2 + 13 + 40, game_surface.get_height() / 2 + 2), 3)

                pygame.draw.rect(game_surface, (0, 255, 0), (game_surface.get_width()/2 - 13 - 25 - 40, game_surface.get_height()/2 - 10, 25, 25))
                pygame.draw.rect(game_surface, OUTLINE_COLOR, (game_surface.get_width()/2 - 13 - 25 - 40, game_surface.get_height()/2 - 10, 25, 25), 3)

                if current_level >= 2:
                    pygame.draw.rect(game_surface, (0, 255, 0), (game_surface.get_width() / 2 - 13, game_surface.get_height() / 2 - 10, 25, 25))
                    pygame.draw.rect(game_surface, OUTLINE_COLOR,
                                     (game_surface.get_width() / 2 - 13, game_surface.get_height() / 2 - 10, 25, 25), 3)
                else:
                    pygame.draw.rect(game_surface, (255, 0, 0), (game_surface.get_width() / 2 - 13, game_surface.get_height() / 2 - 10, 25, 25))
                    pygame.draw.rect(game_surface, (100, 100, 100),
                                     (game_surface.get_width() / 2 - 13, game_surface.get_height() / 2 - 10, 25, 25), 3)


                if current_level == 3:
                    pygame.draw.rect(game_surface, (0, 255, 0), (game_surface.get_width()/2 + 13 + 40, game_surface.get_height()/2 - 10, 25, 25))
                    pygame.draw.rect(game_surface, OUTLINE_COLOR, (game_surface.get_width()/2 + 13 + 40, game_surface.get_height()/2 - 10, 25, 25), 3)
                else:
                    pygame.draw.rect(game_surface, (255, 0, 0), (game_surface.get_width()/2 + 13 + 40, game_surface.get_height()/2 - 10, 25, 25))
                    pygame.draw.rect(game_surface, (100, 100, 100), (game_surface.get_width()/2 + 13 + 40, game_surface.get_height()/2 - 10, 25, 25), 3)
        else:
            current_level += 1
            game_states = 1
            fade_surface.set_alpha(255)

    # end screen
    if game_states == 4:
        game_surface.fill((0, 0, 0))

        # add end screen

        if check_any_button(events):
            game_states = 0
            current_level = 1
    # blit the surface, so the middle is always in the middle
    display_surface.blit(scaled_surface, dest)
    display_surface.blit(fade_surface, (0, 0))
    # render onto te scaled surface






    # flip() the display to put your work on screen
    pygame.display.flip()

    clicking = mouse_down
    dt = clock.tick(60) / 1000

pygame.quit()