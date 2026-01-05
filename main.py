import pygame
import sys
import time
import os
from game_logic import TicTacToe
from gui import TicTacToeGUI
from player_factory import PlayerFactory
from players import HumanPlayer, RandomPlayer, MinimaxPlayer, RLPlayerBasic, RLPlayer

class GameController:
    """Main game controller that orchestrates everything"""
    
    def __init__(self, player1, player2, ai_delay=0.5):
        """
        Args:
            player1: Player object for player 1 (O)
            player2: Player object for player 2 (X)
            ai_delay: Delay in seconds before AI makes a move (for visibility)
        """
        self.game = TicTacToe()
        self.gui = TicTacToeGUI()
        self.player1 = player1
        self.player2 = player2
        self.ai_delay = ai_delay
        self.last_ai_move_time = 0
    
    def get_current_player(self):
        """Get the current player object"""
        return self.player1 if self.game.current_player == 1 else self.player2
    
    def run(self):
        """Main game loop"""
        clock = pygame.time.Clock()
        
        while True:
            current_time = time.time()
            
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.gui.quit()
                
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self.restart_game()
                    elif event.key == pygame.K_q:
                        self.gui.quit()
                    elif event.key == pygame.K_ESCAPE:
                        return  # Return to menu
                
                if event.type == pygame.MOUSEBUTTONDOWN and not self.game.game_over:
                    current_player = self.get_current_player()
                    
                    # Only process mouse clicks for human players
                    if isinstance(current_player, HumanPlayer):
                        pos = event.pos
                        row, col = self.gui.get_square_from_mouse(pos)
                        
                        if self.game.is_valid_move(row, col):
                            current_player.set_move(row, col)
            
            # Game logic
            if not self.game.game_over:
                current_player = self.get_current_player()
                
                # Handle AI moves with delay
                if not isinstance(current_player, HumanPlayer):
                    if current_time - self.last_ai_move_time >= self.ai_delay:
                        move = current_player.get_move(self.game)
                        if move:
                            row, col = move
                            self.game.make_move(row, col)
                            self.last_ai_move_time = current_time
                
                # Handle human moves
                else:
                    if isinstance(current_player, HumanPlayer) and current_player.has_pending_move():
                        move = current_player.get_move(self.game)
                        if move:
                            row, col = move
                            self.game.make_move(row, col)
            
            # Rendering
            self.gui.clear()
            self.gui.draw_figures(self.game.board)
            
            if self.game.game_over:
                self.gui.draw_game_over(self.game.winner)
            
            self.gui.update()
            clock.tick(60)
    
    def restart_game(self):
        """Restart the game"""
        self.game.reset()
        self.gui.clear()
        self.last_ai_move_time = time.time()
        
        # Reset RL player history if applicable
        if isinstance(self.player1, (RLPlayer)):
            self.player1.reset_history()
        if isinstance(self.player2, (RLPlayer)):
            self.player2.reset_history()

def print_menu():
    """Print the main menu"""
    print("\n" + "=" * 60)
    print("TIC TAC TOE - MAIN MENU")
    print("=" * 60)
    print("\n1. Start a Game")
    print("2. Simulate Games (AI vs AI)")
    print("3. Train Models")
    print("4. Exit")
    print("\n" + "=" * 60)


def select_player(player_num):
    """Interactive player selection"""
    available_players = PlayerFactory.get_available_players()
    
    print(f"\nSelect Player {player_num}:")
    print("-" * 40)
    
    player_list = list(available_players.items())
    for i, (key, name) in enumerate(player_list, 1):
        print(f"{i}. {name}")
    
    while True:
        try:
            choice = input(f"\nEnter choice (1-{len(player_list)}): ").strip()
            idx = int(choice) - 1
            
            if 0 <= idx < len(player_list):
                player_type = player_list[idx][0]
                player_name = player_list[idx][1]
                print(f"Selected: {player_name}")
                return player_type
            else:
                print("Invalid choice. Try again.")
        except (ValueError, IndexError):
            print("Invalid input. Please enter a number.")


