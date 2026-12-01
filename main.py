import pygame
import time

# Inicializace
pygame.init()
pygame.mixer.init()

# Načtení hudby
pygame.mixer.music.load("songs/ceeyamusic-ceeya-tierversuche-prod-by-lexnour-221559.mp3")
pygame.mixer.music.set_volume(1.0)

# Spuštění přehrávánírr
pygame.mixer.music.play()

print("Přehrávám hnědý šum...")

running = True
paused = False

while running:

    for event in pygame.event.get():

        if event.type == pygame.KEYDOWN:

            # R = opakovat od začátku
            if event.key == pygame.K_r:
                pygame.mixer.music.play()
                paused = False
                print("Přehrávám znovu!")

            # Mezerník = pauza / pokračování
            elif event.key == pygame.K_SPACE:
                if paused:
                    pygame.mixer.music.unpause()
                    paused = False
                    print("Pokračuji...")
                else:
                    pygame.mixer.music.pause()
                    paused = True
                    print("Pozastaveno.")

            # ESC = ukončit
            elif event.key == pygame.K_ESCAPE:
                running = False

    time.sleep(0.05)

pygame.mixer.music.stop()
pygame.quit()