import heapq
import math
from statistics import pstdev

def predict(observation, readings):
    previous = readings[:-1]
    scales = [pstdev(column) or 1 for column in zip(*previous)]

    def distance(index):
        return sum(((value - target) / scale) ** 2
                   for value, target, scale in zip(previous[index], observation, scales))

    nearest = heapq.nsmallest(5, range(len(previous)), key=distance)
    weights = [1 / (0.1 + math.sqrt(distance(index))) for index in nearest]
    total = sum(weights)
    return [sum(readings[index + 1][column] * weight
                for index, weight in zip(nearest, weights)) / total
            for column in range(3)]



