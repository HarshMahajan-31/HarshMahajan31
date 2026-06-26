import pygame
import random
import os
import time

# Initialize Pygame
pygame.init()
pygame.mixer.init()

# --- Configuration & Constants ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
GRID_SIZE = 20
SNAKE_SPEED_INITIAL = 5

# Colors
COLOR_BG = (20, 20, 30)          # Dark Blue-ish
COLOR_SNAKE_HEAD = (0, 255, 127) # Spring Green
COLOR_SNAKE_BODY = (0, 200, 100) # Darker Green
COLOR_FOOD = (255, 69, 0)        # Orange Red
COLOR_TEXT = (240, 240, 240)     # Off-white
COLOR_GRID = (40, 40, 50)        # Subtle Grid Line
COLOR_GAMEOVER_BG = (50, 0, 0)   # Dark Red for Game Over

# File paths
HIGHSCORE_FILE = "highscore.txt"

# Set up Display
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Professional Snake Game")
clock = pygame.time.Clock()

# Fonts
font_score = pygame.font.SysFont("Inter, Roboto, Arial", 24, bold=True)
font_gameover = pygame.font.SysFont("Inter, Roboto, Arial", 64, bold=True)
font_small = pygame.font.SysFont("Inter, Roboto, Arial", 20)

# --- Sound Logic ---
# Note: In a real environment, you'd load .wav files.
# We'll use a silent dummy sound or try to play a beep if on Windows.
try:
    import winsound
    def play_sound_eat():
        winsound.Beep(1000, 50)
    def play_sound_gameover():
        winsound.Beep(400, 300)
except ImportError:
    def play_sound_eat(): pass
    def play_sound_gameover(): pass

# --- Persistence ---
def load_highscore():
    if not os.path.exists(HIGHSCORE_FILE):
        return 0
    try:
        with open(HIGHSCORE_FILE, "r") as f:
            return int(f.read())
    except:
        return 0

def save_highscore(score):
    current_high = load_highscore()
    if score > current_high:
        with open(HIGHSCORE_FILE, "w") as f:
            f.write(str(score))

def reset_highscore():
    if os.path.exists(HIGHSCORE_FILE):
        os.remove(HIGHSCORE_FILE)
    return 0

# --- Game Entities ---
    
class Snake:
    def __init__(self):
        self.reset()

    def reset(self):
        self.length = 3
        # Start in the middle
        self.positions = [(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)]
        for i in range(1, self.length):
            self.positions.append((self.positions[0][0] - i * GRID_SIZE, self.positions[0][1]))
        self.direction = (GRID_SIZE, 0)
        self.new_direction = self.direction

    def get_head_position(self):
        return self.positions[0]

    def update(self):
        # Update direction - prevent 180 degree turns
        if (self.new_direction[0] * -1, self.new_direction[1] * -1) != self.direction:
            self.direction = self.new_direction

        curr_x, curr_y = self.get_head_position()
        dir_x, dir_y = self.direction
        new_head = (curr_x + dir_x, curr_y + dir_y)

        # Wrap-around screen logic
        new_x = new_head[0] % SCREEN_WIDTH
        new_y = new_head[1] % SCREEN_HEIGHT
        new_head = (new_x, new_y)

        # Check collision with body
        if new_head in self.positions:
            return False

        self.positions.insert(0, new_head)
        if len(self.positions) > self.length:
            self.positions.pop()
        return True


    def draw(self, surface):
        for i, pos in enumerate(self.positions):
            color = COLOR_SNAKE_HEAD if i == 0 else COLOR_SNAKE_BODY
            rect = pygame.Rect(pos[0], pos[1], GRID_SIZE, GRID_SIZE)
            pygame.draw.rect(surface, color, rect)
            pygame.draw.rect(surface, (0, 0, 0), rect, 1) # Outline

