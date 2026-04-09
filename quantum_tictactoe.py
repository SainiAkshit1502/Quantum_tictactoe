from typing import Dict, List, Optional, Tuple

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

class QuantumBoard:
    WIN_LINES = [
        (1, 2, 3), (4, 5, 6), (7, 8, 9),
        (1, 4, 7), (2, 5, 8), (3, 6, 9),
        (1, 5, 9), (3, 5, 7),
    ]

    def __init__(self) -> None:
        self.classical: Dict[int, str] = {}
        # quantum_moves is a list of tuples: (move_id, player, sq_a, sq_b)
        self.quantum_moves: List[Tuple[int, str, int, int]] = []
        self.next_move_id: int = 1
        self.last_collapse_reason: Optional[str] = None

    def _validate_move(self, sq_a: int, sq_b: int) -> None:
        if not (1 <= sq_a <= 9 and 1 <= sq_b <= 9):
            raise ValueError("Squares must be between 1 and 9.")
        if sq_a == sq_b or sq_a in self.classical or sq_b in self.classical:
            raise ValueError("Squares must be distinct and not already collapsed.")

    def add_quantum_move(self, player: str, sq_a: int, sq_b: int) -> None:
        self._validate_move(sq_a, sq_b)
        
        self.quantum_moves.append((self.next_move_id, player, sq_a, sq_b))
        self.next_move_id += 1

        if self._causes_cycle():
            self.last_collapse_reason = "entanglement cycle detected"
            self._collapse()

    def _causes_cycle(self) -> bool:
        parent = {i: i for i in range(1, 10)}
        def find(x: int) -> int:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for _, _, u, v in self.quantum_moves:
            root_u, root_v = find(u), find(v)
            if root_u == root_v:
                return True
            parent[root_v] = root_u
        return False

    def _sample_valid_outcomes(self, shots: int = 512) -> List[Tuple[Dict[int, str], float]]:
        if not self.quantum_moves:
            return [(dict(self.classical), 1.0)]

        n = len(self.quantum_moves)
        qc = QuantumCircuit(n, n)
        qc.h(range(n))
        for i in range(n):
            for j in range(i + 1, n):
                sqs_i = {self.quantum_moves[i][2], self.quantum_moves[i][3]}
                sqs_j = {self.quantum_moves[j][2], self.quantum_moves[j][3]}
                if sqs_i & sqs_j:
                    qc.cz(i, j)
        qc.measure(range(n), range(n))

        backend = AerSimulator()
        counts = backend.run(transpile(qc, backend), shots=shots).result().get_counts()

        valid_outcomes: Dict[frozenset, float] = {}
        for bitstring, count in counts.items():
            assignment = self._interpret_sample(bitstring)
            if assignment is not None:
                key = frozenset(assignment.items())
                valid_outcomes[key] = valid_outcomes.get(key, 0.0) + count

        if not valid_outcomes:  # Fallback to exhaustive classical simulation if Qiskit finds no valid states
            for value in range(2 ** n):
                assignment = self._interpret_sample(format(value, f"0{n}b"))
                if assignment is not None:
                    key = frozenset(assignment.items())
                    valid_outcomes[key] = valid_outcomes.get(key, 0.0) + 1

        total = sum(valid_outcomes.values())
        return [(dict(k), v / total) for k, v in valid_outcomes.items()]

    def _interpret_sample(self, bitstring: str) -> Optional[Dict[int, str]]:
        board = dict(self.classical)
        for move, bit in zip(self.quantum_moves, reversed(bitstring)):
            _, player, sq_a, sq_b = move
            sq = sq_a if bit == "0" else sq_b
            if board.setdefault(sq, player) != player:
                return None
        return board

    def _collapse(self) -> None:
        outcomes = self._sample_valid_outcomes(1024)
        if not outcomes:
            raise RuntimeError("No valid collapse outcome exists.")

        self.classical = max(outcomes, key=lambda x: x[1])[0]
        self.quantum_moves = []

        print(f"\n--- COLLAPSE EVENT ---\nReason: {self.last_collapse_reason}")
        print("Spooky action at a distance resolved the entangled component.\n--- END COLLAPSE ---\n")

    def _evaluate_winner(self, board: Dict[int, str]) -> Optional[str]:
        for a, b, c in self.WIN_LINES:
            if board.get(a) and board.get(a) == board.get(b) == board.get(c):
                return board[a]
        return None

    def winner(self) -> Optional[str]:
        return self._evaluate_winner(self.classical)

    def is_draw(self) -> bool:
        return len(self.classical) == 9 and not self.winner()

    def display(self) -> None:
        print("\nQuantum Tic-Tac-Toe board:\n" + "---" * 3)
        for row in range(3):
            cells = []
            for col in range(3):
                sq = 3 * row + col + 1
                if sq in self.classical:
                    cells.append(f" {self.classical[sq]} ")
                else:
                    ghosts = [f"{m[1].lower()}{m[0]}" for m in self.quantum_moves if sq in (m[2], m[3])]
                    cells.append(f"({','.join(ghosts)})" if ghosts else " . ")
            print("|".join(cells))
        print("---" * 3)
        if self.quantum_moves:
            print("Pending quantum moves:\n" + "\n".join(f"  {m[1].lower()}{m[0]}: {m[1]} in ({m[2]}, {m[3]})" for m in self.quantum_moves))
        else:
            print("No pending quantum moves. The board is fully collapsed.")


def main() -> None:
    board = QuantumBoard()
    players = ["X", "O"]
    turn = 0

    print("Quantum Tic-Tac-Toe\nEnter moves as two distinct square numbers from 1 to 9, e.g. '1 5'.")
    print("The system will collapse automatically when an entanglement cycle occurs.")

    while not board.winner() and not board.is_draw():
        board.display()
        player = players[turn]
        raw = input(f"{player}'s quantum move (two squares): ").strip()
        if raw.lower() in {"q", "quit", "exit"}:
            print("Game aborted.")
            return

        try:
            parts = [int(p) for p in raw.split()]
            if len(parts) != 2:
                raise ValueError("Enter exactly two square numbers.")
            board.add_quantum_move(player, *parts)
        except Exception as exc:
            print(f"Invalid move: {exc}")
            continue

        if board.winner() or board.is_draw():
            break

        turn = 1 - turn

    board.display()
    if board.winner():
        print(f"Winner: {board.winner()}\n")
    else:
        print("Draw: the board is full with no winner.\n")


if __name__ == "__main__":
    main()
