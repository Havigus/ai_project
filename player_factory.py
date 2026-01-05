import os
import glob
from players import HumanPlayer, RandomPlayer, MinimaxPlayer, RLPlayerBasic, RLPlayer

class PlayerFactory:
    """Factory class to create player instances based on type"""

    @staticmethod
    def get_available_players():
        """Return list of available player types"""
        players = {
            'human': 'Human Player',
            'random': 'Random AI',
            'minimax': 'Minimax AI (Perfect)',
        }

        # Dynamically find all trained RL models
        if os.path.exists('models'):
            model_files = glob.glob('models/*.pkl')
            for model_path in sorted(model_files):
                # Extract just the filename without extension
                model_name = os.path.basename(model_path)
                model_key = f'rl:{model_path}'

                # Create a nice display name
                display_name = f'RL Model: {model_name}'
                players[model_key] = display_name

        return players
    
    @staticmethod
    def create_player(player_type, player_number):
        """
        Args:
            player_type: Type of player ('human', 'random', 'minimax', 'rl:path/to/model.pkl')
            player_number: 1 or 2

        Returns:
            Player instance
        """
        if player_type == 'human':
            return HumanPlayer(player_number)

        elif player_type == 'random':
            return RandomPlayer(player_number)

        elif player_type == 'minimax':
            return MinimaxPlayer(player_number)

        elif player_type.startswith('rl:'):
            # Extract model path from player_type (format: 'rl:models/model_name.pkl')
            model_path = player_type[3:]  # Remove 'rl:' prefix

            if not os.path.exists(model_path):
                print(f"Warning: Model not found: {model_path}")
                print("Using Random player instead.")
                return RandomPlayer(player_number)

            # Create RL player and load the model
            player = RLPlayerBasic(player_number, epsilon=0.0)
            print(f"Loading model: {os.path.basename(model_path)}")
            player.load(model_path)
            return player

        else:
            raise ValueError(f"Unknown player type: {player_type}")
