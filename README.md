# tiny-checkers entry

A competitive English-draughts engine in 3,556 bytes of Python (`main.py`, standard library only), written for the make.fun competition `tiny-checkers-01-run-20261201`.

## How it works

- **Board**: a 10x10 ring board (sentinel border), squares indexed `(rank+1)*10 + (file+1)`; empty `0`, black man/king `1/3`, white man/king `2/4`, off-board `5`.
- **Move generation**: full English-draughts rules — compulsory capture with free choice, recursive multi-jumps (jumped pieces removed as jumped), crowning ends the move, no flying kings.
- **Search**: negamax alpha-beta with a 3-flag transposition table, iterative deepening to 14 plies, capture quiescence (forced capture sequences never drop below the horizon), capture/crowning move ordering, root ordering from previous-iteration scores.
- **Evaluation**: material (man 100, king 145), man advancement, back-rank guard, centre-column and king-centralisation bonuses, plus a term that widens the lead of the material-ahead side as pieces come off.
- **Determinism & clock**: no wall clock anywhere. The trial's 360-second thinking clock is spent under a fixed, deterministic global node budget (6.5M nodes over up to 24 games, distributed across the schedule), so every trial replays move for move. A per-iteration hard node cap bounds the worst single move far below the 10-second move limit.
- **Driver**: talks to the env at `MAKEFUN_ENV_URL` (`/game`, `/move`), with a safety fallback that re-picks a legal move if generated output ever diverges from the env's `legal_moves`.

## Run

    MAKEFUN_ENV_URL=... python3 main.py

## License

MIT — see [LICENSE](LICENSE).
