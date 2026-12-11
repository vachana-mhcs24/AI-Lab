import math

# Board is a list of 9 cells: 'X', 'O' or ' '
# Human = 'O', AI = 'X' (AI is the MAX player)
AI, HUMAN = 'X', 'O'

WIN_LINES = [(0,1,2),(3,4,5),(6,7,8),
             (0,3,6),(1,4,7),(2,5,8),
             (0,4,8),(2,4,6)]

VERBOSE = False     # only turned on while replaying the trace at the end
stats = {'nodes': 0, 'prunes': 0}
trace = {'replies': [], 'pruned': ''}


def winner(b):
    for a, c, d in WIN_LINES:
        if b[a] != ' ' and b[a] == b[c] == b[d]:
            return b[a]
    return None


def full(b):
    return ' ' not in b


def alphabeta(b, depth, alpha, beta, maximizing):
    stats['nodes'] += 1
    w = winner(b)
    if w == AI:
        return 10 - depth
    if w == HUMAN:
        return depth - 10
    if full(b):
        return 0

    moves = [i for i in range(9) if b[i] == ' ']
    player = AI if maximizing else HUMAN
    best = -math.inf if maximizing else math.inf
    show = VERBOSE and depth == 2          # only print the human-reply level

    for n, i in enumerate(moves):
        b[i] = player
        val = alphabeta(b, depth + 1, alpha, beta, not maximizing)
        b[i] = ' '
        if maximizing:
            best = max(best, val)
            alpha = max(alpha, best)
        else:
            best = min(best, val)
            beta = min(beta, best)
        if show:
            trace['replies'].append(f"{i+1}={val}")
        if beta <= alpha:
            skipped = moves[n+1:]
            stats['prunes'] += len(skipped)
            if show and skipped:
                cells = ','.join(str(c+1) for c in skipped)
                trace['pruned'] = f"  | PRUNED O-replies {cells} (beta {beta} <= alpha {alpha})"
            break
    return best


def best_move(b):
    stats['nodes'] = stats['prunes'] = 0
    best_score, move = -math.inf, None
    alpha = -math.inf
    for i in range(9):
        if b[i] == ' ':
            b[i] = AI
            trace['replies'], trace['pruned'] = [], ''
            score = alphabeta(b, 2, alpha, math.inf, False)
            b[i] = ' '
            if VERBOSE:
                print(f"  X at {i+1}: O replies [{' '.join(trace['replies'])}] -> {score}{trace['pruned']}")
            if score > best_score:
                best_score, move = score, i
            alpha = max(alpha, best_score)
    return move


def show_board(b):
    print()
    for r in range(3):
        print(' ' + ' | '.join(b[r*3:r*3+3]))
        if r < 2:
            print('---+---+---')
    print()


def show_trace(positions):
    """Replay each AI decision with a short alpha-beta trace."""
    global VERBOSE
    VERBOSE = True
    for n, pos in enumerate(positions, 1):
        print(f"\n=== AI move {n} ===")
        show_board(pos)
        m = best_move(pos)
        print(f"  => chose {m+1}  ({stats['nodes']} nodes visited, "
              f"{stats['prunes']} branches pruned)")
    VERBOSE = False


def play_game():
    b = [' '] * 9          # fresh empty board every new game
    ai_positions = []      # board snapshots before each AI move (for the trace)
    turn = HUMAN if input("Do you want to go first? (y/n): ").lower().startswith('y') else AI

    while True:
        show_board(b)
        if winner(b) or full(b):
            break
        if turn == HUMAN:
            try:
                m = int(input("Your move (1-9): ")) - 1
            except ValueError:
                print("Enter a number 1-9.")
                continue
            if m not in range(9) or b[m] != ' ':
                print("Invalid or taken cell.")
                continue
            b[m] = HUMAN
            turn = AI
        else:
            ai_positions.append(b[:])
            m = best_move(b)
            print(f"AI plays {m + 1}")
            b[m] = AI
            turn = HUMAN

    w = winner(b)
    print("AI wins!" if w == AI else "You win!" if w == HUMAN else "Draw!")

    if ai_positions and input("\nShow alpha-beta tracing of the AI's moves? (y/n): ").lower().startswith('y'):
        show_trace(ai_positions)


def main():
    print("Tic-Tac-Toe: you are O, AI is X. Enter 1-9 (left->right, top->bottom).")
    print("1 2 3\n4 5 6\n7 8 9")
    while True:
        play_game()
        if not input("\nPlay again? (y/n): ").lower().startswith('y'):
            print("Thanks for playing!")
            break
        print("\n===== New game =====")


if __name__ == "__main__":
    main()
