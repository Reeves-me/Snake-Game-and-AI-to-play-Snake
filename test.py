from game import game

done = False
while not done:
    reward, done, score = game.play_step([1, 0, 0])
    print(reward, done, score)