from typing import Optional, Tuple, TYPE_CHECKING

if TYPE_CHECKING:
    from game_logic import TicTacToe

class RLPlayer:
    """Base class for all RLplayer types"""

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

    def learn(self, reward: float) -> None:
        """
        Update Q-values using the Q-learning formula:
        Q(s,a) = Q(s,a) + α * [r + γ * max(Q(s',a')) - Q(s,a)]

        Called at the end of game with final reward:
            +1 for win
            -1 for loss
            0 for draw
        Args:
            reward: Final reward for the game outcome
        """
        raise NotImplementedError("Subclasses must implement learn()")

    def __str__(self) -> str:
        return f"{self.__class__.__name__} (Player {self.player_number})"

