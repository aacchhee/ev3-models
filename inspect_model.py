"""Inspect the EV3 and compare connected devices with a model's expected wiring."""

from inspect_brick import main
from models import PROFILES


if __name__ == "__main__":
    main(PROFILES)
