from typing import Optional, Tuple, TYPE_CHECKING
from players.base_player import Player

if TYPE_CHECKING:
    from game_logic import TicTacToe

class HumanPlayer(Player):
    """Human player - moves come from GUI interaction"""

    def __init__(self, player_number: int) -> None:
        super().__init__(player_number)
        self.pending_move: Optional[Tuple[int, int]] = None

    def set_move(self, row: int, col: int) -> None:
        """Called by GUI when human clicks on a square"""
        self.pending_move = (row, col)

    def get_move(self, game: 'TicTacToe') -> Optional[Tuple[int, int]]:
        """Returns the pending move """
        move = self.pending_move
        self.pending_move = None
        return move

    def has_pending_move(self) -> bool:
        """Check if the human has made a move"""
        return self.pending_move is not None
