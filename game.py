import pygame, sys, random
from pygame.math import Vector2

pygame.init()

title_font = pygame.font.Font(None, 60)
score_font = pygame.font.Font(None, 40)

# reset function s.t. the agent can reset and start a new game
# implent a reward for the agent
# play(action) -> direction
# Track current frame (game_iteration)
# is_collision function to check if the end was via collision

#Colors
green = (173, 204, 96)
dark_Green = (43, 51, 24)

cell_size = 30
number_of_cells = 25

OFF_SET = 75

class Food:
    def __init__(self, snake_body):
        self.position = self.generate_random_pos(snake_body) # generates a random position for the food when the game starts

    # Display Surface -> A blank canvas that we can draw on and display to the user, only one can be created per game
    #   -> It is the screen
    # Surface -> A blank canvas that we can draw on and display to the user, many surfaces can be created per game
    # Rect -> Rectangles used for positioning and collision detection
    def draw(self):
        food_rect = pygame.Rect(OFF_SET + self.position.x * cell_size, OFF_SET + self.position.y * cell_size, cell_size, cell_size)
        screen.blit(food_surface, food_rect) # uses the image for the food and draws it on the screen in x, y

    def generate_random_cell(self):
        x = random.randint(0, number_of_cells - 1) # generates a random x coordinate for the food
        y = random.randint(0, number_of_cells - 1) # generates a random y coordinate for the food
        return Vector2(x,y)
    
    def generate_random_pos(self, snake_body):
        position = self.generate_random_cell()
        while position in snake_body:
            position = self.generate_random_cell()
        return position # returns the random position of the food

class Snake:
    def __init__(self):
        self.body = [Vector2(6,9), Vector2(5,9), Vector2(4,9)]
        self.direction = Vector2(1,0)
        self.add_segment = False
        self.eat_sound = pygame.mixer.Sound("Sounds/eat.mp3")
        self.wall_hit_sound = pygame.mixer.Sound("Sounds/wall.mp3")

    def draw(self): 
        for segment in self.body:
            segment_rect = (OFF_SET + segment.x * cell_size, OFF_SET + segment.y * cell_size, cell_size, cell_size)
            pygame.draw.rect(screen, dark_Green, segment_rect, 0, 7)

    def update(self):
        self.body.insert(0, self.body[0] + self.direction)
        if self.add_segment == True:
            self.add_segment = False
        else: 
            self.body = self.body[:-1]

    def reset(self):
        self.body = [Vector2(6,9), Vector2(5,9), Vector2(4,9)]
        self.direction = Vector2(1,0)

class Game:
    def __init__(self):
        self.snake = Snake()
        self.food = Food(self.snake.body)
        self.add_segment = False
        self.state = "RUNNING"
        self.score = 0
        self.frames = 0

    def draw(self):
        self.food.draw()
        self.snake.draw()

    def update(self):
        if self.state == "RUNNING":
            self.snake.update()
            self.check_collision_with_food()
            self.check_collisions_with_edges()
            self.check_collision_with_tail()

    def check_collision_with_food(self):
        if self.snake.body[0] == self.food.position:
            self.food.position = self.food.generate_random_pos(self.snake.body)
            self.snake.add_segment = True
            self.score += 1
            self.snake.eat_sound.play()

    def reset(self):
        self.snake.reset()
        self.food.position = self.food.generate_random_pos(self.snake.body)
        self.snake.add_segment = False
        self.score = 0
        self.frames = 0

    def game_over(self):
        self.reset()
        self.state = "STOPPED"
        self.snake.wall_hit_sound.play()

    def hits_edge(self, point): # returns a boolean of true if it does and false otherwise
        return (point.x < 0 or point.x >= number_of_cells or point. y < 0 or point.y >= number_of_cells)

    def hits_tail(self, point):
        return point in self.snake.body[1:]

    def is_collision(self, point = None):
        if point is None:
            point = self.snake.body[0]
        return self.hits_edge(point) or self.hits_tail(point)
    
    def check_collisions_with_edges(self):
        if self.hits_edge(self.snake.body[0]):
            self.game_over()

    def check_collision_with_tail(self):
        if self.hits_tail(self.snake.body[0]):
            self.game_over()

    def play_step(self, action):
        self.frames += 1
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        # [1,0,0] straight, [0,1,0] right, [0,0,1] left
        d = self.snake.direction
        if action == [0, 1, 0]:
            self.snake.direction = Vector2(-d.y, d.x)
        elif action == [0, 0, 1]:
            self.snake.direction = Vector2(d.y, -d.x)

        self.snake.update()

        if self.is_collision() or self.frames > 100 * len(self.snake.body):
            return -10, True, self.score

        reward = 0
        if self.snake.body[0] == self.food.position:
            self.food.position = self.food.generate_random_pos(self.snake.body)
            self.snake.add_segment = True
            self.score += 1
            reward = 10

        self.draw_screen()
        clock.tick(40)
        return reward, False, self.score

    def draw_screen(self):
        screen.fill(green)
        pygame.draw.rect(screen, dark_Green, (OFF_SET-5, OFF_SET-5, cell_size*number_of_cells+10, cell_size*number_of_cells+10), 5)
        self.draw()
        title_surface = title_font.render("Retro Snake", True, dark_Green)
        score_surface = score_font.render(str(self.score), True, dark_Green)
        screen.blit(title_surface, (OFF_SET-5, 20))
        screen.blit(score_surface, (OFF_SET-5, OFF_SET + cell_size*number_of_cells + 10))
        pygame.display.update()
    

##### Declare Objects for the Game ######

screen = pygame.display.set_mode((2*OFF_SET + number_of_cells * cell_size, 2*OFF_SET + number_of_cells * cell_size)) # is the window size of the game and uses a top left coordinate system
pygame.display.set_caption("Snake Game")
clock = pygame.time.Clock() # controls the frame rate of the game

game = Game()
food_surface = pygame.image.load("Graphics/pellet.png").convert_alpha() # loads the food image and converts it to a format that can be used by pygame

###### The Call to Run the Game #######

if __name__ == "__main__":
    snake_update = pygame.USEREVENT
    pygame.time.set_timer(snake_update, 200) # sets update interval to 200 miliseconds

    while True: 
        for event in pygame.event.get(): # takes the events and puts them in a list
            if event.type == snake_update:
                game.update()
            if event.type == pygame.QUIT: # checks if the event is a quit event
                pygame.quit() # quits the game
                sys.exit() # exits the program

            if event.type == pygame.KEYDOWN: # Checks for the key inputs to move the snake
                if game.state == "STOPPED":
                    game.state = "RUNNING"
                if event.key == pygame.K_UP and game.snake.direction != Vector2(0,1):
                    game.snake.direction = Vector2(0, -1)
                if event.key == pygame.K_DOWN and game.snake.direction != Vector2(0, -1):
                    game.snake.direction = Vector2(0, 1)
                if event.key == pygame.K_LEFT and game.snake.direction != Vector2(1, 0):
                    game.snake.direction = Vector2(-1,0 )
                if event.key == pygame.K_RIGHT and game.snake.direction != Vector2(-1, 0):
                    game.snake.direction = Vector2(1, 0)

        # Drawing
        game.draw_screen()
        clock.tick(60) # sets the frame rate of the game to 60 frames per second