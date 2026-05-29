import pygame
import random
import sys

pygame.init()

# ---------------------------------------------------------
# SCREEN SETUP
# ---------------------------------------------------------
SCREEN_WIDTH = 900
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
png_caption = pygame.display.set_caption("Maths Quiz Game - Kids Theme")
clock = pygame.time.Clock()

# ---------------------------------------------------------
# COLORS
# ---------------------------------------------------------
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (80, 160, 255)
GREEN = (0, 200, 0)
RED = (230, 60, 60)
YELLOW = (255, 210, 60)
LIGHT_BLUE = (180, 220, 255)
LIGHT_GREEN = (200, 255, 200)
GREY = (220, 220, 220)

# ---------------------------------------------------------
# FONTS
# ---------------------------------------------------------
font_large = pygame.font.SysFont("Comic Sans MS", 48)
font_medium = pygame.font.SysFont("Comic Sans MS", 36)
font_small = pygame.font.SysFont("Comic Sans MS", 28)

# ---------------------------------------------------------
# BACKGROUND TEXTURE
# ---------------------------------------------------------
def draw_background():
    screen.fill(LIGHT_BLUE)
    for i in range(0, SCREEN_WIDTH, 120):
        pygame.draw.circle(screen, WHITE, (i, 80), 40)
        pygame.draw.circle(screen, WHITE, (i + 60, 150), 35)
        pygame.draw.circle(screen, WHITE, (i - 40, 200), 30)

