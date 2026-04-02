import random
import numpy as np
import chess
import os
import sys

# Unicode chess pieces
PIECES = {
    (chess.KING,   chess.WHITE): '♔',
    (chess.QUEEN,  chess.WHITE): '♕',
    (chess.ROOK,   chess.WHITE): '♖',
    (chess.BISHOP, chess.WHITE): '♗',
    (chess.KNIGHT, chess.WHITE): '♘',
    (chess.PAWN,   chess.WHITE): '♙',
    (chess.KING,   chess.BLACK): '♚',
    (chess.QUEEN,  chess.BLACK): '♛',
    (chess.ROOK,   chess.BLACK): '♜',
    (chess.BISHOP, chess.BLACK): '♝',
    (chess.KNIGHT, chess.BLACK): '♞',
    (chess.PAWN,   chess.BLACK): '♟',
}

# ANSI color codes
RESET       = '\033[0m'
BOLD        = '\033[1m'
DARK_SQ     = '\033[48;5;94m'    # Brown dark square
LIGHT_SQ    = '\033[48;5;222m'   # Tan light square
HIGHLIGHT   = '\033[48;5;34m'    # Green highlight for selected/legal moves
WHITE_PIECE = '\033[97m'         # Bright white
BLACK_PIECE = '\033[30m'         # Black
BORDER_CLR  = '\033[38;5;130m'   # Border color
HEADER_CLR  = '\033[38;5;214m'   # Orange header
INFO_CLR    = '\033[38;5;245m'   # Grey info text
RED         = '\033[31m'
GREEN       = '\033[32m'
YELLOW      = '\033[33m'
CYAN        = '\033[36m'

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def piece_symbol(piece):
    if piece is None:
        return ' '
    return PIECES.get((piece.piece_type, piece.color), '?')

def square_color(sq):
    """Returns True if the square should be light colored."""
    file = chess.square_file(sq)
    rank = chess.square_rank(sq)
    return (file + rank) % 2 == 1

def draw_board(board, selected_sq=None, legal_targets=None, last_move=None, message=''):
    """Render the chessboard with colors and highlights."""
    if legal_targets is None:
        legal_targets = set()

    lines = []
    lines.append(f"\n{HEADER_CLR}{BOLD}  ♟  PYTHON TERMINAL CHESS  ♙{RESET}\n")

    # Column labels
    col_labels = f"  {BORDER_CLR}  a  b  c  d  e  f  g  h  {RESET}"
    lines.append(col_labels)
    lines.append(f"  {BORDER_CLR}┌{'─'*24}┐{RESET}")

    for rank in range(7, -1, -1):
        row = f"  {BORDER_CLR}│{RESET}"
        for file in range(8):
            sq = chess.square(file, rank)
            piece = board.piece_at(sq)
            symbol = piece_symbol(piece)

            # Determine background
            if sq == selected_sq:
                bg = HIGHLIGHT
            elif sq in legal_targets:
                bg = HIGHLIGHT
            elif last_move and (sq == last_move.from_square or sq == last_move.to_square):
                bg = '\033[48;5;58m'   # Olive tint for last move
            elif square_color(sq):
                bg = LIGHT_SQ
            else:
                bg = DARK_SQ

            # Determine piece color
            if piece is None:
                fg = ''
            elif piece.color == chess.WHITE:
                fg = WHITE_PIECE + BOLD
            else:
                fg = BLACK_PIECE + BOLD

            # Add dot for legal target empty squares
            if sq in legal_targets and piece is None:
                cell = f"{bg}{fg} · {RESET}"
            else:
                cell = f"{bg}{fg} {symbol} {RESET}"

            row += cell

        row += f"{BORDER_CLR}│{RESET} {BORDER_CLR}{rank+1}{RESET}"
        lines.append(row)

    lines.append(f"  {BORDER_CLR}└{'─'*24}┘{RESET}")
    lines.append(col_labels)

    # Game status
    turn_str = f"{WHITE_PIECE+BOLD}White{RESET}" if board.turn == chess.WHITE else f"{BOLD}Black{RESET}"
    lines.append(f"\n  {INFO_CLR}Turn:{RESET} {turn_str}")

    if board.is_check():
        lines.append(f"  {RED}{BOLD}⚠  CHECK!{RESET}")

    if message:
        lines.append(f"\n  {CYAN}{message}{RESET}")

    lines.append(f"\n  {INFO_CLR}Enter move (e.g. e2e4) or 'q' to quit, 'r' to resign{RESET}")

    return '\n'.join(lines)

def parse_move(move_str, board):
    """Try to parse a move from user input."""
    move_str = move_str.strip().lower()
    try:
        move = chess.Move.from_uci(move_str)
        if move in board.legal_moves:
            return move
    except Exception:
        pass
    # Try SAN
    try:
        move = board.parse_san(move_str)
        if move in board.legal_moves:
            return move
    except Exception:
        pass
    return None

def check_game_over(board):
    """Return a result message if the game is over, else None."""
    if board.is_checkmate():
        winner = "Black" if board.turn == chess.WHITE else "White"
        return f"CHECKMATE! {winner} wins! 🏆"
    if board.is_stalemate():
        return "STALEMATE! It's a draw."
    if board.is_insufficient_material():
        return "DRAW — Insufficient material."
    if board.is_seventyfive_moves():
        return "DRAW — 75-move rule."
    if board.is_fivefold_repetition():
        return "DRAW — Fivefold repetition."
    return None

def get_move_history_str(board):
    """Format last few moves."""
    moves = list(board.move_stack)
    if not moves:
        return ""
    # Show last 4 plies
    recent = moves[-4:]
    parts = []
    # Replay from root to get correct SAN
    temp = chess.Board()
    for i, mv in enumerate(moves):
        san = temp.san(mv)
        temp.push(mv)
        if mv in recent:
            move_num = (i // 2) + 1
            if i % 2 == 0:
                parts.append(f"{move_num}.{san}")
            else:
                parts.append(san)
    return "  " + INFO_CLR + "Recent: " + RESET + " ".join(parts[-6:])

def main():
    board = chess.Board()
    message = "Welcome! Enter moves like 'e2e4' or 'e4'."
    last_move = None

    while True:
        clear()
        print(draw_board(board, last_move=last_move, message=message))
        print(get_move_history_str(board))
        print()

        # Check game over
        result = check_game_over(board)
        if result:
            print(f"  {GREEN}{BOLD}{result}{RESET}\n")
            print(f"  {INFO_CLR}Play again? (y/n):{RESET} ", end='')
            ans = input().strip().lower()
            if ans == 'y':
                board = chess.Board()
                last_move = None
                message = "New game! White to move."
                continue
            else:
                print(f"\n  {HEADER_CLR}Thanks for playing!{RESET}\n")
                break

        # Get input
        try:
            user_input = input(f"  {YELLOW}Your move: {RESET}").strip()
        except (EOFError, KeyboardInterrupt):
            print(f"\n  {HEADER_CLR}Goodbye!{RESET}\n")
            break

        if user_input.lower() == 'q':
            print(f"\n  {HEADER_CLR}Thanks for playing!{RESET}\n")
            break

        if user_input.lower() == 'r':
            winner = "Black" if board.turn == chess.WHITE else "White"
            print(f"\n  {RED}You resigned. {winner} wins!{RESET}\n")
            break

        if user_input == '':
            message = "No move entered. Try again."
            continue

        move = parse_move(user_input, board)
        if move is None:
            message = f"'{user_input}' is not a legal move. Try again."
            continue

        board.push(move)
        last_move = move
        message = f"Played: {user_input}"

if __name__ == '__main__':
    main()
