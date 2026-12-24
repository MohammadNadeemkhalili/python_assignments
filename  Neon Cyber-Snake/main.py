import turtle
import time
import random

# --- Configuration & Theme ---
BG_COLOR = "#0D0D1A"       # Deep midnight cyber background
GRID_COLOR = "#1A1A33"     # Subtle neon grid lines
HEAD_COLOR = "#00FFCC"     # Bright cyan snake head
BODY_COLOR = "#00B38F"     # Teal snake body
FOOD_COLOR = "#FF007F"     # Neon magenta energy core
TEXT_COLOR = "#FFFFFF"     # Crisp white HUD text

DELAY = 0.09               # Initial game speed (lower = faster)
SCORE = 0
HIGH_SCORE = 0

# --- Screen Setup ---
screen = turtle.Screen()
screen.title("NEON CYBER-SNAKE")
screen.bgcolor(BG_COLOR)
screen.setup(width=640, height=680)
screen.tracer(0)  # Turns off automatic screen updates for smooth animation

# --- Draw Cyber Grid & Border ---
grid_pen = turtle.Turtle()
grid_pen.speed(0)
grid_pen.color(GRID_COLOR)
grid_pen.penup()
grid_pen.hideturtle()

# Draw grid lines
for x in range(-280, 281, 20):
    grid_pen.goto(x, 260)
    grid_pen.pendown()
    grid_pen.goto(x, -280)
    grid_pen.penup()

for y in range(-280, 261, 20):
    grid_pen.goto(-280, y)
    grid_pen.pendown()
    grid_pen.goto(280, y)
    grid_pen.penup()

# Draw glowing arena border
grid_pen.color(HEAD_COLOR)
grid_pen.pensize(3)
grid_pen.goto(-280, 260)
grid_pen.pendown()
for _ in range(2):
    grid_pen.forward(560)
    grid_pen.right(90)
    grid_pen.forward(540)
    grid_pen.right(90)
grid_pen.penup()

# --- Snake Head ---
head = turtle.Turtle()
head.speed(0)
head.shape("square")
head.color(HEAD_COLOR)
head.penup()
head.goto(0, 0)
head.direction = "stop"

# --- Energy Core (Food) ---
food = turtle.Turtle()
food.speed(0)
food.shape("circle")
food.color(FOOD_COLOR)
food.penup()
food.goto(0, 100)

segments = []

# --- HUD / Scoreboard ---
hud = turtle.Turtle()
hud.speed(0)
hud.color(TEXT_COLOR)
hud.penup()
hud.hideturtle()
hud.goto(0, 285)

def update_hud(status="USE ARROW KEYS OR WASD TO MOVE"):
    hud.clear()
    hud.write(
        f"SCORE: {SCORE}   |   HIGH SCORE: {HIGH_SCORE}\n{status}",
        align="center",
        font=("Consolas", 13, "bold")
    )

update_hud()

# --- Movement Controls ---
def go_up():
    if head.direction != "down":
        head.direction = "up"

def go_down():
    if head.direction != "up":
        head.direction = "down"

def go_left():
    if head.direction != "right":
        head.direction = "left"

def go_right():
    if head.direction != "left":
        head.direction = "right"

def move():
    if head.direction == "up":
        head.sety(head.ycor() + 20)
    elif head.direction == "down":
        head.sety(head.ycor() - 20)
    elif head.direction == "left":
        head.setx(head.xcor() - 20)
    elif head.direction == "right":
        head.setx(head.xcor() + 20)

def reset_game():
    global SCORE, DELAY
    time.sleep(0.6)
    head.goto(0, 0)
    head.direction = "stop"

    # Hide old body segments
    for seg in segments:
        seg.goto(1000, 1000)
    segments.clear()

    SCORE = 0
    DELAY = 0.09
    update_hud("SYSTEM REBOOTED! PRESS ANY KEY TO START")

# --- Keyboard Bindings ---
screen.listen()
screen.onkeypress(go_up, "Up")
screen.onkeypress(go_down, "Down")
screen.onkeypress(go_left, "Left")
screen.onkeypress(go_right, "Right")
screen.onkeypress(go_up, "w")
screen.onkeypress(go_down, "s")
screen.onkeypress(go_left, "a")
screen.onkeypress(go_right, "d")

# --- Main Game Loop ---
try:
    while True:
        screen.update()

        # Check wall collision
        if (
            head.xcor() > 260
            or head.xcor() < -260
            or head.ycor() > 240
            or head.ycor() < -260
        ):
            update_hud("CRASHED INTO FIREWALL!")
            reset_game()

        # Check food collision
        if head.distance(food) < 20:
            # Move food to a random grid-aligned spot
            x = random.randint(-13, 13) * 20
            y = random.randint(-13, 12) * 20
            food.goto(x, y)

            # Add a new segment to the snake
            new_segment = turtle.Turtle()
            new_segment.speed(0)
            new_segment.shape("square")
            new_segment.color(BODY_COLOR)
            new_segment.penup()
            segments.append(new_segment)

            # Speed up slightly & update score
            DELAY = max(0.04, DELAY - 0.002)
            SCORE += 10
            if SCORE > HIGH_SCORE:
                HIGH_SCORE = SCORE
            update_hud("SYSTEM ONLINE")

        # Move the end segments first in reverse order
        for index in range(len(segments) - 1, 0, -1):
            x = segments[index - 1].xcor()
            y = segments[index - 1].ycor()
            segments[index].goto(x, y)

        # Move segment 0 to where the head is
        if len(segments) > 0:
            segments[0].goto(head.xcor(), head.ycor())

        move()

        # Check self-collision
        for segment in segments:
            if segment.distance(head) < 20:
                update_hud("SELF-COLLISION DETECTED!")
                reset_game()

        time.sleep(DELAY)

except turtle.Terminator:
    # Clean exit when closing the window
    pass
