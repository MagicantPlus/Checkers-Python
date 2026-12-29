from src.Game import Game


class UI:
    def __init__(self, game: Game) -> None:
        self._game = game

    def start(self) -> None:
        try:
            self._print_main_menu()
            option = self._read_integer("Select option: ", 1, 2)
            if option == 1:
                self._game.depth = self._read_integer("Enter the computer's depth: ", 2, 13)
                self._print_color_menu()
                color_option = self._read_integer("Select color: ", 1, 2)
                self._game.human_player = Game.BLACK if color_option == 1 else Game.WHITE
                if self._game.human_player == Game.BLACK:
                    print("You are playing as Black (⚫, rows 6-8).")
                else:
                    print("You are playing as White (⚪, rows 1-3).")
                self._start_game()
            else:
                print("Goodbye!")
        except KeyboardInterrupt:
            print("\nGoodbye!")

    def _print_board(self) -> None:
        print(self._game.draw_board())

    def _start_game(self) -> None:
        while not self._game.is_over():
            while not self._game.is_over() and self._game.is_human_turn():
                self._print_board()
                if self._game.forced_piece is not None:
                    print(f"You must continue capturing with piece at ({self._game.forced_piece[0] + 1}, {self._game.forced_piece[1] + 1})!")
                piece_row = self._read_integer("Enter your piece's row: ", 1, 8) - 1
                piece_col = self._read_integer("Enter your piece's column: ", 1, 8) - 1
                dest_row = self._read_integer("Enter the destination row: ", 1, 8) - 1
                dest_col = self._read_integer("Enter the destination column: ", 1, 8) - 1
                if self._game.make_human_move(piece_row, piece_col, dest_row, dest_col):
                    print("You moved!")
                elif self._game.forced_piece is None and self._game.has_captures(self._game.human_player):
                    print("Invalid move! Captures are mandatory.")
                else:
                    print("Invalid move!")

            if self._game.is_over():
                break

            while not self._game.is_over() and self._game.is_computer_turn():
                self._print_board()
                self._game.make_computer_move()
                print("The computer moved!")

        self._print_board()
        winner = self._game.get_winner()
        if winner == self._game.human_player:
            print("You won!")
        else:
            print("You lost!")

    @staticmethod
    def _print_main_menu() -> None:
        print("===== CHECKERS =====")
        print("Available options:")
        print("1. Start game")
        print("2. Exit")

    @staticmethod
    def _print_color_menu() -> None:
        print("Choose your color:")
        print("1. Black (moves first)")
        print("2. White (computer moves first)")

    @staticmethod
    def _read_integer(message: str, low: int, high: int) -> int:
        while True:
            try:
                value = int(input(message))
                if not low <= value <= high:
                    raise ValueError
                break
            except ValueError:
                print(f"Invalid input. Enter an integer between {low} and {high}.")
        return value
