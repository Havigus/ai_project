import pygame
import sys

class TicTacToeGUI:
    """Pygame GUI for Tic Tac Toe"""

    def __init__(self, width=600, height=600):
        # Initialize pygame
        pygame.init()

        # Constants
        self.WIDTH = width
        self.HEIGHT = height
        self.LINE_WIDTH = 15
        self.BOARD_ROWS = 3
        self.BOARD_COLS = 3
        self.SQUARE_SIZE = self.WIDTH // self.BOARD_COLS
        self.CIRCLE_RADIUS = self.SQUARE_SIZE // 3
        self.CIRCLE_WIDTH = 15
        self.CROSS_WIDTH = 25
        self.SPACE = self.SQUARE_SIZE // 4
        
        # Colors
        self.BG_COLOR = (28, 170, 156)
        self.LINE_COLOR = (23, 145, 135)
        self.CIRCLE_COLOR = (239, 231, 200)
        self.CROSS_COLOR = (66, 66, 66)
        self.TEXT_COLOR = (255, 255, 255)
        
        # Screen setup
        self.screen = pygame.display.set_mode((self.WIDTH, self.HEIGHT))
        pygame.display.set_caption('Tic Tac Toe')
        self.screen.fill(self.BG_COLOR)
        
        self.draw_lines()
    
    def draw_lines(self):
        """Draw the grid lines"""
        # Horizontal lines
        pygame.draw.line(self.screen, self.LINE_COLOR, 
                        (0, self.SQUARE_SIZE), 
                        (self.WIDTH, self.SQUARE_SIZE), 
                        self.LINE_WIDTH)
        pygame.draw.line(self.screen, self.LINE_COLOR, 
                        (0, 2 * self.SQUARE_SIZE), 
                        (self.WIDTH, 2 * self.SQUARE_SIZE), 
                        self.LINE_WIDTH)
        
        # Vertical lines
        pygame.draw.line(self.screen, self.LINE_COLOR, 
                        (self.SQUARE_SIZE, 0), 
                        (self.SQUARE_SIZE, self.HEIGHT), 
                        self.LINE_WIDTH)
        pygame.draw.line(self.screen, self.LINE_COLOR, 
                        (2 * self.SQUARE_SIZE, 0), 
                        (2 * self.SQUARE_SIZE, self.HEIGHT), 
                        self.LINE_WIDTH)
    
    def draw_figures(self, board):
        """Draw X's and O's based on board state"""
        for row in range(self.BOARD_ROWS):
            for col in range(self.BOARD_COLS):
                if board[row][col] == 1:
                    # Draw O (circle)
                    center = (int(col * self.SQUARE_SIZE + self.SQUARE_SIZE // 2),
                             int(row * self.SQUARE_SIZE + self.SQUARE_SIZE // 2))
                    pygame.draw.circle(self.screen, self.CIRCLE_COLOR, 
                                     center, self.CIRCLE_RADIUS, self.CIRCLE_WIDTH)
                
                elif board[row][col] == 2:
                    # Draw X (cross)
                    start_x = col * self.SQUARE_SIZE + self.SPACE
                    start_y = row * self.SQUARE_SIZE + self.SPACE
                    end_x = col * self.SQUARE_SIZE + self.SQUARE_SIZE - self.SPACE
                    end_y = row * self.SQUARE_SIZE + self.SQUARE_SIZE - self.SPACE
                    
                    pygame.draw.line(self.screen, self.CROSS_COLOR,
                                   (start_x, end_y), (end_x, start_y), 
                                   self.CROSS_WIDTH)
                    pygame.draw.line(self.screen, self.CROSS_COLOR,
                                   (start_x, start_y), (end_x, end_y), 
                                   self.CROSS_WIDTH)
    
    def draw_game_over(self, winner):
        """Draw game over screen with winner or draw message"""
        # Semi-transparent overlay
        overlay = pygame.Surface((self.WIDTH, self.HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        # Winner text
        # Use SysFont instead of Font to avoid Python 3.14 compatibility issues
        font = pygame.font.SysFont(None, 74)
        if winner == 1:
            text = font.render('O Wins!', True, self.TEXT_COLOR)
        elif winner == 2:
            text = font.render('X Wins!', True, self.TEXT_COLOR)
        else:
            text = font.render('Draw!', True, self.TEXT_COLOR)

        text_rect = text.get_rect(center=(self.WIDTH // 2, self.HEIGHT // 2))
        self.screen.blit(text, text_rect)

        # Restart instructions
        small_font = pygame.font.SysFont(None, 36)
        restart_text = small_font.render('Press R to Restart', True, self.TEXT_COLOR)
        restart_rect = restart_text.get_rect(center=(self.WIDTH // 2, self.HEIGHT // 2 + 50))
        self.screen.blit(restart_text, restart_rect)

        quit_text = small_font.render('Press Q to Quit', True, self.TEXT_COLOR)
        quit_rect = quit_text.get_rect(center=(self.WIDTH // 2, self.HEIGHT // 2 + 90))
        self.screen.blit(quit_text, quit_rect)
    
    def get_square_from_mouse(self, pos):
        """Convert mouse position to board coordinates"""
        x, y = pos
        row = y // self.SQUARE_SIZE
        col = x // self.SQUARE_SIZE
        return row, col
    
    def clear(self):
        """Clear the screen and redraw grid"""
        self.screen.fill(self.BG_COLOR)
        self.draw_lines()
    
    def update(self):
        """Update the display"""
        pygame.display.update()
    
    def quit(self):
        """Clean up and quit pygame"""
        pygame.quit()
        sys.exit()