class Food:
    def __init__(self, snake_positions):
        self.randomize_position(snake_positions)

    def randomize_position(self, snake_positions):
        while True:
            self.position = (random.randint(0, (SCREEN_WIDTH // GRID_SIZE) - 1) * GRID_SIZE,
                             random.randint(0, (SCREEN_HEIGHT // GRID_SIZE) - 1) * GRID_SIZE)
            if self.position not in snake_positions:
                break

    def draw(self, surface):
        rect = pygame.Rect(self.position[0], self.position[1], GRID_SIZE, GRID_SIZE)
        # Draw food as a circle for better look
        pygame.draw.ellipse(surface, COLOR_FOOD, rect)
        # Inner detail
        inner_rect = pygame.Rect(self.position[0]+4, self.position[1]+4, GRID_SIZE-8, GRID_SIZE-8)
        pygame.draw.ellipse(surface, (255, 120, 0), inner_rect)

# --- State Management ---
STATE_HOME = "HOME"
STATE_PLAYING = "PLAYING"
STATE_GAMEOVER = "GAMEOVER"

def draw_text_centered(text, font, color, y_offset=0):
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + y_offset))
    screen.blit(text_surface, text_rect)

def show_home_screen(high_score):
    waiting = True
    while waiting:
        screen.fill(COLOR_BG)
        # Draw Background Grid
        for x in range(0, SCREEN_WIDTH, GRID_SIZE):
            pygame.draw.line(screen, COLOR_GRID, (x, 0), (x, SCREEN_HEIGHT))
        for y in range(0, SCREEN_HEIGHT, GRID_SIZE):
            pygame.draw.line(screen, COLOR_GRID, (0, y), (SCREEN_WIDTH, y))

        # Title
        draw_text_centered("SNAKE MASTER", font_gameover, COLOR_SNAKE_HEAD, -150)
        
        # Info
        draw_text_centered("How to Play:", font_score, COLOR_TEXT, -40)
        draw_text_centered("- Use ARROWS or WASD to Move", font_small, (200, 200, 200), 0)
        draw_text_centered("- Eat Orange Food to Grow and Score", font_small, (200, 200, 200), 30)
        draw_text_centered("- Avoid crashing into your own tail", font_small, (200, 200, 200), 60)
        
        # High Score
        draw_text_centered(f"Current High Score: {high_score}", font_score, COLOR_SNAKE_HEAD, 120)
        
        # Start Instruction
        draw_text_centered("PRESS SPACE TO START", font_score, (255, 255, 0), 180)
        draw_text_centered("Press H to Reset High Score | Press Q to Quit", font_small, (150, 150, 150), 220)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    waiting = False
                if event.key == pygame.K_h:
                    high_score = reset_highscore()
                if event.key == pygame.K_q:
                    pygame.quit()
                    exit()
        clock.tick(15)

# --- Main Game Loop ---
def main():
    high_score = load_highscore()
    show_home_screen(high_score)
    
    snake = Snake()
    food = Food(snake.positions)
    score = 0
    speed = SNAKE_SPEED_INITIAL
    game_over = False

    while True:
        # Event Handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return

            if event.type == pygame.KEYDOWN:
                if game_over:
                    if event.key == pygame.K_r:
                        main() # Restart
                        return
                    if event.key == pygame.K_q:
                        pygame.quit()
                        return
                else:
                    if (event.key == pygame.K_UP or event.key == pygame.K_w) and snake.direction != (0, GRID_SIZE):
                        snake.new_direction = (0, -GRID_SIZE)
                    elif (event.key == pygame.K_DOWN or event.key == pygame.K_s) and snake.direction != (0, -GRID_SIZE):
                        snake.new_direction = (0, GRID_SIZE)
                    elif (event.key == pygame.K_LEFT or event.key == pygame.K_a) and snake.direction != (GRID_SIZE, 0):
                        snake.new_direction = (-GRID_SIZE, 0)
                    elif (event.key == pygame.K_RIGHT or event.key == pygame.K_d) and snake.direction != (-GRID_SIZE, 0):
                        snake.new_direction = (GRID_SIZE, 0)

        if not game_over:
            # Update
            if not snake.update():
                game_over = True
                play_sound_gameover()
                save_highscore(score)
                high_score = load_highscore()
            else:
                # Check food collision
                if snake.get_head_position() == food.position:
                    snake.length += 1
                    score += 10
                    play_sound_eat()
                    food.randomize_position(snake.positions)
                    # Increase speed every 50 points
                    speed = SNAKE_SPEED_INITIAL + (score // 50)

        # Rendering
        screen.fill(COLOR_BG)
        
        # Draw Grid (Subtle)
        for x in range(0, SCREEN_WIDTH, GRID_SIZE):
            pygame.draw.line(screen, COLOR_GRID, (x, 0), (x, SCREEN_HEIGHT))
        for y in range(0, SCREEN_HEIGHT, GRID_SIZE):
            pygame.draw.line(screen, COLOR_GRID, (0, y), (SCREEN_WIDTH, y))

        food.draw(screen)
        snake.draw(screen)

        # Draw Score
        score_surface = font_score.render(f"Score: {score}", True, COLOR_TEXT)
        highscore_surface = font_score.render(f"High Score: {high_score}", True, COLOR_TEXT)
        screen.blit(score_surface, (10, 10))
        screen.blit(highscore_surface, (SCREEN_WIDTH - highscore_surface.get_width() - 10, 10))

        if game_over:
            # Overlay
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            screen.blit(overlay, (0,0))
            
            draw_text_centered("GAME OVER", font_gameover, (255, 50, 50), -40)
            draw_text_centered(f"Final Score: {score}", font_score, COLOR_TEXT, 30)
            draw_text_centered("Press R to Restart or Q to Quit", font_small, (200, 200, 200), 80)

        pygame.display.flip()
        clock.tick(speed)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Error occurred: {e}")
        pygame.quit()
