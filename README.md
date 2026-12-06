# Chess_Bot

A player vs. computer chess game, built as the final project for the Math Puzzles First Year Seminar at UMass Amherst. You play against a bot that picks its moves with minimax search and a hand-written evaluation function.

## Setup

You need Python 3 and the two packages in `requirements.txt`:

- [`pygame-ce`](https://pyga.me/) draws the window and board. It must be a recent version that includes `pygame.image.load_sized_svg`, which loads the piece images.
- [`chess`](https://python-chess.readthedocs.io/) (python-chess) handles the board, legal moves, check, and game-over rules.

```sh
pip install -r requirements.txt
```

## Running

Run the game from the project folder, since the font and piece images are loaded with relative paths:

```sh
python3 runner.py
```

Choose **Play as White** or **Play as Black**. The board is flipped so your pieces are always at the bottom. Click a piece to select it (it gets a yellow outline), then click the square to move it to. Pawns that reach the last rank always promote to a queen. When the game ends, click **Play Again** to return to the start screen.

To play two humans against each other on one screen, set `two_player = True` near the top of `runner.py`.

## Project structure

| File | Purpose |
| --- | --- |
| `runner.py` | Pygame front end: start screen, board drawing, mouse input, and calling the bot |
| `chess_logic.py` | The bot: game helpers, evaluation function, minimax search, and quiescence search |
| `pieces/` | SVG images for each piece, named like `wK.svg` (white king) or `bP.svg` (black pawn) |
| `OpenSans-Regular.ttf` | Font for the on-screen text |

## How the bot works

### Evaluation

`heuristic()` scores a position in centipawns (100 = one pawn) from White's point of view. Positive numbers favor White and negative numbers favor Black. The score has two parts:

- **Material:** pawn 100, knight 320, bishop 330, rook 500, queen 900. Each side's missing pieces count against it.
- **Piece-square tables:** each piece gets a bonus or penalty for the square it stands on. For example, knights score higher in the center, pawns score higher as they advance, and the king scores higher when it stays on the back rank behind its pawns.

Finished games are scored by `utility()`: ±10¹⁰ for checkmate, multiplied by `gamma` (0.8) once per ply of depth, so the bot prefers a faster mate. Draws score 0.

### Search

`minimax()` searches `future_turns` (4) plies ahead, with White maximizing the score and Black minimizing it.

- **Alpha-beta pruning** skips moves that can't change the result because the opponent already has a better option elsewhere.
- **Move ordering** searches captures first, ranked by MVV-LVA (most valuable victim, least valuable attacker): taking a queen comes before taking a rook, and taking a piece with a pawn comes before taking it with a queen. Good moves searched early let alpha-beta prune more. Quiescence search uses the same order.
- **Repetition detection:** the search plays and takes back moves on one board (`push()`/`pop()`) instead of copying it, so the full move history is available. A position that has already occurred once, in the game or earlier in the line being searched, is scored as a draw. The bot avoids repeating when it's ahead and looks for repetitions when it's behind. The 50-move rule is scored as a draw too.
- **Quiescence search** continues past the depth limit, looking at captures only, until no captures are left. Without it, the bot would score positions in the middle of a trade, such as right after it takes a pawn but before the pawn's defender recaptures. When a side is in check, it searches every legal move instead, so checkmates found during a trade are scored as mates. It stops after `max_quiesce_depth` (8) extra plies.

Draws by threefold repetition and the 50-move rule end the game automatically.

## Development log

**First iteration**
- No alpha-beta pruning, `future_turns = 2`.
- Each piece was valued at 1/16 of the total. (This probably should have been 1/15, since the king wasn't included.)
- The bot always took a piece when it could.
- It sometimes moved a rook back and forth between two squares without developing the pieces in front of it.

**Small tuning**
- `future_turns` of 4 or 5 took a long time to think, but 3 worked.
- When one of the bot's pieces could be captured, it moved the piece away.

**Later changes**
- Switched to centipawn piece values.
- Added proper alpha-beta pruning with captures searched first.
- Added piece-square tables.
- Added depth-discounted checkmate scores so the bot prefers faster mates.
- Added quiescence search, including check handling.
- The game now ends on threefold repetition and the 50-move rule.
- Ordered captures by MVV-LVA and switched the search to `push()`/`pop()`. A busy middlegame position that took 38.5 s now takes about 2 s.
- The search now detects repetitions, so the bot avoids drawing by repetition when it's ahead.

## Known limitations

- The window freezes while the bot thinks, because the search runs on the same thread as the game loop. Busy positions can take a few seconds.
- Promotion is always to a queen.
- The king table is for the middlegame only, so the bot doesn't bring its king forward in the endgame.

## Sources

- Piece values: [Chess.com](https://www.chess.com/)
- Piece-square tables: [Simplified Evaluation Function](https://www.chessprogramming.org/Simplified_Evaluation_Function), Chess Programming Wiki

