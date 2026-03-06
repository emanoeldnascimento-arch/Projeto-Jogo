import pygame.font

class Button:
    """Classe para criar botões para o jogo"""
    def __init__(self, ai_game, msg):
        """Inicializa os atributos do botão"""
        self.screen = ai_game.screen
        self.screen_rect = self.screen.get_rect()

        # Define as dimensões e propriedades do botão
        self.width, self.height = 300, 50
        self.button_color = (0, 135, 0)
        self.text_color = (255, 255, 255)

        # Cria fontes
        self.normal_font = pygame.font.SysFont(None, 48)
        self.special_font = pygame.font.SysFont(None, 48)
        self.special_font.set_underline(True)

        # Cria o objeto rect do botão e o centraliza
        self.rect = pygame.Rect(0, 0, self.width, self.height)
        self.rect.center = self.screen_rect.center

        # Prepara a mensagem do botão
        self._prep_msg(msg)

    def _prep_msg(self, msg):
        """Transforma msg em imagem renderizada com 'c' sublinhado"""
        # Verifica se msg não está vazio para evitar erro de indice
        if not msg:
            return

        first_letter = msg[0]   # 'c'
        rest = msg[1:]          # 'lique...'

        # Renderiza o 'c' com sublinhado
        self.j_image = self.special_font.render(first_letter, True, self.text_color, self.button_color)
        # Renderiza o resto com fonte normal
        self.ogar_image = self.normal_font.render(rest, True, self.text_color, self.button_color)

        # Rects
        self.j_rect = self.j_image.get_rect()
        self.ogar_rect = self.ogar_image.get_rect()

        # Posição: centraliza o botão e os textos dentro dele
        total_width = self.j_rect.width + self.ogar_rect.width
        start_x = self.rect.centerx - (total_width // 2)

        self.j_rect.left = start_x
        self.j_rect.centery = self.rect.centery

        self.ogar_rect.left = self.j_rect.right
        self.ogar_rect.centery = self.rect.centery

    def draw_button(self):
        """Desenha o botão e o texto"""
        self.screen.fill(self.button_color, self.rect)
        if hasattr(self, 'j_image') and hasattr(self, 'ogar_image'):
            self.screen.blit(self.j_image, self.j_rect)
            self.screen.blit(self.ogar_image, self.ogar_rect)