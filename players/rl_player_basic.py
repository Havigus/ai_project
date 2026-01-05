import numpy as np
import pickle
import os
from typing import Optional, Tuple, Dict, List, TYPE_CHECKING
from players.rl_player import RLPlayer

if TYPE_CHECKING:
    from game_logic import TicTacToe

class RLPlayerBasic(RLPlayer):

    def __init__(
        self,
        player_number: int,
        learning_rate: float = 0.1,
        discount_factor: float = 0.9,
        epsilon: float = 0.1
        ) -> None:
        """
        Args:
            player_number: The player's number (1 or 2) in the game
            learning_rate: Alpha (α) - controls how much new information overrides old.
                          Range [0,1]. Higher = faster learning but less stable.
                          Default 0.1 balances learning speed and stability.
            discount_factor: Gamma (γ) - importance of future rewards vs immediate rewards.
                           Range [0,1]. Higher = values long-term rewards more.
                           Default 0.9 considers future rewards important.
            epsilon: Exploration rate for ε-greedy policy.
                    Range [0,1]. Higher = more random exploration.
                    Default 0.1 means 10% random moves, 90% best known moves.
                    
        Attributes:
            q_table: Dictionary mapping (state, action) -> Q-value
            states_history: List of states visited in current episode
            actions_history: List of actions taken in current episode
            rewards_history: List of rewards received in current episode
        """
        self.player_number = player_number
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.epsilon = epsilon
        self.q_table: Dict[Tuple[Tuple[int, ...], int], float] = {}
        #ex key: ((0,1,2,0,0,0,0,0,0), 4) value: 0.75
        self.states_history: List[Tuple] = []
        self.actions_history: List[int] = []
        self.rewards_history: List[float] = []

    def get_move(self, game: 'TicTacToe') -> Tuple[int, int]:
        """Get the next move for the player"""

        state = game.get_board_state()
        self.states_history.append(state)

        if np.random.rand() < self.epsilon:
            #explore random move
            legal_moves = game.get_legal_moves()
            action_idx = np.random.choice(len(legal_moves))
            action = legal_moves[action_idx]
        else:
            #use Q-table
            legal_moves = game.get_legal_moves()
            #get q values for legal moves
            q_values = []
            for move in legal_moves:
                action_idx = move[0] * 3 + move[1]
                #use state, action as key, default to 0.0 if not seen
                q_val = self.q_table.get((state, action_idx), 0.0)
                q_values.append((move, q_val))

            #choose move with highest Q-value
            action = max(q_values, key=lambda x: x[1])[0]

        #store action for learning
        #convert to flat 
        action_idx = action[0] * 3 + action[1]
        self.actions_history.append(action_idx)

        return action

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
        # Work backwards through the game history
        for i in reversed(range(len(self.states_history))):
            state = self.states_history[i]
            action = self.actions_history[i]

            # Get the current Q value for the state-action pair
            q_val = self.q_table.get((state, action), 0.0)

            if i == len(self.states_history) - 1:
                # Final state - use game outcome as immediate reward
                immediate_reward = reward
                next_q = 0.0
            else:
                immediate_reward = 0.0
                next_state = self.states_history[i+1]

                # Get max Q value for next state 
                next_q = max(self.q_table.get((next_state, a), 0.0) for a in range(9))

            # Standard Q-learning update
            new_q = q_val + self.learning_rate * (immediate_reward + self.discount_factor * next_q - q_val)

            # Update Q-table
            self.q_table[(state, action)] = new_q

        # Clear history for next game
        self.reset_history()
    
    def reset_history(self) -> None:
        """Clear the move history (call between games)"""
        self.states_history = []
        self.actions_history = []
        self.rewards_history = []

    def save(self, filepath: str) -> None:
        """Save the Q-table to file"""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'wb') as f:
            pickle.dump(self.q_table, f)
        print(f"Model saved to {filepath}")

    def load(self, filepath: str) -> None:
        """Load Q-table from file"""
        try:
            with open(filepath, 'rb') as f:
                self.q_table = pickle.load(f)
            print(f"Model loaded from {filepath}")
        except FileNotFoundError:
            print(f"Error: Model file not found: {filepath}")
            raise
        except pickle.UnpicklingError:
            print(f"Error: Corrupted model file: {filepath}")
            raise
        except Exception as e:
            print(f"Error loading model from {filepath}: {e}")
            raise

    def set_exploration(self, epsilon: float) -> None:
        """Set exploration rate (0 = no exploration, 1 = full exploration)"""
        self.epsilon = epsilon