# ---------------------------------------------------------
# GAME CLASS
# ---------------------------------------------------------
class MathsQuizGame:
    def __init__(self):
        self.state = "menu"
        self.score = 0
        self.question_count = 0
        self.max_questions = 10
        self.current_question = ""
        self.correct_answer = None
        self.options = []
        self.option_rects = []
        self.selected_option = None
        self.timer = 10
        self.time_limit = 10
        self.difficulty = "Easy"
        self.wrong_questions = []

        # Animation
        self.animation_scale = 1.0
        self.animating = False
        self.animation_timer = 0
        self.animation_correct = False
        self.animation_target = None  # index of option being animated

        # Final performance message
        self.performance_msg = ""

        self.setup_option_rects()

    # ---------------------------------------------------------
    # OPTION BUTTONS
    # ---------------------------------------------------------
    def setup_option_rects(self):
        y_start = 260
        w, h = 700, 70
        x = 100
        gap = 20
        self.option_rects = [pygame.Rect(x, y_start + i*(h+gap), w, h) for i in range(4)]

    # ---------------------------------------------------------
    # GENERATE QUESTION
    # ---------------------------------------------------------
    def generate_question(self):
        diff = str(self.difficulty).lower()

        if diff == "easy":
            a = random.randint(1, 10)
            b = random.randint(1, 10)
            op = random.choice(["+", "-"])
            self.time_limit = 12
        elif diff == "medium":
            a = random.randint(10, 50)
            b = random.randint(5, 50)
            op = random.choice(["+", "-", "*"])
            self.time_limit = 10
        else:
            a = random.randint(50, 200)
            b = random.randint(1, 50)
            op = random.choice(["+", "-", "*", "/"])
            self.time_limit = 8

        if op == "/":
            b = random.randint(1, max(1, min(20, b)))
            q = random.randint(2, 12)
            a = b * q

        question = f"{a} {op} {b}"
        try:
            answer = eval(question)
        except:
            answer = a + b

        options = [answer]
        attempts = 0
        while len(options) < 4 and attempts < 200:
            attempts += 1
            if abs(answer) <= 10:
                fake = answer + random.randint(-6, 6)
            else:
                fake = answer + random.randint(-int(abs(answer) * 0.2), int(abs(answer) * 0.2) + 1)

            if answer >= 0 and fake < 0:
                continue
            if fake not in options:
                options.append(fake)

        while len(options) < 4:
            options.append(options[-1] + 1)

        random.shuffle(options)

        self.correct_answer = answer
        self.current_question = question
        self.options = options

        self.timer = self.time_limit

    def draw_text(self, text, font, color, x, y):
        screen.blit(font.render(text, True, color), (x, y))

    # ---------------------------------------------------------
    # MENU
    # ---------------------------------------------------------
    def draw_menu(self):
        draw_background()
        title = font_large.render("Maths Quiz Game!", True, BLUE)
        screen.blit(title, (250, 40))
        instructions = [
            "Welcome! Solve fun maths questions!",
            "Each question has 4 options.",
            "Select answers before time runs out!",
            "Choose your difficulty to begin!"
        ]
        y = 120
        for line in instructions:
            screen.blit(font_small.render(line, True, BLACK), (200, y))
            y += 35
        buttons = {
            "Easy": pygame.Rect(320, 280, 260, 70),
            "Medium": pygame.Rect(320, 360, 260, 70),
            "Hard": pygame.Rect(320, 440, 260, 70)
        }
        for name, rect in buttons.items():
            pygame.draw.rect(screen, WHITE, rect, border_radius=20)
            pygame.draw.rect(screen, BLUE, rect, 4, border_radius=20)
            self.draw_text(name, font_medium, BLACK, rect.x+70, rect.y+15)
        return buttons

    # ---------------------------------------------------------
    # QUIZ UI + BOUNCE EFFECT
    # ---------------------------------------------------------
    def draw_quiz(self):
        draw_background()

        # Score and Timer
        self.draw_text(f"Score: {self.score}", font_medium, BLACK, 30, 20)
        self.draw_text(f"Time: {self.timer}", font_medium, RED if self.timer <= 3 else BLACK, 750, 20)

        # Bounce Animation: scale affects the question card only (subtle)
        scale = self.animation_scale

        question_card = pygame.Rect(100, 120, int(700 * scale), int(150 * scale))
        pygame.draw.rect(screen, WHITE, question_card, border_radius=25)
        pygame.draw.rect(screen, BLUE if not self.animating else (GREEN if self.animation_correct else RED), question_card, 6, border_radius=25)

        q_surface = font_large.render(self.current_question, True, BLACK)
        screen.blit(q_surface, (SCREEN_WIDTH//2 - q_surface.get_width()//2, 165))

        for i, rect in enumerate(self.option_rects):
            r = rect.copy()
            if self.animating and self.animation_target == i:
                if self.animation_correct:
                    # small upward bob
                    r.y -= min(12, self.animation_timer * 2)
                else:
                    # shake horizontally
                    offset = (-1) ** self.animation_timer * 6
                    r.x += offset

            pygame.draw.rect(screen, WHITE, r, border_radius=20)
            pygame.draw.rect(screen, BLUE, r, 4, border_radius=20)
            # safe guard if options list shorter
            opt_text = str(self.options[i]) if i < len(self.options) else ""
            self.draw_text(f"{i+1}.  {opt_text}", font_medium, BLACK, r.x+20, r.y+18)

        # Animate scale progression
        if self.animating:
            self.animation_timer += 1
            if self.animation_timer < 6:
                self.animation_scale = 1.12
            elif self.animation_timer < 12:
                self.animation_scale = 1.0
            else:
                self.animating = False
                self.animation_timer = 0
                self.animation_scale = 1.0
                self.question_count += 1
                if self.question_count > self.max_questions:
                    # compute performance message
                    score = self.score
                    if score >= 8:
                        self.performance_msg = "Amazing! You crushed it!"
                    elif score >= 5:
                        self.performance_msg = "Nice work! Keep practicing!"
                    else:
                        self.performance_msg = "Don't worry — try again for a higher score!"
                    self.state = "result"
                else:
                    self.generate_question()

    # ---------------------------------------------------------
    # RESULT SCREEN + PERFORMANCE MESSAGE
    # ---------------------------------------------------------
    def draw_result(self):
        draw_background()
        self.draw_text("Quiz Finished!", font_large, BLUE, 300, 40)
        self.draw_text(f"Final Score: {self.score}/{self.max_questions}", font_medium, BLACK, 300, 120)

        # Show performance message
        self.draw_text(self.performance_msg, font_medium, BLACK, 150, 170)

        self.play_again_btn = pygame.Rect(320, 500, 260, 70)
        pygame.draw.rect(screen, WHITE, self.play_again_btn, border_radius=20)
        pygame.draw.rect(screen, BLUE, self.play_again_btn, 4, border_radius=20)
        self.draw_text("Play Again", font_medium, BLACK, 350, 515)

        y = 230
        self.draw_text("Incorrect Answers:", font_medium, RED, 40, y)
        y += 50
        for q, a in self.wrong_questions:
            self.draw_text(f"{q} = {a}", font_small, BLACK, 40, y)
            y += 35

    # ---------------------------------------------------------
    # GAME LOOP
    # ---------------------------------------------------------
    def run(self):
        timer_event = pygame.USEREVENT + 1
        pygame.time.set_timer(timer_event, 1000)

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()

                if self.state == "menu":
                    buttons = self.draw_menu()
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        for name, rect in buttons.items():
                            if rect.collidepoint(event.pos):
                                self.difficulty = name
                                self.state = "quiz"
                                self.question_count = 1
                                self.score = 0
                                self.wrong_questions = []
                                self.generate_question()

                elif self.state == "quiz":
                    if event.type == pygame.MOUSEBUTTONDOWN and not self.animating:
                        for i, rect in enumerate(self.option_rects):
                            if rect.collidepoint(event.pos):
                                self.selected_option = i
                                # start animation
                                self.animating = True
                                self.animation_timer = 0
                                self.animation_target = i
                                if i < len(self.options) and self.options[i] == self.correct_answer:
                                    self.animation_correct = True
                                    self.score += 1
                                else:
                                    self.animation_correct = False
                                    self.wrong_questions.append((self.current_question, self.correct_answer))

                if event.type == timer_event and self.state == "quiz" and not self.animating:
                    self.timer -= 1
                    if self.timer <= 0:
                        self.wrong_questions.append((self.current_question, self.correct_answer))
                        self.question_count += 1
                        if self.question_count > self.max_questions:
                            score = self.score
                            if score >= 8:
                                self.performance_msg = "Amazing! You crushed it!"
                            elif score >= 5:
                                self.performance_msg = "Nice work! Keep practicing!"
                            else:
                                self.performance_msg = "Don't worry — try again for a higher score!"
                            self.state = "result"
                        else:
                            self.generate_question()

            # Draw states
            if self.state == "menu":
                self.draw_menu()
            elif self.state == "quiz":
                self.draw_quiz()
            elif self.state == "result":
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if hasattr(self, 'play_again_btn') and self.play_again_btn.collidepoint(pygame.mouse.get_pos()):
                        # reset and go to menu
                        self.state = "menu"
                        self.score = 0
                        self.question_count = 0
                        self.wrong_questions = []
                        self.selected_option = None
                        self.timer = self.time_limit
                self.draw_result()

            pygame.display.update()
            clock.tick(60)

game = MathsQuizGame()
game.run()
