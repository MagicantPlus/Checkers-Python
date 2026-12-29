import tkinter as tk
from src.Game import Game

class GUI:
    LIGHT_SQUARE = "#F0D9B5"
    DARK_SQUARE = "#B58863"
    SELECTED_SQUARE = "#F6F669"
    HIGHLIGHT_SQUARE = "#7FC97F"

    PIECE_SYMBOLS = {
        Game.EMPTY: ("", "#111111"),
        Game.BLACK_MAN: ("●", "#111111"),
        Game.BLACK_KING: ("♚", "#111111"),
        Game.WHITE_MAN: ("●", "#FFFFFF"),
        Game.WHITE_KING: ("♚", "#FFFFFF"),
    }

    def __init__(self, game: Game) -> None:
        self._game = game
        self._selected: tuple[int, int] | None = None
        self._computer_job: str | None = None
        self._root: tk.Tk | None = None
        self._buttons: list[list[tk.Button]] = []
        self._status_label: tk.Label | None = None
        self._depth_var: tk.StringVar | None = None
        self._color_var: tk.StringVar | None = None

    def start(self) -> None:
        self._root = tk.Tk()
        self._root.title("Checkers")
        self._root.resizable(False, False)

        controls = tk.Frame(self._root, padx=8, pady=6)
        controls.pack()

        self._depth_var = tk.StringVar(value="4")
        tk.Label(controls, text="Depth:").pack(side=tk.LEFT)
        tk.Spinbox(controls, from_=2, to=13, width=4, textvariable=self._depth_var).pack(side=tk.LEFT, padx=(4, 12))

        self._color_var = tk.StringVar(value="Black")
        tk.Label(controls, text="Color:").pack(side=tk.LEFT)
        tk.OptionMenu(controls, self._color_var, "Black", "White").pack(side=tk.LEFT, padx=(4, 12))

        tk.Button(controls, text="New Game", command=self._start_new_game).pack(side=tk.LEFT)

        self._status_label = tk.Label(self._root, text="", font=("Arial", 11, "bold"), pady=4)
        self._status_label.pack()

        board_frame = tk.Frame(self._root)
        board_frame.pack(padx=8, pady=(0, 8))

        self._buttons = []
        for row in range(8):
            row_buttons = []
            for col in range(8):
                button = tk.Button(
                    board_frame,
                    width=3,
                    height=1,
                    font=("Arial", 22, "bold"),
                    relief=tk.FLAT,
                    command=lambda r=row, c=col: self._on_cell_click(r, c),
                )
                button.grid(row=row, column=col)
                row_buttons.append(button)
            self._buttons.append(row_buttons)

        self._start_new_game()
        self._root.mainloop()

    def _start_new_game(self) -> None:
        try:
            depth = int(self._depth_var.get())
            if not 2 <= depth <= 13:
                raise ValueError
        except ValueError:
            self._status_label.config(text="Depth must be an integer between 2 and 13.")
            return

        if self._computer_job is not None:
            self._root.after_cancel(self._computer_job)
            self._computer_job = None

        self._game.depth = depth
        self._game.reset()
        self._game.human_player = Game.BLACK if self._color_var.get() == "Black" else Game.WHITE
        self._selected = None
        self._refresh_board()

        if self._game.is_computer_turn():
            self._schedule_computer_move()

    def _on_cell_click(self, row: int, col: int) -> None:
        if self._game.is_over() or not self._game.is_human_turn():
            return

        valid_moves = self._game.get_valid_moves(self._game.human_player)

        if self._selected is not None and [self._selected[0], self._selected[1], row, col] in valid_moves:
            self._game.make_human_move(self._selected[0], self._selected[1], row, col)
            if self._game.forced_piece is not None:
                self._selected = tuple(self._game.forced_piece)
            else:
                self._selected = None
            self._refresh_board()

            if not self._game.is_over() and self._game.is_computer_turn():
                self._schedule_computer_move()
            return

        if any(move[0] == row and move[1] == col for move in valid_moves):
            self._selected = (row, col)
            self._refresh_board()
        elif self._game.forced_piece is None:
            self._selected = None
            self._refresh_board()

    def _schedule_computer_move(self) -> None:
        self._status_label.config(text="Computer is thinking...")
        self._root.update_idletasks()
        self._computer_job = self._root.after(200, self._run_computer_move)

    def _run_computer_move(self) -> None:
        self._computer_job = None
        if self._game.is_over() or not self._game.is_computer_turn():
            return

        self._game.make_computer_move()
        self._refresh_board()

        if not self._game.is_over() and self._game.is_computer_turn():
            self._schedule_computer_move()

    def _refresh_board(self) -> None:
        valid_destinations = set()
        if not self._game.is_over() and self._game.is_human_turn() and self._selected is not None:
            for move in self._game.get_valid_moves(self._game.human_player):
                if (move[0], move[1]) == self._selected:
                    valid_destinations.add((move[2], move[3]))

        for row in range(8):
            for col in range(8):
                piece = self._game.get_piece(row, col)
                symbol, fg = self.PIECE_SYMBOLS[piece]

                if (row, col) == self._selected:
                    bg = self.SELECTED_SQUARE
                elif (row, col) in valid_destinations:
                    bg = self.HIGHLIGHT_SQUARE
                elif (row + col) % 2 == 1:
                    bg = self.DARK_SQUARE
                else:
                    bg = self.LIGHT_SQUARE

                self._buttons[row][col].config(text=symbol, fg=fg, bg=bg, activebackground=bg, activeforeground=fg)

        if self._game.is_over():
            if self._game.get_winner() == self._game.human_player:
                self._status_label.config(text="You won!")
            else:
                self._status_label.config(text="You lost!")
        elif self._game.is_computer_turn():
            self._status_label.config(text="Computer is thinking...")
        elif self._game.forced_piece is not None:
            self._status_label.config(text="You must continue capturing!")
        else:
            color_name = "Black" if self._game.human_player == Game.BLACK else "White"
            text = f"Your turn ({color_name})"
            if self._game.has_captures(self._game.human_player):
                text += " — capture is mandatory!"
            self._status_label.config(text=text)
