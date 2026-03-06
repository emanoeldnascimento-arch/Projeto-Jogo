import json


class GameStats:
    """Armazena as estatísticas do Alien Invasion."""

    def __init__(self, ai_game):
        """Inicializa as estatísticas."""
        self.settings = ai_game.settings
        self.reset_stats()

        # Carrega a lista de high scores
        self.high_scores = self.load_high_scores()

        # O recorde atual (para exibir no topo da tela durante o jogo)
        # Pega o maior score da lista, ou 0 se a lista estiver vazia
        if self.high_scores:
            self.high_score = self.high_scores[0]['score']
        else:
            self.high_score = 0

    def load_high_scores(self):
        """Carrega a lista de melhores pontuações do arquivo."""
        try:
            with open('highscore.json') as f:
                data = json.load(f)
                # Garante que é uma lista
                if isinstance(data, list):
                    return data
                else:
                    return []
        except (FileNotFoundError, json.decoder.JSONDecodeError):
            return []

    def reset_stats(self):
        """Inicializa as estatísticas que podem mudar durante o jogo."""
        self.ships_left = self.settings.ship_limit
        self.score = 0
        self.level = 1