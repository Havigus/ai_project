"""
Template for creating new RL player variants

To create a new RL algorithm:
1. Copy this file to a new name (e.g., rl_player_reward_shaping.py)
2. Rename the class (e.g., RLPlayerRewardShaping)
3. Implement the methods below
4. Add to train_model.py's create_rl_player() function
5. Update the --rl-type argument choices in train_model.py
"""

import numpy as np
import pickle
import os
from typing import Optional, Tuple, Dict, List, TYPE_CHECKING
from players.rl_player import RLPlayer

if TYPE_CHECKING:
    from game_logic import TicTacToe


class RLPlayerTemplate(RLPlayer):
    """Template for implementing new RL algorithms"""

    def __init__(
        self,
        player_number: int,
        learning_rate: float = 0.1,
        discount_factor: float = 0.9,
        epsilon: float = 0.1
    ) -> None:
        """
        Initialize your RL player

        Args:
            player_number: The player's number (1 or 2)
            learning_rate: Alpha (α) - learning rate
            discount_factor: Gamma (γ) - discount factor
            epsilon: Exploration rate for ε-greedy policy
        """
        self.player_number = player_number
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.epsilon = epsilon

        # TODO: Initialize your data structures here
        # Examples:
        # - Q-table: self.q_table = {}
        # - Neural network: self.model = ...
        # - Experience replay: self.replay_buffer = []

        # History tracking (for episodic learning)
        self.states_history: List[Tuple] = []
        self.actions_history: List[int] = []

    def get_move(self, game: 'TicTacToe') -> Tuple[int, int]:
        """
        Get the next move for the player

        This method should:
        1. Get current state from game
        2. Choose action using ε-greedy or other policy
        3. Store state/action in history (for learning later)
        4. Return the chosen move

        Args:
            game: TicTacToe game instance

        Returns:
            (row, col) tuple for the move
        """
        state = game.get_board_state()
        self.states_history.append(state)

        # TODO: Implement your action selection
        # Example ε-greedy:
        if np.random.rand() < self.epsilon:
            # Explore: random move
            legal_moves = game.get_legal_moves()
            action = legal_moves[np.random.choice(len(legal_moves))]
        else:
            # Exploit: best known move
            legal_moves = game.get_legal_moves()
            # TODO: Get best action from your model/Q-table
            action = legal_moves[0]  # Placeholder

        # Store action for learning
        action_idx = action[0] * 3 + action[1]
        self.actions_history.append(action_idx)

        return action

    def learn(self, reward: float) -> None:
        """
        Update your model/Q-values after game ends

        Called at the end of game with final reward:
            +1 for win
            -1 for loss
            0 for draw

        This method should:
        1. Iterate through states_history and actions_history
        2. Update your model (Q-table, neural network weights, etc.)
        3. Clear history for next game

        Args:
            reward: Final reward for the game outcome
        """
        # TODO: Implement your learning algorithm
        # Examples:
        # - Q-learning update
        # - Policy gradient
        # - Actor-critic
        # - Reward shaping

        # Example structure:
        for i in reversed(range(len(self.states_history))):
            state = self.states_history[i]
            action = self.actions_history[i]

            # TODO: Calculate update for this state-action pair
            # update_value = ...

            # TODO: Apply update to your model
            # self.q_table[(state, action)] = update_value
            pass

        # Clear history for next game
        self.states_history.clear()
        self.actions_history.clear()

    def reset_history(self) -> None:
        """Clear the move history (call between games in simulation mode)"""
        self.states_history.clear()
        self.actions_history.clear()

    def save(self, filepath: str) -> None:
        """
        Save the trained model to file

        Args:
            filepath: Path to save the model
        """
        os.makedirs(os.path.dirname(filepath), exist_ok=True)

        # TODO: Save your model
        # For Q-table:
        # with open(filepath, 'wb') as f:
        #     pickle.dump(self.q_table, f)
        # For neural network:
        # self.model.save(filepath)

        print(f"Model saved to {filepath}")

    def load(self, filepath: str) -> None:
        """
        Load a trained model from file

        Args:
            filepath: Path to load the model from
        """
        try:
            # TODO: Load your model
            # For Q-table:
            # with open(filepath, 'rb') as f:
            #     self.q_table = pickle.load(f)
            # For neural network:
            # self.model = load_model(filepath)

            print(f"Model loaded from {filepath}")
        except FileNotFoundError:
            print(f"Error: Model file not found: {filepath}")
            raise
        except Exception as e:
            print(f"Error loading model from {filepath}: {e}")
            raise

    def set_exploration(self, epsilon: float) -> None:
        """
        Set exploration rate

        Args:
            epsilon: New exploration rate (0-1)
        """
        self.epsilon = epsilon
