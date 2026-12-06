from io import StringIO
from pathlib import Path
import unittest
import chess
from replay import load_game


class TestReplay(unittest.TestCase):
    def test_positions_and_mate(self):
        path = Path(__file__).resolve().parents[1] / "examples" / "sample.pgn"
        with path.open(encoding="utf-8") as file:
            game = load_game(file)
        self.assertEqual(len(game.moves), 7)
        self.assertEqual(len(game.positions), 8)
        self.assertEqual(game.moves[-1], "Qxf7#")
        self.assertTrue(chess.Board(game.positions[-1]).is_checkmate())

    def test_ignores_variations_and_comments(self):
        game = load_game(StringIO("1. e4 {notes} (1. d4) e5 *"))
        self.assertEqual(game.moves, ("e4", "e5"))

    def test_names_and_result(self):
        game = load_game(StringIO('[White "Alice"]\n[Black "Bob"]\n[Result "1/2-1/2"]\n\n1. e4 e5 1/2-1/2'))
        self.assertEqual((game.white, game.black, game.result), ("Alice", "Bob", "1/2-1/2"))

    def test_empty_game_fails(self):
        for text in ("", "[Event \"empty\"]\n*"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                load_game(StringIO(text))
