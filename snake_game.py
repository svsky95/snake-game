"""
贪吃蛇游戏 - Pygame 版本
绿色背景 + 红色蛇身 + 黄色食物
支持分数显示、加速机制、方向键控制、空格重新开始
"""

import pygame
import random
import sys

# 初始化 pygame
pygame.init()

# 游戏窗口设置
WINDOW_WIDTH = 640
WINDOW_HEIGHT = 480
CELL_SIZE = 20
FPS = 10

# 颜色定义
BACKGROUND_COLOR = (34, 139, 34)      # 绿色 (Forest Green)
SNAKE_COLOR = (220, 20, 60)            # 红色 (Crimson)
FOOD_COLOR = (255, 215, 0)             # 黄色 (Gold)
TEXT_COLOR = (255, 255, 255)           # 白色
GAME_OVER_BG = (0, 0, 0, 180)          # 半透明黑色

# 方向向量
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# 创建窗口
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("贪吃蛇游戏")
clock = pygame.time.Clock()

# 加载字体
font_large = pygame.font.Font(None, 72)
font_medium = pygame.font.Font(None, 48)
font_small = pygame.font.Font(None, 36)


class Snake:
    """蛇类"""
    def __init__(self):
        self.reset()

    def reset(self):
        # 初始位置在屏幕中央
        center_x = WINDOW_WIDTH // CELL_SIZE // 2
        center_y = WINDOW_HEIGHT // CELL_SIZE // 2
        self.body = [(center_x, center_y),
                     (center_x - 1, center_y),
                     (center_x - 2, center_y)]
        self.direction = RIGHT
        self.next_direction = RIGHT
        self.grow_pending = False

    def head_position(self):
        return self.body[0]

    def move(self):
        """移动蛇"""
        self.direction = self.next_direction
        head_x, head_y = self.head_position()
        dir_x, dir_y = self.direction
        new_head = (head_x + dir_x, head_y + dir_y)
        
        self.body.insert(0, new_head)
        
        if self.grow_pending:
            self.grow_pending = False
        else:
            self.body.pop()

    def grow(self):
        """蛇变长"""
        self.grow_pending = True

    def check_collision(self):
        """检测碰撞"""
        head_x, head_y = self.head_position()
        
        # 撞墙
        if head_x < 0 or head_x >= WINDOW_WIDTH // CELL_SIZE:
            return True
        if head_y < 0 or head_y >= WINDOW_HEIGHT // CELL_SIZE:
            return True
        
        # 撞自己
        if self.head_position() in self.body[1:]:
            return True
        
        return False

    def draw(self):
        """绘制蛇"""
        for segment in self.body:
            x = segment[0] * CELL_SIZE
            y = segment[1] * CELL_SIZE
            rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(screen, SNAKE_COLOR, rect)
            # 绘制蛇身边框，更清晰
            pygame.draw.rect(screen, (180, 0, 30), rect, 1)


class Food:
    """食物类"""
    def __init__(self):
        self.position = (0, 0)
        self.spawn()

    def spawn(self, snake_body=None):
        """生成新食物"""
        max_x = WINDOW_WIDTH // CELL_SIZE
        max_y = WINDOW_HEIGHT // CELL_SIZE
        
        while True:
            x = random.randint(0, max_x - 1)
            y = random.randint(0, max_y - 1)
            self.position = (x, y)
            
            # 确保不会生成在蛇身上
            if snake_body is None or self.position not in snake_body:
                break

    def draw(self):
        """绘制食物"""
        x = self.position[0] * CELL_SIZE
        y = self.position[1] * CELL_SIZE
        rect = pygame.Rect(x + 2, y + 2, CELL_SIZE - 4, CELL_SIZE - 4)
        pygame.draw.rect(screen, FOOD_COLOR, rect)
        pygame.draw.circle(screen, (255, 255, 100), rect.center, CELL_SIZE // 3)


class Game:
    """游戏类"""
    def __init__(self):
        self.snake = Snake()
        self.food = Food()
        self.score = 0
        self.high_score = 0
        self.fps = FPS
        self.game_over = False
        self.running = True

    def reset(self):
        """重新开始游戏"""
        self.snake.reset()
        self.food.spawn(self.snake.body)
        self.score = 0
        self.fps = FPS
        self.game_over = False

    def handle_events(self):
        """处理事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return
            
            if event.type == pygame.KEYDOWN:
                if self.game_over:
                    if event.key == pygame.K_SPACE:
                        self.reset()
                    return
                
                # 方向控制
                if event.key == pygame.K_UP or event.key == pygame.K_w:
                    if self.snake.direction != DOWN:
                        self.snake.next_direction = UP
                elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                    if self.snake.direction != UP:
                        self.snake.next_direction = DOWN
                elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                    if self.snake.direction != RIGHT:
                        self.snake.next_direction = LEFT
                elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                    if self.snake.direction != LEFT:
                        self.snake.next_direction = RIGHT
                elif event.key == pygame.K_ESCAPE:
                    self.running = False

    def update(self):
        """更新游戏状态"""
        if self.game_over:
            return
        
        # 移动蛇
        self.snake.move()
        
        # 检测碰撞
        if self.snake.check_collision():
            self.game_over = True
            if self.score > self.high_score:
                self.high_score = self.score
            return
        
        # 检测吃到食物
        if self.snake.head_position() == self.food.position:
            self.snake.grow()
            self.score += 10
            self.food.spawn(self.snake.body)
            
            # 加速：每吃3个食物加速一次，最高60fps
            if self.score % 30 == 0 and self.fps < 60:
                self.fps += 2

    def draw_background(self):
        """绘制背景"""
        screen.fill(BACKGROUND_COLOR)
        
        # 绘制网格线（可选，让视觉效果更好）
        for x in range(0, WINDOW_WIDTH, CELL_SIZE):
            pygame.draw.line(screen, (30, 120, 30), (x, 0), (x, WINDOW_HEIGHT))
        for y in range(0, WINDOW_HEIGHT, CELL_SIZE):
            pygame.draw.line(screen, (30, 120, 30), (0, y), (WINDOW_WIDTH, y))

    def draw_score(self):
        """绘制分数"""
        score_text = font_small.render(f"分数: {self.score}", True, TEXT_COLOR)
        high_score_text = font_small.render(f"最高分: {self.high_score}", True, TEXT_COLOR)
        screen.blit(score_text, (10, 10))
        screen.blit(high_score_text, (10, 45))

    def draw_game_over(self):
        """绘制游戏结束画面"""
        # 半透明覆盖
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))
        
        # 游戏结束文字
        game_over_text = font_large.render("游戏结束", True, (255, 0, 0))
        game_over_rect = game_over_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 50))
        screen.blit(game_over_text, game_over_rect)
        
        # 最终分数
        score_text = font_medium.render(f"最终分数: {self.score}", True, TEXT_COLOR)
        score_rect = score_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 20))
        screen.blit(score_text, score_rect)
        
        # 重新开始提示
        restart_text = font_small.render("按 空格键 重新开始", True, TEXT_COLOR)
        restart_rect = restart_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 80))
        screen.blit(restart_text, restart_rect)
        
        # ESC退出提示
        esc_text = font_small.render("按 ESC 退出游戏", True, (180, 180, 180))
        esc_rect = esc_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 120))
        screen.blit(esc_text, esc_rect)

    def draw(self):
        """绘制所有元素"""
        self.draw_background()
        self.food.draw()
        self.snake.draw()
        self.draw_score()
        
        if self.game_over:
            self.draw_game_over()
        
        pygame.display.flip()

    def run(self):
        """游戏主循环"""
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            clock.tick(self.fps)
        
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()
