import pygame
import random
from enum import Enum
from collections import namedtuple
import numpy as np
import math

pygame.init()
font = pygame.font.Font('arial.ttf', 25)
#font = pygame.font.SysFont('arial', 25)

class Direction(Enum):
    RIGHT = 1
    LEFT = 2
    UP = 3
    DOWN = 4

Point = namedtuple('Point', 'x, y')

# rgb colors
# WHITE = (255, 255, 255)
# RED = (200,0,0)
# BLUE1 = (0, 0, 255)
# BLUE2 = (0, 100, 255)
# BLACK = (0,0,0)

# Change these color definitions:
PACMAN_YELLOW = (255, 255, 0)
PACMAN_ORANGE = (255, 165, 0)
RED = (200, 0, 0)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)


BLOCK_SIZE = 20
SPEED = 40

class SnakeGameAI:

    def __init__(self, w=640, h=480):
        self.w = w
        self.h = h
        # init display
        self.display = pygame.display.set_mode((self.w, self.h))
        pygame.display.set_caption('Snake')
        self.clock = pygame.time.Clock()
        self.mouth_angle = 180  # Mouth opening angle (0-45 degrees)
        self.mouth_direction = 1  # 1 for opening, -1 for closing
        self.animation_speed = 50  # Speed of mouth animation
        self.reset()


    def reset(self):
        # init game state
        self.direction = Direction.RIGHT

        self.head = Point(self.w/2, self.h/2)
        self.snake = [self.head,
                      Point(self.head.x-BLOCK_SIZE, self.head.y),
                      Point(self.head.x-(2*BLOCK_SIZE), self.head.y)]

        self.score = 0
        self.food = None
        self._place_food()
        self.frame_iteration = 0


    def _place_food(self):
        x = random.randint(0, (self.w-BLOCK_SIZE )//BLOCK_SIZE )*BLOCK_SIZE
        y = random.randint(0, (self.h-BLOCK_SIZE )//BLOCK_SIZE )*BLOCK_SIZE
        self.food = Point(x, y)
        if self.food in self.snake:
            self._place_food()


    def play_step(self, action):
        self.frame_iteration += 1
        # 1. collect user input
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
        
        # 2. move
        self._move(action) # update the head
        self.snake.insert(0, self.head)
        
        # 3. check if game over
        reward = 0
        game_over = False
        if self.is_collision() or self.frame_iteration > 100*len(self.snake):
            game_over = True
            reward = -10
            return reward, game_over, self.score

        # 4. place new food or just move
        if self.head == self.food:
            self.score += 1
            reward = 10
            self._place_food()
        else:
            self.snake.pop()
        
        # 5. update ui and clock
        self._update_ui()
        self.clock.tick(SPEED)
        # 6. return game over and score
        return reward, game_over, self.score


    def is_collision(self, pt=None):
        if pt is None:
            pt = self.head
        # hits boundary
        if pt.x > self.w - BLOCK_SIZE or pt.x < 0 or pt.y > self.h - BLOCK_SIZE or pt.y < 0:
            return True
        # hits itself
        if pt in self.snake[1:]:
            return True

        return False


    def draw_pacman_head(self, surface, center_x, center_y, radius, direction, mouth_angle):
        """Draw a proper Pac-Man head with animated mouth (no eyes)"""
        # Draw the main yellow circle
        pygame.draw.circle(surface, PACMAN_YELLOW, (center_x, center_y), radius)
        
        # Calculate mouth points based on direction and angle
        if direction == Direction.RIGHT:
            start_angle = -mouth_angle
            end_angle = mouth_angle
        elif direction == Direction.LEFT:
            start_angle = 180 - mouth_angle
            end_angle = 180 + mouth_angle
        elif direction == Direction.UP:
            start_angle = 270 - mouth_angle
            end_angle = 270 + mouth_angle
        elif direction == Direction.DOWN:
            start_angle = 90 - mouth_angle
            end_angle = 90 + mouth_angle
        
        # Convert angles to radians
        start_rad = math.radians(start_angle)
        end_rad = math.radians(end_angle)
        
        # Calculate mouth edge points
        mouth_point1 = (center_x + radius * math.cos(start_rad), center_y + radius * math.sin(start_rad))
        mouth_point2 = (center_x + radius * math.cos(end_rad), center_y + radius * math.sin(end_rad))
        
        # Draw the mouth (black triangle)
        pygame.draw.polygon(surface, BLACK, [
            (center_x, center_y),
            mouth_point1,
            mouth_point2
        ])
        
        

    
    
    def _update_ui(self):
        self.display.fill(BLACK)
        
        # Update mouth animation
        self.mouth_angle += self.animation_speed * self.mouth_direction
        if self.mouth_angle >= 60:
            self.mouth_direction = -1
        elif self.mouth_angle <= 5:
            self.mouth_direction = 1
        
        # Draw snake body
        for i, pt in enumerate(self.snake):
            if i == 0:  # Skip head
                continue
                
            pygame.draw.rect(self.display, PACMAN_YELLOW, pygame.Rect(pt.x, pt.y, BLOCK_SIZE, BLOCK_SIZE))
            
            # Draw perpendicular tail for the last segment
            if i == len(self.snake) - 1:
                tail_size = BLOCK_SIZE // 2
                pygame.draw.rect(self.display, PACMAN_ORANGE, 
                            pygame.Rect(pt.x + tail_size//2, pt.y + tail_size//2, tail_size, tail_size))

        # Draw Pac-Man head (no eyes)
        head = self.snake[0]
        head_radius = BLOCK_SIZE
        center_x = head.x + BLOCK_SIZE//2
        center_y = head.y + BLOCK_SIZE//2
        
        # Draw main yellow circle
        pygame.draw.circle(self.display, PACMAN_YELLOW, (center_x, center_y), head_radius)
        
        # Calculate mouth angles based on direction
        if self.direction == Direction.RIGHT:
            start_angle = -self.mouth_angle
            end_angle = self.mouth_angle
        elif self.direction == Direction.LEFT:
            start_angle = 180 - self.mouth_angle
            end_angle = 180 + self.mouth_angle
        elif self.direction == Direction.UP:
            start_angle = 270 - self.mouth_angle
            end_angle = 270 + self.mouth_angle
        elif self.direction == Direction.DOWN:
            start_angle = 90 - self.mouth_angle
            end_angle = 90 + self.mouth_angle
        
        # Convert to radians and draw mouth
        start_rad = math.radians(start_angle)
        end_rad = math.radians(end_angle)
        mouth_point1 = (center_x + head_radius * math.cos(start_rad), center_y + head_radius * math.sin(start_rad))
        mouth_point2 = (center_x + head_radius * math.cos(end_rad), center_y + head_radius * math.sin(end_rad))
        
        pygame.draw.polygon(self.display, BLACK, [
            (center_x, center_y),
            mouth_point1,
            mouth_point2
        ])

        # Draw food
        pygame.draw.circle(self.display, RED, 
                        (self.food.x + BLOCK_SIZE//2, self.food.y + BLOCK_SIZE//2), 
                        BLOCK_SIZE//2)

        # Draw score
        text = font.render("Score: " + str(self.score), True, WHITE)
        self.display.blit(text, [0, 0])
        pygame.display.flip()
    



    def _move(self, action):
        # [straight, right, left]

        clock_wise = [Direction.RIGHT, Direction.DOWN, Direction.LEFT, Direction.UP]
        idx = clock_wise.index(self.direction)

        if np.array_equal(action, [1, 0, 0]):
            new_dir = clock_wise[idx] # no change
        elif np.array_equal(action, [0, 1, 0]):
            next_idx = (idx + 1) % 4
            new_dir = clock_wise[next_idx] # right turn r -> d -> l -> u
        else: # [0, 0, 1]
            next_idx = (idx - 1) % 4
            new_dir = clock_wise[next_idx] # left turn r -> u -> l -> d

        self.direction = new_dir

        x = self.head.x
        y = self.head.y
        if self.direction == Direction.RIGHT:
            x += BLOCK_SIZE
        elif self.direction == Direction.LEFT:
            x -= BLOCK_SIZE
        elif self.direction == Direction.DOWN:
            y += BLOCK_SIZE
        elif self.direction == Direction.UP:
            y -= BLOCK_SIZE

        self.head = Point(x, y)