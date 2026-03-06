import sys
import json
from time import sleep
from datetime import datetime
import pygame

from settings import Settings
from game_stats import GameStats
from scoreboard import Scoreboard
from button import Button
from ship import Ship
from bullet import Bullet
from alien import Alien


class AlienInvasion:
    """Classe geral para gerenciar ativos e comportamento do jogo"""

    def __init__(self):
        """Inicializa o jogo e sobe suas funcionalidades"""
        pygame.init()
        pygame.mixer.init()

        self.game_active = False
        self.typing_name = False  # Estado para saber se o jogador está digitando o nome
        self.player_name = ""  # Variável para guardar o nome digitado

        # Carrega os Sons do jogo
        self.shoot_sound = pygame.mixer.Sound('sons/Laser_Nave.wav')
        self.explosion_sound = pygame.mixer.Sound('sons/Explosao.wav')
        self.ship_explosion_sound = pygame.mixer.Sound('sons/Explosao_Nave.wav')

        self.clock = pygame.time.Clock()
        self.settings = Settings()
        self.screen = pygame.display.set_mode(
            (self.settings.screen_width, self.settings.screen_height))

        pygame.display.set_caption("Alien Invasion - Top 5")

        self.stats = GameStats(self)
        self.sb = Scoreboard(self)

        self.ship = Ship(self)
        self.bullets = pygame.sprite.Group()
        self.aliens = pygame.sprite.Group()

        self._create_fleet()

        self.play_button = Button(self, msg="Clique para iniciar")

    def _create_fleet(self):
        """Cria a frota de alienígenas"""
        alien = Alien(self)
        alien_width, alien_height = alien.rect.size

        available_space_x = self.settings.screen_width - (2 * alien_width)
        number_aliens_x = available_space_x // (2 * alien_width)

        ship_height = self.ship.rect.height
        available_space_y = (self.settings.screen_height - (3 * alien_height) - ship_height)
        number_rows = available_space_y // (2 * alien_height)

        for row_number in range(number_rows):
            for alien_number in range(number_aliens_x):
                self._create_alien(alien_number, row_number)

    def _create_alien(self, alien_number, row_number):
        alien = Alien(self)
        alien_width, alien_height = alien.rect.size
        alien.x = alien_width + 2 * alien_width * alien_number
        alien.rect.x = alien.x
        alien.rect.y = alien_height + 2 * alien_height * row_number
        self.aliens.add(alien)

    def _check_fleet_edges(self):
        for alien in self.aliens.sprites():
            if alien.check_edges():
                self._change_fleet_direction()
                break

    def _change_fleet_direction(self):
        for alien in self.aliens.sprites():
            alien.rect.y += self.settings.fleet_drop_speed
        self.settings.fleet_direction *= -1

    def run_game(self):
        """Inicia o loop principal do jogo"""
        while True:
            self._check_events()

            if self.game_active:
                self.ship.update()
                self._update_bullets()
                self._update_aliens()

            self._update_screen()
            self.clock.tick(60)

    def _check_events(self):
        """Responde as teclas pressionadas e a eventos de mouse"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()

            # Se estiver digitando o nome, captura as letras
            elif self.typing_name and event.type == pygame.KEYDOWN:
                self._check_input_name(event)

            # Se o jogo estiver rodando normal
            elif self.game_active:
                if event.type == pygame.KEYDOWN:
                    self._check_keydown_events(event)
                elif event.type == pygame.KEYUP:
                    self._check_keyup_events(event)

            # Se não estiver jogando e nem digitando (Menu)
            elif not self.game_active and not self.typing_name:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    mouse_pos = pygame.mouse.get_pos()
                    self._check_play_button(mouse_pos)
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_c:
                    self._start_game()
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_q:
                    sys.exit()

    def _check_input_name(self, event):
        """Gerencia a digitação do nome do jogador"""
        if event.key == pygame.K_RETURN:
            # Ao pressionar Enter, salva o recorde
            self._save_high_score()
            self.typing_name = False
            self.player_name = ""
            pygame.mouse.set_visible(True)
        elif event.key == pygame.K_BACKSPACE:
            self.player_name = self.player_name[:-1]
        else:
            # Limita o nome a 10 caracteres e apenas letras/números
            if len(self.player_name) < 10 and event.unicode.isprintable():
                self.player_name += event.unicode

    def _save_high_score(self):
        """Salva a pontuação na lista e grava no arquivo"""
        date_str = datetime.now().strftime("%d/%m/%Y")

        new_entry = {
            'score': self.stats.score,
            'name': self.player_name if self.player_name else "Anônimo",
            'date': date_str
        }

        # Adiciona o novo recorde
        self.stats.high_scores.append(new_entry)

        # Ordena a lista (maior pontuação primeiro)
        self.stats.high_scores.sort(key=lambda x: x['score'], reverse=True)

        # Mantém apenas os top 5
        self.stats.high_scores = self.stats.high_scores[:5]

        # Atualiza o high_score atual (o maior de todos)
        if self.stats.high_scores:
            self.stats.high_score = self.stats.high_scores[0]['score']
            self.sb.prep_high_score()

        # Grava no arquivo JSON
        with open('highscore.json', 'w') as f:
            json.dump(self.stats.high_scores, f)

    def _check_play_button(self, mouse_pos):
        button_clicked = self.play_button.rect.collidepoint(mouse_pos)
        if button_clicked and not self.game_active and not self.typing_name:
            self._start_game()

    def _start_game(self):
        self.settings.initialize_dynamic_settings()
        self.stats.reset_stats()
        self.game_active = True

        self.sb.prep_score()
        self.sb.prep_level()
        self.sb.prep_ships()

        self.aliens.empty()
        self.bullets.empty()

        self._create_fleet()
        self.ship.center_ship()

        pygame.mouse.set_visible(False)

    def _check_keydown_events(self, event):
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = True
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = True
        elif event.key == pygame.K_q:
            sys.exit()
        elif event.key == pygame.K_SPACE:
            self._fire_bullet()

    def _check_keyup_events(self, event):
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = False
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = False

    def _fire_bullet(self):
        if len(self.bullets) < self.settings.bullets_allowed:
            new_bullet = Bullet(self)
            self.bullets.add(new_bullet)
            self.shoot_sound.play()

    def _update_bullets(self):
        self.bullets.update()
        for bullet in self.bullets.copy():
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)
        self._check_bullet_alien_collisions()

    def _check_bullet_alien_collisions(self):
        collisions = pygame.sprite.groupcollide(
            self.bullets, self.aliens, True, True)

        if collisions:
            self.explosion_sound.play()
            for aliens in collisions.values():
                self.stats.score += self.settings.alien_points * len(aliens)
            self.sb.prep_score()
            self.sb.check_high_score()

        if not self.aliens:
            self.bullets.empty()
            self._create_fleet()
            self.settings.increase_speed()
            self.stats.level += 1
            self.sb.prep_level()

    def _check_aliens_bottom(self):
        for alien in self.aliens.sprites():
            if alien.rect.bottom >= self.settings.screen_height:
                self._ship_hit()
                break

    def _update_aliens(self):
        self._check_fleet_edges()
        self.aliens.update()
        if pygame.sprite.spritecollideany(self.ship, self.aliens):
            self._ship_hit()
        self._check_aliens_bottom()

    def _ship_hit(self):
        if self.stats.ships_left > 0:
            self.stats.ships_left -= 1
            self.sb.prep_ships()
            self.ship_explosion_sound.play()
            self.bullets.empty()
            self.aliens.empty()
            self._create_fleet()
            self.ship.center_ship()
            sleep(0.5)
        else:
            self.game_active = False

            # Verifica se entrou no TOP 5
            # Se tiver menos de 5 records OU a pontuação for maior que o último do top 5
            lowest_score = 0
            if len(self.stats.high_scores) >= 5:
                lowest_score = self.stats.high_scores[-1]['score']

            if len(self.stats.high_scores) < 5 or self.stats.score > lowest_score:
                self.typing_name = True
                self.player_name = ""
            else:
                pygame.mouse.set_visible(True)

    def _draw_top_5(self):
        """Desenha a lista de recordes na tela inicial"""
        font_title = pygame.font.SysFont(None, 50)
        font_list = pygame.font.SysFont(None, 36)

        # Título
        title_img = font_title.render("TOP 5 JOGADORES", True, (0, 100, 0))
        title_rect = title_img.get_rect(center=(self.settings.screen_width // 2, 250))
        self.screen.blit(title_img, title_rect)

        # Lista
        start_y = 300
        if not self.stats.high_scores:
            msg = font_list.render("Nenhum recorde ainda...", True, (100, 100, 100))
            self.screen.blit(msg, (self.settings.screen_width // 2 - 120, start_y))

        for i, entry in enumerate(self.stats.high_scores):
            text = f"{i + 1}. {entry['name']} - {entry['score']:,} pts - {entry['date']}"
            score_img = font_list.render(text, True, (60, 60, 60))
            score_rect = score_img.get_rect(center=(self.settings.screen_width // 2, start_y + i * 40))
            self.screen.blit(score_img, score_rect)

    def _draw_input_name(self):
        """Desenha a caixa de entrada de nome"""
        font = pygame.font.SysFont(None, 60)

        # Texto Informativo
        info_img = font.render("NOVO RECORDE!", True, (200, 0, 0))
        info_rect = info_img.get_rect(center=(self.settings.screen_width // 2, 300))
        self.screen.blit(info_img, info_rect)

        prompt_img = font.render("Digite seu nome: " + self.player_name, True, (0, 0, 0))
        prompt_rect = prompt_img.get_rect(center=(self.settings.screen_width // 2, 400))
        self.screen.blit(prompt_img, prompt_rect)

        small_font = pygame.font.SysFont(None, 30)
        help_img = small_font.render("(Pressione ENTER para salvar)", True, (100, 100, 100))
        help_rect = help_img.get_rect(center=(self.settings.screen_width // 2, 450))
        self.screen.blit(help_img, help_rect)

    def _update_screen(self):
        """Atualiza as imagens na tela e mude para a nova tela"""
        self.screen.fill(self.settings.bg_color)

        for bullet in self.bullets.sprites():
            bullet.draw_bullet()
        self.ship.blitme()
        self.aliens.draw(self.screen)

        self.sb.show_score()

        # Lógica de telas
        if self.typing_name:
            # Tela de digitar nome
            self._draw_input_name()
        elif not self.game_active:
            # Menu Inicial com Botão e Top 5
            self.play_button.draw_button()
            self._draw_top_5()

        pygame.display.flip()


if __name__ == '__main__':
    ai = AlienInvasion()
    ai.run_game()
