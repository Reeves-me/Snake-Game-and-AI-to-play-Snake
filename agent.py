import random
import torch
import numpy as np
from collections import deque
from game import game, Vector2
from model import Linear_QNet, QTrainer
from helper import plot

# Constants
MAX_MEMORY = 100_000
BATCH_SIZE = 1000
LR = 0.001 # Learning rate

# Initialize agent class
class Agent:

    def __init__(self):
        self.number_games = 0
        self.epsilon = 0 # parameter to control the randomnees
        self.gamma = 0.9 # discount rate, must be smaller than one 
        self.memory = deque(maxlen = MAX_MEMORY) # Updates memory if maxed with popleft() and adds newest
        self.model = Linear_QNet(11, 256, 3)
        self.trainer = QTrainer(self.model, lr = LR, gamma = self.gamma)

    def get_state(self, game):
        head = game.snake.body[0]

        point_l = head + Vector2(-1, 0)
        point_r = head + Vector2(1, 0)
        point_u = head + Vector2(0, -1)
        point_d = head + Vector2(0, 1)

        dir_l = game.snake.direction == Vector2(-1, 0)
        dir_r = game.snake.direction == Vector2(1, 0)
        dir_u = game.snake.direction == Vector2(0, -1)
        dir_d = game.snake.direction == Vector2(0, 1)

        state = [
            # Check collisions straight
            (dir_r and game.is_collision(point_r)) or 
            (dir_l and game.is_collision(point_l)) or 
            (dir_u and game.is_collision(point_u)) or 
            (dir_d and game.is_collision(point_d)),

            # Check Collisions right
            (dir_u and game.is_collision(point_r)) or 
            (dir_d and game.is_collision(point_l)) or 
            (dir_l and game.is_collision(point_u)) or 
            (dir_r and game.is_collision(point_d)),

            # Check Collisions left
            (dir_d and game.is_collision(point_r)) or 
            (dir_u and game.is_collision(point_l)) or 
            (dir_r and game.is_collision(point_u)) or 
            (dir_l and game.is_collision(point_d)),

            # Move direction
            dir_l, 
            dir_r, 
            dir_u, 
            dir_d,

            # Food location
            game.food.position.x < head.x,  # food left
            game.food.position.x > head.x,  # food right
            game.food.position.y < head.y,  # food up
            game.food.position.y > head.y   # food down
        ]
        return np.array(state, dtype=int) # will convert true/false to 0/1

    def remember(self, state, action, reward, next_state, game_over):
        self.memory.append((state, action, reward, next_state, game_over)) # returns as one tuple and popleft if MAX_MEMORY is reached

    def train_long_memory(self):
        if len(self.memory) > BATCH_SIZE:
            mini_sample = random.sample(self.memory, BATCH_SIZE) # reutrns list of tuples
        else:
            mini_sample = self.memory

        states, actions, rewards, next_states, game_overs = zip(*mini_sample)
        self.trainer.train_step(states, actions, rewards, next_states, game_overs)

    def train_short_memory(self, state, action, reward, next_state, game_over): # with only one step
        self.trainer.train_step(state, action, reward, next_state, game_over)

    def get_action(self, state):
        # random moves: tradeoff exploration / exploitation
        # exploration is to explore the enviroment and understand the goal
        # with more exploration it results in more epxloitation and less randomization

        self.epsilon = 80 - self.number_games # the smaller the episolon the less random it will be
        final_move = [0,0,0]
        if random.randint(0,200) < self.epsilon:
            move = random.randint(0, 2)
            final_move[move] = 1
        else: 
            state0 = torch.tensor(state, dtype = torch.float)
            prediction = self.model(state0)
            move = torch.argmax(prediction).item()
            final_move[move] = 1

        return final_move

def train():
    plot_scores = []
    plot_mean_scores = []
    total_score = 0
    record = 0
    agent = Agent()
    while True: # training loop

        # get old state on the current state
        state_old = agent.get_state(game)

        #get move based on current state
        final_move = agent.get_action(state_old)

        #perform move and get new state
        reward, game_over, score = game.play_step(final_move)
        state_next = agent.get_state(game)

        #train short memory
        agent.train_short_memory(state_old, final_move, reward, state_next, game_over)

        #remember
        agent.remember(state_old, final_move, reward, state_next, game_over)

        if game_over:
            #train long memory (replay memory and trains on past games)
            game.reset()
            agent.number_games += 1
            agent.train_long_memory()

            if score > record:
                record = score
                agent.model.save()

            print('Game', agent.number_games, 'Score', score, 'Record', record)

            plot_scores.append(score)
            total_score += score
            mean_score = total_score / agent.number_games
            plot_mean_scores.append(mean_score)
            plot(plot_scores, plot_mean_scores)

if __name__ == '__main__':
    train()
