import random
from typing import Optional, Tuple, TYPE_CHECKING
from players.base_player import Player

if TYPE_CHECKING:
    from game_logic import TicTacToe

class RandomPlayer(Player):
    """AI that plays random legal moves"""

    def get_move(self, game: 'TicTacToe') -> Optional[Tuple[int, int]]:
        """Choose a random legal move"""
        legal_moves = game.get_legal_moves()
        if legal_moves:
            return random.choice(legal_moves)
        return None
