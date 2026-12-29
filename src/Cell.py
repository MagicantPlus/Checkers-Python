class Cell:
    BLACK_KING = -2
    BLACK_MAN = -1
    EMPTY = 0
    WHITE_MAN = 1
    WHITE_KING = 2

    WHITE_CELL = 1
    BLACK_CELL = 0

    SYMBOL_WHITE_CELL = "⬜"
    SYMBOL_BLACK_CELL = "⬛"
    SYMBOL_WHITE_MAN = "⚪"
    SYMBOL_BLACK_MAN = "⚫"
    SYMBOL_WHITE_KING = "♔"
    SYMBOL_BLACK_KING = "♚"

    def __init__(self, color: int, piece: int = EMPTY) -> None:
        """
        Initializes a board cell with a background color and an optional piece
        :param color: cell color (WHITE_CELL or BLACK_CELL)
        :param piece: piece value occupying the cell (defaults to EMPTY)
        :raises ValueError: if color or piece is invalid
        """
        self.color = color
        self.piece = piece

    @property
    def piece(self) -> int:
        return self._piece

    @piece.setter
    def piece(self, value: int) -> None:
        if value not in [self.BLACK_KING, self.BLACK_MAN, self.EMPTY, self.WHITE_MAN, self.WHITE_KING]:
            raise ValueError(f"Piece must be either {self.BLACK_KING}, {self.BLACK_MAN}, {self.EMPTY}, {self.WHITE_MAN} or {self.WHITE_KING}")
        self._piece = value

    @property
    def color(self) -> int:
        return self._color

    @color.setter
    def color(self, value: int) -> None:
        if value not in [self.WHITE_CELL, self.BLACK_CELL]:
            raise ValueError(f"Cell color must be {self.WHITE_CELL} or {self.BLACK_CELL}")
        self._color = value

    def draw(self) -> str:
        """
        Returns the display symbol for this cell
        :return: emoji/symbol string representing the cell or its piece
        """
        if self.piece == self.EMPTY:
            if self.color == self.WHITE_CELL: return self.SYMBOL_WHITE_CELL
            return self.SYMBOL_BLACK_CELL

        if self.piece == self.BLACK_MAN: return self.SYMBOL_BLACK_MAN
        if self.piece == self.BLACK_KING: return self.SYMBOL_BLACK_KING
        if self.piece == self.WHITE_MAN: return self.SYMBOL_WHITE_MAN
        return self.SYMBOL_WHITE_KING
