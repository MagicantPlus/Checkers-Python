from src.UI import UI
from src.Game import Game
from src.Board import Board
from src.GUI import GUI


def main():
    board = Board()
    game = Game(board)

    print("Choose interface:")
    print("1. Console UI")
    print("2. Graphical UI")

    try:
        while True:
            try:
                choice = int(input("Select interface: "))
                if choice in [1, 2]:
                    break
                raise ValueError
            except ValueError:
                print("Invalid input. Enter 1 or 2.")
    except KeyboardInterrupt:
        print("\nGoodbye!")
        return

    if choice == 1:
        ui = UI(game)
    else:
        ui = GUI(game)

    ui.start()


if __name__ == "__main__":
    main()
