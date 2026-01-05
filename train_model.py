#!/usr/bin/env python3

import sys
import argparse
import os
from datetime import datetime
from game_logic import TicTacToe
from players import Player, RLPlayerBasic, MinimaxPlayer, RandomPlayer, RLPlayer
import matplotlib.pyplot as plt
import numpy as np
from typing import Type

def play_game(player1, player2, game, learn=True):
    """
    Play a single game between two players
    
    Args:
        player1: First player
        player2: Second player
        game: TicTacToe instance
        learn: Whether to update RL players
        
    Returns:
        Winner (1, 2, or 0 for draw)
    """
    game.reset()
    
    while not game.game_over:
        current_player = player1 if game.current_player == 1 else player2
        move = current_player.get_move(game)
        
        if move:
            game.make_move(*move)
    
    if learn:
        if isinstance(player1, (RLPlayer)):
            if game.winner == 1:
                player1.learn(1.0)  # Win
            elif game.winner == 2:
                player1.learn(-1.0)  # Loss
            else:
                player1.learn(0.0)  # Draw
        
        if isinstance(player2, (RLPlayer)):
            if game.winner == 2:
                player2.learn(1.0)  # Win
            elif game.winner == 1:
                player2.learn(-1.0)  # Loss
            else:
                player2.learn(0.0)  # Draw
    
    return game.winner

def evaluate_player(player, opponent, num_games=100):
    """
    Args:
        player: Player to evaluate
        opponent: Opponent
        num_games: Number of games to play
    Returns:
        (wins, losses, draws) tuple
    """
    game = TicTacToe()
    wins = 0
    losses = 0
    draws = 0

    # Determine which player position we're evaluating
    player_number = player.player_number

    # Assign to player1/player2 based on player_number
    if player_number == 1:
        player1, player2 = player, opponent
    else:
        player1, player2 = opponent, player

    # Temporarily disable exploration for evaluation
    original_epsilon = None
    if isinstance(player, (RLPlayer)):
        original_epsilon = player.epsilon
        player.set_exploration(0.0)

    for _ in range(num_games):
        winner = play_game(player1, player2, game, learn=False)

        if winner == player_number:
            wins += 1
        elif winner == 0:
            draws += 1
        else:
            losses += 1

    # Restore exploration
    if original_epsilon is not None:
        player.set_exploration(original_epsilon)

    return wins, losses, draws

def create_rl_player(
    rl_type: str,
    player_number: int,
    learning_rate: float,
    discount_factor: float,
    epsilon: float
) -> RLPlayer:
    """
    Create RL player based on type string

    Args:
        rl_type: Type of RL player ('basic', 'reward_shaping', etc.)
        player_number: Player number (1 or 2)
        learning_rate: Alpha parameter
        discount_factor: Gamma parameter
        epsilon: Exploration rate

    Returns:
        RLPlayer instance
    """
    if rl_type == 'basic':
        return RLPlayerBasic(
            player_number=player_number,
            learning_rate=learning_rate,
            discount_factor=discount_factor,
            epsilon=epsilon
        )
    # Add more RL variants here:
    # elif rl_type == 'reward_shaping':
    #     return RLPlayerRewardShaping(...)
    # elif rl_type == 'double_q':
    #     return DoubleQLearning(...)
    else:
        raise ValueError(f"Unknown RL player type: {rl_type}. Available: 'basic'")


def create_opponent(opponent_type: str, player_number: int = 2) -> Player:
    """Create opponent based on type string"""
    if opponent_type == 'random':
        return RandomPlayer(player_number=player_number)
    elif opponent_type == 'minimax':
        return MinimaxPlayer(player_number=player_number)
    elif opponent_type == 'basicRL':
        return RLPlayerBasic();
    else:
        raise ValueError(f"Unknown opponent type: {opponent_type}")


