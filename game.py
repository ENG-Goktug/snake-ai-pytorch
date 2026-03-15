import pygame
import random
import numpy as np
from enum import Enum
from collections import namedtuple

pygame.init()

# --- NEON CYBERPUNK THEME ---
BG_COLOR = (20, 20, 40)
SNAKE_OUTER = (0, 255, 150)
SNAKE_INNER = (0, 200, 100)
HEAD_OUTER = (0, 255, 255)
HEAD_INNER = (0, 200, 200)
EYE_COLOR = (255, 0, 50)

FOOD_COLOR = (255, 0, 100)
TEXT_COLOR = (255, 255, 255)

font = pygame.font.SysFont('arial', 35, bold=True)
success_font = pygame.font.SysFont('arial', 150, bold=True)


class Direction(Enum):
    RIGHT = 1
    LEFT = 2
    UP = 3
    DOWN = 4


Point = namedtuple('Point', 'x, y')

BLOCK_SIZE = 40
SPEED = 60  # Akıcı ve hızlı bir öğrenme temposu için 60


class SnakeGameAI:
    def __init__(self):
        info = pygame.display.Info()
        self.w = info.current_w
        self.h = info.current_h

        self.display = pygame.display.set_mode((self.w, self.h), pygame.NOFRAME)
        pygame.display.set_caption('AI Snake Learning')
        self.clock = pygame.time.Clock()

        self.current_gen = 1
        self.record_score = 0
        self.record_gen = 1

        self.reset()

    def reset(self):
        self.direction = Direction.RIGHT

        start_x = (self.w // 2 // BLOCK_SIZE) * BLOCK_SIZE
        start_y = (self.h // 2 // BLOCK_SIZE) * BLOCK_SIZE

        self.head = Point(start_x, start_y)
        self.snake = [self.head,
                      Point(start_x - BLOCK_SIZE, start_y),
                      Point(start_x - (2 * BLOCK_SIZE), start_y)]

        self.score = 0
        self.food = None
        self._place_food()
        self.frame_iteration = 0

    def wait_for_start(self):
        waiting = True
        while waiting:
            self.display.fill(BG_COLOR)
            text = font.render("PRESS 'SPACE' TO START AI TRAINING", True, (255, 215, 0))
            self.display.blit(text, [self.w // 2 - text.get_width() // 2, self.h // 2 - text.get_height() // 2])
            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    quit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        waiting = False

    def show_success(self):
        text = success_font.render("SUCCESS!", True, (255, 215, 0))
        self.display.blit(text, [self.w // 2 - text.get_width() // 2, self.h // 2 - text.get_height() // 2])
        pygame.display.flip()
        pygame.time.wait(4000)

    def _place_food(self):
        x = random.randint(0, (self.w - BLOCK_SIZE) // BLOCK_SIZE) * BLOCK_SIZE
        y = random.randint(0, (self.h - BLOCK_SIZE) // BLOCK_SIZE) * BLOCK_SIZE
        self.food = Point(x, y)
        if self.food in self.snake:
            self._place_food()

    def play_step(self, action):
        self.frame_iteration += 1

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()

        old_distance = abs(self.head.x - self.food.x) + abs(self.head.y - self.food.y)

        self._move(action)
        self.snake.insert(0, self.head)

        new_distance = abs(self.head.x - self.food.x) + abs(self.head.y - self.food.y)
        reward = 0

        if new_distance < old_distance:
            reward = 1
        else:
            reward = -1

        game_over = False
        if self.is_collision() or self.frame_iteration > 100 * len(self.snake):
            game_over = True
            reward = -10
            return reward, game_over, self.score

        if self.head == self.food:
            self.score += 1
            reward = 10
            self._place_food()
        else:
            self.snake.pop()

        self._update_ui()
        self.clock.tick(SPEED)

        return reward, game_over, self.score

    def is_collision(self, pt=None):
        if pt is None:
            pt = self.head
        if pt.x > self.w - BLOCK_SIZE or pt.x < 0 or pt.y > self.h - BLOCK_SIZE or pt.y < 0:
            return True
        if pt in self.snake[1:]:
            return True
        return False

    def _update_ui(self):
        self.display.fill(BG_COLOR)

        for idx, pt in enumerate(self.snake):
            if idx == 0:
                pygame.draw.rect(self.display, HEAD_OUTER, pygame.Rect(pt.x, pt.y, BLOCK_SIZE, BLOCK_SIZE),
                                 border_radius=8)
                pygame.draw.rect(self.display, HEAD_INNER,
                                 pygame.Rect(pt.x + 4, pt.y + 4, BLOCK_SIZE - 8, BLOCK_SIZE - 8), border_radius=5)
                pygame.draw.circle(self.display, EYE_COLOR, (pt.x + BLOCK_SIZE // 2, pt.y + BLOCK_SIZE // 2), 6)
            else:
                pygame.draw.rect(self.display, SNAKE_OUTER, pygame.Rect(pt.x, pt.y, BLOCK_SIZE, BLOCK_SIZE),
                                 border_radius=5)
                pygame.draw.rect(self.display, SNAKE_INNER,
                                 pygame.Rect(pt.x + 4, pt.y + 4, BLOCK_SIZE - 8, BLOCK_SIZE - 8), border_radius=5)

        pygame.draw.rect(self.display, FOOD_COLOR, pygame.Rect(self.food.x, self.food.y, BLOCK_SIZE, BLOCK_SIZE),
                         border_radius=10)

        text_left = font.render(f"Gen: {self.current_gen}  |  Score: {self.score}", True, TEXT_COLOR)
        text_right = font.render(f"Record: {self.record_score} (Gen {self.record_gen})", True, TEXT_COLOR)
        text_center = font.render("Target: 50", True, (255, 215, 0))  # Hedef 50 olarak güncellendi

        self.display.blit(text_left, [30, 20])
        self.display.blit(text_right, [self.w - text_right.get_width() - 30, 20])
        self.display.blit(text_center, [self.w // 2 - text_center.get_width() // 2, 20])

        pygame.display.flip()

    def _move(self, action):
        clock_wise = [Direction.RIGHT, Direction.DOWN, Direction.LEFT, Direction.UP]
        idx = clock_wise.index(self.direction)

        if np.array_equal(action, [1, 0, 0]):
            new_dir = clock_wise[idx]
        elif np.array_equal(action, [0, 1, 0]):
            next_idx = (idx + 1) % 4
            new_dir = clock_wise[next_idx]
        else:
            next_idx = (idx - 1) % 4
            new_dir = clock_wise[next_idx]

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