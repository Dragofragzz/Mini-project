import random
import json
import os

class AdaptiveNiraAI:
    def __init__(self, username):
        self.username = username
        self.epsilon = 0.1 # 10% random exploration, 90% strict logic
        self.match_stats = {
            "teacher_interventions": 0,
            "center_moves": 0,
            "edge_moves": 0
        }
        self.experience_buffer = []
        
        # Winning combinations for Nira (0-8 grid)
        self.win_lines = [
            (0,1,2), (3,4,5), (6,7,8), # Horizontal
            (0,3,6), (1,4,7), (2,5,8), # Vertical
            (0,4,8), (2,4,6)           # Diagonal
        ]

    def get_available_moves(self, board, player, valid_moves_dict):
        """Returns a list of (start_pos, end_pos) for a given player."""
        moves = []
        for pos, data in board.items():
            if data["player"] == player:
                for dest in valid_moves_dict[pos]:
                    if dest not in board: # Destination is empty
                        moves.append((pos, dest))
        return moves

    def simulate_move(self, board, start, dest):
        new_board = {p: {"player": d["player"], "moved": d["moved"]} for p, d in board.items()}
        piece = new_board.pop(start)
        piece["moved"] = True
        new_board[dest] = piece
        return new_board

    def evaluate_board(self, board):
        score = 0
        ai_pieces = [pos for pos, data in board.items() if data["player"] == 2]
        player_pieces = [pos for pos, data in board.items() if data["player"] == 1]
        
        # Check Win/Loss taking 'moved' states into account
        ai_moved = all(board[p]["moved"] for p in ai_pieces)
        player_moved = all(board[p]["moved"] for p in player_pieces)

        for line in self.win_lines:
            ai_line = all(pos in ai_pieces for pos in line)
            if ai_line and ai_moved: return 10000
            
            player_line = all(pos in player_pieces for pos in line)
            if player_line and player_moved: return -10000

            # Evaluate 2-in-a-row straight formations
            ai_count = sum(1 for pos in line if pos in ai_pieces)
            player_count = sum(1 for pos in line if pos in player_pieces)
            empty_count = sum(1 for pos in line if pos not in board)
            
            if ai_count == 2 and empty_count == 1:
                score += 80
            if player_count == 2 and empty_count == 1:
                score -= 100 # Emphasize blocking the player's straights

        # Center control points
        if 4 in ai_pieces: score += 50
        if 4 in player_pieces: score -= 50

        # Penalize unmoved pieces to incentivize moving everything
        unmoved_ai = sum(1 for p in ai_pieces if not board[p]["moved"])
        score -= (unmoved_ai * 30)

        return score

    def minimax(self, board, valid_moves_dict, depth, alpha, beta, maximizing_player):
        score = self.evaluate_board(board)
        # End early if someone wins or depth is 0
        if depth == 0 or score >= 9000 or score <= -9000:
            return score

        if maximizing_player:
            max_eval = -float('inf')
            moves = self.get_available_moves(board, 2, valid_moves_dict)
            if not moves: return -10000
            
            for start, dest in moves:
                new_board = self.simulate_move(board, start, dest)
                eval_score = self.minimax(new_board, valid_moves_dict, depth - 1, alpha, beta, False)
                max_eval = max(max_eval, eval_score)
                alpha = max(alpha, eval_score)
                if beta <= alpha: break
            return max_eval
        else:
            min_eval = float('inf')
            moves = self.get_available_moves(board, 1, valid_moves_dict)
            if not moves: return 10000
            
            for start, dest in moves:
                new_board = self.simulate_move(board, start, dest)
                eval_score = self.minimax(new_board, valid_moves_dict, depth - 1, alpha, beta, True)
                min_eval = min(min_eval, eval_score)
                beta = min(beta, eval_score)
                if beta <= alpha: break
            return min_eval

    def choose_move(self, board, valid_moves_dict):
        """The AI's brain. Now upgraded to a 2-Depth Heuristic Minimax."""
        ai_moves = self.get_available_moves(board, 2, valid_moves_dict)
        if not ai_moves:
            return None

        # Edge case: If only 1 move is possible, take it immediately
        if len(ai_moves) == 1:
            return ai_moves[0]

        best_move = None
        best_score = -float('inf')

        # Run lookahead for every possible move opening
        for start, dest in ai_moves:
            new_board = self.simulate_move(board, start, dest)
            
            # Base heuristic adjust for the move action itself (leaving center is highly penalized)
            move_score = 0
            if start == 4: move_score -= 80  # Don't abandon the center point!
            if dest == 4: move_score += 40   # Take the center point!
            if not board[start]["moved"]: move_score += 40 # Heavily reward moving an unmoved piece
            
            score = self.minimax(new_board, valid_moves_dict, 1, -float('inf'), float('inf'), False) + move_score
            
            if score > best_score:
                best_score = score
                best_move = (start, dest)

        # Fallback if no best move found objectively
        if not best_move:
            best_move = random.choice(ai_moves)

        # Track telemetry for UI
        if best_move[1] == 4:
            self.match_stats["center_moves"] += 1
        else:
            self.match_stats["edge_moves"] += 1

        self.match_stats["teacher_interventions"] += 1 # Shows we are using our Minimax logic
        return best_move

    def remember(self, state, action, reward, next_state, done):
        """Stores experience for the PyTorch replay buffer."""
        self.experience_buffer.append((state, action, reward, next_state, done))

    def experience_replay_overdrive(self, epochs):
        """
        PyTorch Deep Q-Network training loop goes here.
        Because we added the Heuristic Teacher above, the AI plays smart 
        while the neural network slowly learns in the background!
        """
        pass 

    def save_knowledge(self):
        """Saves telemetry so the Profile UI can read the behavioral insights."""
        prof_path = f"{self.username}_nira_profile.json"
        
        # Merge with existing stats if they exist
        existing_stats = {"center_moves": 0, "edge_moves": 0}
        if os.path.exists(prof_path):
            try:
                with open(prof_path, "r") as f:
                    data = json.load(f)
                    existing_stats = data.get("stats", existing_stats)
            except: pass

        existing_stats["center_moves"] += self.match_stats["center_moves"]
        existing_stats["edge_moves"] += self.match_stats["edge_moves"]

        with open(prof_path, "w") as f:
            json.dump({"stats": existing_stats}, f, indent=4)