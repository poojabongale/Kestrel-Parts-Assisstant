"""Ask the assistant a question:  python -m app.cli "price of KH-GP-5210-B" """
import sys

from app.answer import answer

if __name__ == "__main__":
    print(answer(" ".join(sys.argv[1:])))
