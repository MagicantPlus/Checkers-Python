from src.Cell import Cell

class Board:
    BLACK = -1
    WHITE = 1

    BLACK_KING = Cell.BLACK_KING
    BLACK_MAN = Cell.BLACK_MAN
    EMPTY = Cell.EMPTY
    WHITE_MAN = Cell.WHITE_MAN
    WHITE_KING = Cell.WHITE_KING

    def __init__(self) -> None:
        """
        Initializes an 8x8 checkers board with starting piece positions
        """
        self._board = [[Cell((i+j)%2) for i in range(8)] for j in range(8)]
        self.reset_board_pieces()

    def reset_board_pieces(self) -> None:
        """
        Clears the board and places all pieces in their starting positions
        """
        for row in range(8):
            for col in range(8):
                self._board[row][col].piece = self.EMPTY
        for col in range(1, 8, 2):
            self._board[0][col].piece = self._board[2][col].piece = self.WHITE_MAN
            self._board[6][col].piece = self.BLACK_MAN
        for col in range(0, 8, 2):
            self._board[1][col].piece = self.WHITE_MAN
            self._board[5][col].piece = self._board[7][col].piece = self.BLACK_MAN

    def is_empty(self, row: int, col: int) -> bool:
        """
        Checks whether the cell at (row, col) is inside the board and empty
        :param row: cell row
        :param col: cell column
        :return: True if inside bounds and empty, False otherwise
        """
        if not (0 <= row <= 7 and 0 <= col <= 7):
            return False
        return self._board[row][col].piece == self.EMPTY

    def owns_piece(self, player: int, row: int, col: int) -> bool:
        """
        Checks whether player owns the piece at (row, col)
        :param player: player constant (BLACK or WHITE)
        :param row: cell row
        :param col: cell column
        :return: True if inside bounds and owned by player, False otherwise
        """
        if player not in [self.BLACK, self.WHITE]:
            return False
        if not (0 <= row <= 7 and 0 <= col <= 7):
            return False
        return self.piece_owner(row, col) == player

    def piece_owner(self, row: int, col: int) -> int | None:
        """
        Returns the owner of the piece at (row, col)
        :param row: cell row
        :param col: cell column
        :return: BLACK, WHITE, EMPTY, or None if out of bounds
        """
        if not (0 <= row <= 7 and 0 <= col <= 7):
            return None
        if (
            self._board[row][col].piece == Cell.BLACK_KING or
            self._board[row][col].piece == Cell.BLACK_MAN
        ):
            return self.BLACK

        if (
            self._board[row][col].piece == Cell.WHITE_KING or
            self._board[row][col].piece == Cell.WHITE_MAN
        ):
            return self.WHITE

        return self.EMPTY

    def draw(self) -> str:
        """
        Builds a string representation of the board with row and column indices
        :return: formatted multi-line board string
        """
        lines = ["r/c " + " ".join(str(col+1) for col in range(8))]
        for row in range(8):
            cells = "".join(self._board[row][col].draw() for col in range(8))
            lines.append(f"{row+1}   {cells}")
        return "\n".join(lines)

    def is_king(self, row: int, col: int) -> bool:
        """
        Checks whether the piece at (row, col) is a king
        :param row: cell row
        :param col: cell column
        :return: True if inside bounds and a king, False otherwise
        """
        if not (0 <= row <= 7 and 0 <= col <= 7):
            return False
        return self._board[row][col].piece in [self.BLACK_KING, self.WHITE_KING]

    def __getitem__(self, row: int) -> list[Cell]:
        return self._board[row]
