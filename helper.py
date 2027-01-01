import matplotlib
matplotlib.use("Agg")  # no graph window, so it can't clash with pygame
import matplotlib.pyplot as plt

def plot(scores, mean_scores):
    plt.clf()
    plt.title('Training...')
    plt.xlabel('Number of Games')
    plt.ylabel('Score')
    plt.plot(scores, label='Score')
    plt.plot(mean_scores, label='Average')
    plt.ylim(bottom=0)
    plt.legend()
    plt.savefig('progress.png')