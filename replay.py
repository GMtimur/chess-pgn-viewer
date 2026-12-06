"""A read-only replay of the first main line in a PGN file."""
from dataclasses import dataclass
from typing import TextIO
import chess
import chess.pgn


@dataclass(frozen=True)
class Replay:
    white: str
    black: str
    result: str
    positions: tuple[str, ...]
    moves: tuple[str, ...]


def load_game(stream: TextIO) -> Replay:
    game = chess.pgn.read_game(stream)
    if game is None or game.errors:
        raise ValueError("Не удалось разобрать партию PGN.")
    board = game.board()
    positions, moves = [board.fen()], []
    for move in game.mainline_moves():
        if len(moves) >= 5000:
            raise ValueError("Партия превышает 5000 полуходов.")
        moves.append(board.san(move))
        board.push(move)
        positions.append(board.fen())
    if not moves:
        raise ValueError("В партии нет ходов.")
    return Replay(game.headers.get("White", "?"), game.headers.get("Black", "?"),
                  game.headers.get("Result", "*"), tuple(positions), tuple(moves))
