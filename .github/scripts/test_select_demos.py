# Copyright 2026 Vinicius Fortuna
# SPDX-License-Identifier: Apache-2.0

import unittest
from pathlib import Path

from select_demos import affected_boards


class BoardSelectionTest(unittest.TestCase):
    boards = {"alpha", "beta", "gamma"}

    def test_full_build(self):
        self.assertEqual(affected_boards(self.boards, None), self.boards)
        for path in [
            ".github/workflows/ci.yaml",
            "shared.yaml",
            "boards/common/a.yaml",
            "boards/removed/demo.yaml",
        ]:
            with self.subTest(path=path):
                self.assertEqual(
                    affected_boards(self.boards, [Path(path)]), self.boards
                )

    def test_board_changes(self):
        paths = [
            Path("boards/beta/board.yaml"),
            Path("boards/beta/assets/new icon.png"),
            Path("boards/alpha/README.md"),
        ]
        self.assertEqual(affected_boards(self.boards, paths), {"beta"})

    def test_move_between_boards(self):
        paths = [Path("boards/alpha/audio.yaml"), Path("boards/beta/audio.yaml")]
        self.assertEqual(affected_boards(self.boards, paths), {"alpha", "beta"})

    def test_documentation_only(self):
        paths = [
            Path("CONTRIBUTING.md"),
            Path("boards/beta/schematics.pdf"),
            Path("boards/alpha/docs/photo.jpg"),
            Path("boards/alpha/pinout.png"),
        ]
        self.assertEqual(affected_boards(self.boards, paths), set())
        self.assertEqual(affected_boards(self.boards, []), set())
