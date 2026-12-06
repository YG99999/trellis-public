import os  # noqa
import sys

from stats import average


if __name__ == "__main__":
    numbers = [float(arg) for arg in sys.argv[1:]]
    print(f"average: {average(numbers)}")
