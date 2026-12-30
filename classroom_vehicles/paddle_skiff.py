"""A rear gyro and two reversed paddles on the same axle line."""
from examples.fllcasts import paddle as example
from fllcasts import Paddle
from model_base import Model


class PaddleSkiff(Paddle):
    """Forward is the EV3 end of the runners."""


MODEL = Model(45544, "Paddle Skiff", PaddleSkiff, "paddle-skiff",
              {"B": "large", "C": "large", "2": "gyro"}, roles=PaddleSkiff.roles)
DESCRIPTION = "Measure the starting direction, pivot twelve degrees and recover the first heading"
MAX_ITERATIONS = 25
INPUTS = {2: (32, (0, 0, 5, 1, 0, 0, 0, 5, 10, 12, 12, 12, 7, 2, 0, 0))}
