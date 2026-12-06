# Chess_Bot
A players vs computer chess game for the final project of Math Puzzles First Year Seminar UMass Amherst

**First Iteration**
- No alpha beta pruning
- future_turns = 2
- Each piece is valued at 1/16 (probably should be 1/15 because king not included)
- When presented with an opportunity to take a piece it does
- Randomly moved rook between two contained positions multiple times without moving pieces in front

**Small Tuning**
- Must think a lot for future_turns = 5,4 but 3 seems to work
- If AIs piece in position to be captured will move away


**Sources**
- piece values are centipawn values
- https://chessprogramming.org/Simplified_Evaluation_Function