def start_game_mode():
    """Start a game with player selection"""
    print("\n" + "=" * 60)
    print("START GAME MODE")
    print("=" * 60)
    
    # Select players
    player1_type = select_player(1)
    player2_type = select_player(2)
    
    # Create players using factory (dependency injection)
    player1 = PlayerFactory.create_player(player1_type, 1)
    player2 = PlayerFactory.create_player(player2_type, 2)
    
    print("\n" + "=" * 60)
    print(f"Player 1 (O): {player1}")
    print(f"Player 2 (X): {player2}")
    print("=" * 60)
    print("\nControls:")
    print("  Click - Make a move")
    print("  R     - Restart game")
    print("  ESC   - Return to menu")
    print("  Q     - Quit application")
    
    input("\nPress ENTER to start the game...")
    
    # Start game with dependency-injected players
    controller = GameController(player1, player2, ai_delay=0.5)
    controller.run()


def simulate_games_mode():
    """Simulate multiple games between AIs"""
    print("\n" + "=" * 60)
    print("SIMULATION MODE")
    print("=" * 60)
    
    # Select players
    player1_type = select_player(1)
    player2_type = select_player(2)
    
    # Get number of games
    while True:
        try:
            num_games = int(input("\nNumber of games to simulate (1-10000): ").strip())
            if 1 <= num_games <= 10000:
                break
            print("Please enter a number between 1 and 10000.")
        except ValueError:
            print("Invalid input. Please enter a number.")
    
    # Create players
    player1 = PlayerFactory.create_player(player1_type, 1)
    player2 = PlayerFactory.create_player(player2_type, 2)
    
    print("\n" + "=" * 60)
    print(f"Simulating {num_games} games:")
    print(f"Player 1 (O): {player1}")
    print(f"Player 2 (X): {player2}")
    print("=" * 60)
    
    # Run simulation
    game = TicTacToe()
    p1_wins = 0
    p2_wins = 0
    draws = 0
    
    print("\nSimulating", end="", flush=True)
    for i in range(num_games):
        game.reset()
        
        # Play game without GUI
        while not game.game_over:
            current_player = player1 if game.current_player == 1 else player2
            move = current_player.get_move(game)
            if move:
                game.make_move(*move)

        # Reset RL player history (prevents memory leak in simulation mode)
        if isinstance(player1, RLPlayer):
            player1.reset_history()
        if isinstance(player2, RLPlayer):
            player2.reset_history()

        # Update statistics
        if game.winner == 1:
            p1_wins += 1
        elif game.winner == 2:
            p2_wins += 1
        else:
            draws += 1
        
        # Progress indicator
        if (i + 1) % max(1, num_games // 20) == 0:
            print(".", end="", flush=True)
    
    print(" Done!\n")
    
    # Display results
    print("=" * 60)
    print("SIMULATION RESULTS")
    print("=" * 60)
    print(f"\n{player1} (O) wins: {p1_wins} ({p1_wins/num_games*100:.1f}%)")
    print(f"{player2} (X) wins: {p2_wins} ({p2_wins/num_games*100:.1f}%)")
    print(f"Draws:             {draws} ({draws/num_games*100:.1f}%)")
    print(f"\nTotal games:       {num_games}")
    
    input("\nPress ENTER to return to menu...")


def train_model():
    """Menu for training RL models"""
    print("\n" + "=" * 60)
    print("TRAINING MODE")
    print("=" * 60)
    print("\n1. Train Q-Table RL (50,000 episodes, ~30 seconds)")
    print("2. Back to main menu")
    
    choice = input("\nEnter choice (1-2): ").strip()
    
    if choice == '1':
        print("\nStarting Q-Table training...")
        print("This will take about 30 seconds.")
        input("Press ENTER to continue...")
        os.system('python train_model.py qtable')
    
    elif choice == '2':
        return
    
    else:
        print("Invalid choice.")


def main():
    """Main entry point with menu system"""
    
    while True:
        print_menu()
        choice = input("Enter choice (1-4): ").strip()
        
        if choice == '1':
            start_game_mode()
        
        elif choice == '2':
            simulate_games_mode()
        
        elif choice == '3':
            print("\033[92mWrite \"python training_model.py --help\"\n or read TRAINING_GUIDE.md\033[0m")
        
        elif choice == '4':
            print("\nThanks for playing!")
            sys.exit(0)
        
        else:
            print("\nInvalid choice. Please enter 1-4.")


if __name__ == "__main__":
    main()
