# Quantum Tic-Tac-Toe - How to Play

## Understanding the Board
The board is laid out in a 3x3 grid, with squares numbered 1 through 9:

```text
 1 | 2 | 3 
---+---+---
 4 | 5 | 6 
---+---+---
 7 | 8 | 9 
```

- **Solid marks** (`X` or `O`) represent a confirmed classical square.
- **Ghost marks** (e.g., `(x1)`, `(o2)`) represent your pending "quantum moves" that exist in a superposition across two squares simultaneously.

## Making a Move
Instead of picking one definite square on your turn like normal Tic-Tac-Toe, each turn you must pick **two different squares**, creating a single "quantum move". You will enter the two square numbers separated by a space.

Example move prompt:
```text
X's quantum move (two squares): 1 5
```
This places your marker simultaneously in square `1` and square `5`! 

## Collapse & Winning
Because moves are placed on two squares at once, they can begin to overlap and entangle with other pending moves on the board. The game tracks these inter-dependencies behind the scenes.

If a move forms an **entanglement cycle** (a loop of dependencies) or if an outcome is reached where a player creates a **potential winning line**, the overlapping quantum states will instantly **"collapse"**. The system simulates the quantum state, and those squares will resolve into solid classical marks.

The game ends when a classical 3-in-a-row is formed, following standard Tic-Tac-Toe rules, or if the board fills up entirely resulting in a draw.

To exit the game at any time, just type `q` or `quit`.

## Example: Creating an Entanglement Cycle

Let's walk through an example of what triggers a "Collapse" and how it looks in your terminal.

1. **Turn 1 (Player X)**: X plays `1 2` (Move denoted as `x1`)
   *Square 1 and Square 2 are now linked in a quantum superposition.*
   
   **Board Output:**
   ```text
   Quantum Tic-Tac-Toe board:
   ---------
   (x1)|(x1)| . 
    .  | .  | . 
    .  | .  | . 
   ---------
   Pending quantum moves:
     x1: X in (1, 2)
   ```

2. **Turn 2 (Player O)**: O plays `2 3` (Move denoted as `o2`)
   *Square 2 and Square 3 are linked. Because `x1` and `o2` both overlap on Square 2, Squares 1, 2, and 3 are all entangled together in a chain!*

   **Board Output:**
   ```text
   Quantum Tic-Tac-Toe board:
   ---------
   (x1)|(x1,o2)|(o2)
    .  |   .   | . 
    .  |   .   | . 
   ---------
   Pending quantum moves:
     x1: X in (1, 2)
     o2: O in (2, 3)
   ```

3. **Turn 3 (Player X)**: X plays `1 3` (Move denoted as `x3`)
   *X attempts to link Square 1 and Square 3. However, they were already connected by the chain through Square 2!*
   By playing `1 3`, X closed the loop, creating an **Entanglement Cycle** (1-2-3-1). Because the loop is closed, the game cannot sustain the superposition anymore—it must force a **Collapse**.

   **Collapse Output:**
   There are two valid ways this specific cycle can resolve mathematically so that no two pieces land on the exact same square:
   * **Option A**: `x1` forces into 1, `o2` forces into 2, and `x3` forces into 3. 
   * **Option B**: `x1` forces into 2, `o2` forces into 3, and `x3` forces into 1.

   The game randomly simulates one of these valid outcomes, the ghost marks vanish, and the solid marks permanently take their place:

   ```text
   --- COLLAPSE EVENT ---
   Reason: entanglement cycle detected
   Spooky action at a distance resolved the entangled component.
   --- END COLLAPSE ---

   Quantum Tic-Tac-Toe board:
   ---------
    X | O | X
    . | . | . 
    . | . | . 
   ---------
   No pending quantum moves. The board is fully collapsed.
   ```
