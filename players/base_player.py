from typing import Optional, Tuple, TYPE_CHECKING

if TYPE_CHECKING:
    from game_logic import TicTacToe

class Player:
    """Base class for all player types"""

    def __init__(self, player_number: int) -> None:
        """
        Initialize player

        Args:
            player_number: 1 or 2, representing which player this is
        """
        self.player_number: int = player_number

    def get_move(self, game: 'TicTacToe') -> Optional[Tuple[int, int]]:
        """
        Get the next move for this player

        Args:
            game: TicTacToe game instance

        Returns:
            (row, col) tuple representing the move, or None if no valid move
        """
        raise NotImplementedError("Subclasses must implement get_move()")

    def __str__(self) -> str:
        return f"{self.__class__.__name__} (Player {self.player_number})"