def train_rl_model(
    episodes: int,
    rl_type: str,
    opponent_type: str,
    learning_rate: float,
    discount_factor: float,
    epsilon: float,
    eval_interval: int,
    eval_games: int,
    save_path: str,
    load_path: str = None,
    no_plot: bool = False,
    rl_player_number: int = 1
):
    """
    Train an RL model

    Args:
        episodes: Number of training games
        rl_type: Type of RL player ('basic', 'reward_shaping', etc.)
        opponent_type: Type of opponent ('random', 'minimax')
        learning_rate: Alpha parameter (0-1)
        discount_factor: Gamma parameter (0-1)
        epsilon: Exploration rate (0-1)
        eval_interval: Evaluate every N games
        eval_games: Number of games to play during evaluation
        save_path: Path to save trained model
        load_path: Path to load existing model (for curriculum learning)
        no_plot: Don't show plot at the end
        rl_player_number: Which player the RL agent is (1=first/O, 2=second/X)
    """
    print("\n" + "=" * 60)
    print("RL TRAINING")
    print("=" * 60)
    print(f"RL Type:         {rl_type}")
    print(f"RL Position:     Player {rl_player_number} ({'O/First' if rl_player_number == 1 else 'X/Second'})")
    print(f"Episodes:        {episodes}")
    print(f"Opponent:        {opponent_type}")
    print(f"Learning rate:   {learning_rate}")
    print(f"Discount factor: {discount_factor}")
    print(f"Epsilon:         {epsilon}")
    print(f"Save path:       {save_path}")
    if load_path:
        print(f"Load path:       {load_path} (continuing training)")
    print("=" * 60 + "\n")

    # Determine opponent player number (opposite of RL player)
    opponent_player_number = 2 if rl_player_number == 1 else 1

    # Create RL player using factory
    rl_player = create_rl_player(
        rl_type=rl_type,
        player_number=rl_player_number,
        learning_rate=learning_rate,
        discount_factor=discount_factor,
        epsilon=epsilon
    )

    # Load existing model if specified (curriculum learning)
    if load_path and os.path.exists(load_path):
        print(f"Loading existing model from {load_path}...")
        rl_player.load(load_path)
        print(f"Continuing training from loaded model.\n")
    elif load_path:
        print(f"Warning: Load path {load_path} does not exist. Starting fresh.\n")

    # Create opponent with correct player number
    opponent = create_opponent(opponent_type, player_number=opponent_player_number)

    # Assign players in correct order
    if rl_player_number == 1:
        player1, player2 = rl_player, opponent
    else:
        player1, player2 = opponent, rl_player

    game = TicTacToe()
    evaluation_results = []

    print("Training progress:")
    print("-" * 60)

    for i in range(1, episodes + 1):
        play_game(player1, player2, game, learn=True)

        if i % eval_interval == 0:
            wins, losses, draws = evaluate_player(rl_player, opponent, num_games=eval_games)
            evaluation_results.append((i, wins, losses, draws))
            win_rate = wins / eval_games * 100
            print(f"Episode {i:6d}/{episodes}: Wins: {wins:3d}/{eval_games} ({win_rate:5.1f}%), "
                  f"Losses: {losses:3d}, Draws: {draws:3d}")

    # Save the trained model
    print(f"\nSaving model to {save_path}...")
    rl_player.save(save_path)

    # Plot evaluation results
    if evaluation_results:
        intervals = [result[0] for result in evaluation_results]
        wins = [result[1] for result in evaluation_results]
        losses = [result[2] for result in evaluation_results]
        draws = [result[3] for result in evaluation_results]

        plt.figure(figsize=(10, 6))
        plt.plot(intervals, wins, label='Wins', linewidth=2)
        plt.plot(intervals, losses, label='Losses', linewidth=2)
        plt.plot(intervals, draws, label='Draws', linewidth=2)
        plt.xlabel('Training Episodes')
        plt.ylabel(f'Number of Games (out of {eval_games})')

        # Create title with key parameters
        title = f'RL ({rl_type}) Player {rl_player_number} vs {opponent_type.capitalize()}'
        plt.title(title)
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()

        # Always save the plot
        plot_dir = 'training_plots'
        os.makedirs(plot_dir, exist_ok=True)

        # Generate filename with timestamp and parameters
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        player_pos = f'p{rl_player_number}'
        filename = f'{timestamp}_{rl_type}_{player_pos}_vs_{opponent_type}_{episodes}ep.png'
        plot_path = os.path.join(plot_dir, filename)

        plt.savefig(plot_path, dpi=150, bbox_inches='tight')
        print(f"\nPlot saved to: {plot_path}")

        # Show plot unless --no-plot was specified
        if not no_plot:
            plt.show()
        else:
            plt.close()

    print("\nTraining complete!")
    print("=" * 60)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description='Train RL agent for Tic-Tac-Toe',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )

    parser.add_argument(
        '--rl-type',
        type=str,
        choices=['basic'],  # Add more as you implement them
        default='basic',
        help='Type of RL algorithm to use'
    )

    parser.add_argument(
        '--episodes',
        type=int,
        default=5000,
        help='Number of training episodes'
    )

    parser.add_argument(
        '--opponent',
        type=str,
        choices=['random', 'minimax', 'basic'],
        default='random',
        help='Type of opponent to train against'
    )

    parser.add_argument(
        '--learning-rate',
        type=float,
        default=0.1,
        help='Learning rate (alpha) for Q-learning'
    )

    parser.add_argument(
        '--discount-factor',
        type=float,
        default=0.9,
        help='Discount factor (gamma) for future rewards'
    )

    parser.add_argument(
        '--epsilon',
        type=float,
        default=0.1,
        help='Exploration rate (0=greedy, 1=random)'
    )

    parser.add_argument(
        '--eval-interval',
        type=int,
        default=500,
        help='Evaluate model every N episodes'
    )

    parser.add_argument(
        '--eval-games',
        type=int,
        default=200,
        help='Number of games to play during evaluation'
    )

    parser.add_argument(
        '--save',
        type=str,
        default='models/rl_qtable_basic.pkl',
        help='Path to save the trained model'
    )

    parser.add_argument(
        '--load',
        type=str,
        default=None,
        help='Path to load existing model (for curriculum learning)'
    )

    parser.add_argument(
        '--player-number',
        type=int,
        choices=[1, 2],
        default=1,
        help='Which player position for RL agent (1=first/O, 2=second/X)'
    )

    parser.add_argument(
        '--no-plot',
        action='store_true',
        help='Do not show training plot'
    )

    args = parser.parse_args()

    # Train the model
    train_rl_model(
        episodes=args.episodes,
        rl_type=args.rl_type,
        opponent_type=args.opponent,
        learning_rate=args.learning_rate,
        discount_factor=args.discount_factor,
        epsilon=args.epsilon,
        eval_interval=args.eval_interval,
        eval_games=args.eval_games,
        save_path=args.save,
        load_path=args.load,
        no_plot=args.no_plot,
        rl_player_number=args.player_number
    )

