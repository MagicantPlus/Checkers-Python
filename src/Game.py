from src.Board import Board

class Game:
    BLACK = Board.BLACK
    EMPTY = Board.EMPTY
    WHITE = Board.WHITE

    MAX_BLACK_EVAL = -10000000
    BLACK_WINS_EVAL = -1000
    MAX_WHITE_EVAL = -MAX_BLACK_EVAL
    WHITE_WINS_EVAL = -BLACK_WINS_EVAL

    BLACK_MAN = Board.BLACK_MAN
    BLACK_KING = Board.BLACK_KING
    WHITE_MAN = Board.WHITE_MAN
    WHITE_KING = Board.WHITE_KING

    def __init__(self, board: Board) -> None:
        """
        Initializes a checkers game on the given board
        :param board: Board instance used for the game
        """
        self._board = board
        self.depth = 2
        self.human_player = self.BLACK

    def is_over(self) -> bool:
        """
        Checks whether the current player has no valid moves left
        :return: True if the game is over, False otherwise
        """
        if self.get_valid_moves(self._player_turn):
            return False
        return True

    def get_winner(self) -> int:
        """
        Returns the winning player if the game has ended
        :return: BLACK, WHITE, or EMPTY if the game is ongoing
        """
        if not self.is_over():
            return self.EMPTY
        return -self._player_turn

    def get_available_piece_moves(self, player: int, row: int, col: int) -> list[list[int]]:
        """
        Returns all legal single-step and capture moves for the piece at (row, col)
        :param player: player constant (BLACK or WHITE)
        :param row: piece row
        :param col: piece column
        :return: list of moves formatted as [piece_row, piece_col, dest_row, dest_col]
        """
        available_moves = []
        if not self._board.owns_piece(player, row, col):
            return available_moves

        piece = self._board[row][col].piece

        # Move towards white
        if piece in [self.BLACK_MAN, self.WHITE_KING, self.BLACK_KING]:
            if self._board.is_empty(row-1, col-1):
                available_moves.append([row, col, row-1, col-1])
            if self._board.is_empty(row-1, col+1):
                available_moves.append([row, col, row-1, col+1])
            if self._board.is_empty(row-2, col-2) and self._board.owns_piece(-player, row-1, col-1):
                available_moves.append([row, col, row-2, col-2])
            if self._board.is_empty(row-2, col+2) and self._board.owns_piece(-player, row-1, col+1):
                available_moves.append([row, col, row-2, col+2])

        # Move towards black
        if piece in [self.WHITE_MAN, self.WHITE_KING, self.BLACK_KING]:
            if self._board.is_empty(row+1, col-1):
                available_moves.append([row, col, row+1, col-1])
            if self._board.is_empty(row+1, col+1):
                available_moves.append([row, col, row+1, col+1])
            if self._board.is_empty(row+2, col-2) and self._board.owns_piece(-player, row+1, col-1):
                available_moves.append([row, col, row+2, col-2])
            if self._board.is_empty(row+2, col+2) and self._board.owns_piece(-player, row+1, col+1):
                available_moves.append([row, col, row+2, col+2])

        return available_moves

    def get_valid_moves(self, player: int) -> list[list[int]]:
        """
        Returns all valid moves for player, enforcing mandatory captures and forced multi-captures
        :param player: player constant (BLACK or WHITE)
        :return: list of valid moves formatted as [piece_row, piece_col, dest_row, dest_col]
        """
        if self._forced_piece is not None:
            return [
                move for move in self.get_available_piece_moves(player, *self._forced_piece)
                if abs(move[0] - move[2]) == 2
            ]

        valid_moves = self.get_available_moves(player)
        valid_capture_moves = [move for move in valid_moves if abs(move[0] - move[2]) == 2]
        if valid_capture_moves:
            return valid_capture_moves
        return valid_moves

    def has_captures(self, player: int) -> bool:
        """
        Checks whether player has any valid capture move available
        :param player: player constant (BLACK or WHITE)
        :return: True if at least one capture move exists, False otherwise
        """
        for move in self.get_valid_moves(player):
            if abs(move[0] - move[2]) == 2:
                return True
        return False

    def is_human_turn(self) -> bool:
        """
        Checks whether it is the human player's turn
        :return: True if human's turn, False otherwise
        """
        return self._player_turn == self._human_player

    def is_computer_turn(self) -> bool:
        """
        Checks whether it is the computer player's turn
        :return: True if computer's turn, False otherwise
        """
        return self._player_turn == self._computer_player

    def make_human_move(self, piece_row: int, piece_col: int, dest_row: int, dest_col: int) -> bool:
        """
        Validates and executes a human move, updating turn and multi-capture state
        :param piece_row: starting piece row
        :param piece_col: starting piece column
        :param dest_row: destination row
        :param dest_col: destination column
        :return: True if the move was valid and performed, False otherwise
        """
        if not self.is_human_turn():
            return False

        all_valid_moves = self.get_valid_moves(self._human_player)
        if [piece_row, piece_col, dest_row, dest_col] not in all_valid_moves:
            return False

        is_capture = abs(piece_row - dest_row) == 2
        promoted = self.make_move(piece_row, piece_col, dest_row, dest_col)
        if (
            not promoted and
            is_capture and
            self.has_piece_captures(self._human_player, dest_row, dest_col)
        ):
            self._forced_piece = [dest_row, dest_col]
        else:
            self._player_turn = -self._player_turn
            self._forced_piece = None
        return True

    def make_move(self, piece_row: int, piece_col: int, dest_row: int, dest_col: int) -> bool:
        """
        Makes a move on the board
        :param piece_row: starting piece row
        :param piece_col: starting piece column
        :param dest_row: destination row
        :param dest_col: destination column
        :return: True if promoted after move, False otherwise
        """
        self._board[dest_row][dest_col].piece = self._board[piece_row][piece_col].piece
        self._board[piece_row][piece_col].piece = self.EMPTY
        if abs(dest_row - piece_row) == 2:
            self._board[(piece_row + dest_row) // 2][(piece_col + dest_col) // 2].piece = self.EMPTY

        return self.promote(dest_row, dest_col)

    def promote(self, row: int, col: int) -> bool:
        """
        Promotes man at (row, col)
        :param row: row
        :param col: col
        :return: True if valid promotion, False otherwise
        """
        if self._board[row][col].piece == self.BLACK_MAN and row == 0:
            self._board[row][col].piece = self.BLACK_KING
            return True
        if self._board[row][col].piece == self.WHITE_MAN and row == 7:
            self._board[row][col].piece = self.WHITE_KING
            return True
        return False

    def make_computer_move(self) -> None:
        """
        Chooses and executes the computer's best move, updating turn and multi-capture state
        """
        if not self.is_computer_turn():
            return

        best_move, evaluation, best_move_again = self.analyze(self._computer_player, self.depth, self._forced_piece)
        if not best_move:
            return

        self.make_move(*best_move)
        if not best_move_again:
            self._player_turn = -self._player_turn
            self._forced_piece = None
        else:
            self._forced_piece = [best_move[2], best_move[3]]

    def get_available_moves(self, player: int) -> list[list[int]]:
        """
        Returns all available moves for all pieces owned by player
        :param player: player constant (BLACK or WHITE)
        :return: list of moves formatted as [piece_row, piece_col, dest_row, dest_col]
        """
        all_moves = []
        for row in range(8):
            for col in range(8):
                for move in self.get_available_piece_moves(player, row, col):
                    all_moves.append(move)
        return all_moves

    def has_piece_captures(self, player: int, row: int, col: int) -> bool:
        """
        Checks whether the piece at (row, col) has any available capture move
        :param player: player constant (BLACK or WHITE)
        :param row: piece row
        :param col: piece column
        :return: True if at least one capture move exists, False otherwise
        """
        all_moves = self.get_available_piece_moves(player, row, col)
        for move in all_moves:
            if abs(move[0]-move[2]) == 2:
                return True
        return False

    def analyze(
        self,
        player: int,
        depth: int,
        forced_piece: list[int] | None = None,
        alpha: int = MAX_BLACK_EVAL,
        beta: int = MAX_WHITE_EVAL
    ) -> tuple[list[int], int, bool]:
        """
        Evaluates the current position using minimax with alpha-beta pruning
        :param player: player to move (BLACK minimizes, WHITE maximizes)
        :param depth: remaining search depth in turns
        :param forced_piece: [row, col] of a piece required to continue capturing, or None
        :param alpha: best score guaranteed for maximizing player (WHITE)
        :param beta: best score guaranteed for minimizing player (BLACK)
        :return: tuple (best_move, evaluation, move_again)
        """
        saved_forced_piece = self._forced_piece
        self._forced_piece = forced_piece
        all_moves = self.get_valid_moves(player)
        self._forced_piece = saved_forced_piece

        if not all_moves:
            if player == self.BLACK:
                return [], self.WHITE_WINS_EVAL + depth, False
            else:
                return [], self.BLACK_WINS_EVAL - depth, False

        if depth <= 0 and not forced_piece:
            evaluation = 0
            for i in range(8):
                for cell in self._board[i]:
                    evaluation += cell.piece
            return [], evaluation, False

        best_move = []
        best_move_again = False
        if player == self.BLACK:
            evaluation = self.MAX_WHITE_EVAL
        else:
            evaluation = self.MAX_BLACK_EVAL

        for move in all_moves:
            saved_piece = self._board[move[0]][move[1]].piece
            is_capture = abs(move[0] - move[2]) == 2
            mid_row = (move[0] + move[2]) // 2
            mid_col = (move[1] + move[3]) // 2
            captured_piece = self._board[mid_row][mid_col].piece if is_capture else self.EMPTY

            promoted = self.make_move(*move)
            if (
                not promoted and
                is_capture and
                self.has_piece_captures(player, move[2], move[3])
            ):
                _, new_eval, _ = self.analyze(player, depth, [move[2], move[3]], alpha, beta)
                move_again = True
            else:
                _, new_eval, _ = self.analyze(-player, depth - 1, None, alpha, beta)
                move_again = False

            self._board[move[0]][move[1]].piece = saved_piece
            self._board[move[2]][move[3]].piece = self.EMPTY
            if is_capture:
                self._board[mid_row][mid_col].piece = captured_piece

            if player == self.BLACK:
                if new_eval < evaluation:
                    evaluation = new_eval
                    best_move = move
                    best_move_again = move_again
                beta = min(beta, evaluation)
            else:
                if new_eval > evaluation:
                    evaluation = new_eval
                    best_move = move
                    best_move_again = move_again
                alpha = max(alpha, evaluation)

            if alpha >= beta:
                break

        return best_move, evaluation, best_move_again

    @property
    def depth(self) -> int:
        return self._depth

    @depth.setter
    def depth(self, value: int) -> None:
        if value <= 1:
            raise ValueError("Depth must be at least 2")
        self._depth = value

    @property
    def human_player(self) -> int:
        return self._human_player

    @human_player.setter
    def human_player(self, value: int) -> None:
        if value not in [self.WHITE, self.BLACK]:
            raise ValueError(f"Player must be {self.WHITE} or {self.BLACK}")
        self._human_player = value
        self._computer_player = -value
        self._player_turn = self.BLACK
        self._forced_piece = None

    @property
    def computer_player(self) -> int:
        return self._computer_player

    @property
    def forced_piece(self) -> list[int] | None:
        if self._forced_piece is None:
            return None
        return self._forced_piece.copy()

    def get_piece(self, row: int, col: int) -> int:
        return self._board[row][col].piece

    def reset(self) -> None:
        """
        Resets the board and turn state for a new game
        """
        self._board.reset_board_pieces()
        self._player_turn = self.BLACK
        self._forced_piece = None

    def draw_board(self) -> str:
        """
        Returns a formatted string representation of the board
        :return: formatted board string
        """
        return self._board.draw()
