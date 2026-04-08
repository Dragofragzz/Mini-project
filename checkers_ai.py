import torch
import torch.nn as nn
import torch.optim as optim
import random
import numpy as np
import json
import os
import copy

class DQN(nn.Module):
    def __init__(self):
        super(DQN, self).__init__()
        # Input: 64*4 (One-Hot Board) + 2 (Player Left/Right Tendencies) = 258
        self.model = nn.Sequential(
            nn.Linear(258, 256),
            nn.ReLU(),
            nn.Linear(256, 128),
            nn.ReLU(),
            nn.Linear(128, 1)
        )

    def forward(self, x):
        return self.model(x)


class AdaptiveCheckersAI:
    def __init__(self, username="player"):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = DQN().to(self.device)

        self.optimizer = optim.Adam(self.model.parameters(), lr=0.001)
        self.criterion = nn.MSELoss()

        self.epsilon = 0.3
        self.gamma = 0.9

        self.experience_buffer = []

        self.username = username
        self.model_path = f"{self.username}.pth"
        self.profile_path = f"{self.username}.json"

        self.load_model()

        self.match_stats = {
            "left_side_moves": 0,
            "right_side_moves": 0
        }

    def load_model(self):
        if os.path.exists(self.model_path):
            self.model.load_state_dict(torch.load(self.model_path, weights_only=True))
    
    def save_model(self):
        torch.save(self.model.state_dict(), self.model_path)

    # =============================
    # NORMALIZED INPUTS & MODELING
    # =============================
    def get_state_vector(self, board):
        board_array = np.array(board).flatten()
        
        # Neural Networks prefer normalized, separated binary layers
        p1_men = (board_array == 1).astype(np.float32)
        p1_kings = (board_array == 2).astype(np.float32)
        ai_men = (board_array == -1).astype(np.float32)
        ai_kings = (board_array == -2).astype(np.float32)

        # Opponent Modeling: Feeding player behavior directly into the network!
        total_moves = max(1, self.match_stats["left_side_moves"] + self.match_stats["right_side_moves"])
        left_ratio = self.match_stats["left_side_moves"] / total_moves
        right_ratio = self.match_stats["right_side_moves"] / total_moves

        state = np.concatenate([p1_men, p1_kings, ai_men, ai_kings, [left_ratio, right_ratio]])
        return torch.FloatTensor(state).to(self.device)

    def evaluate_board(self, board):
        state_tensor = self.get_state_vector(board)
        with torch.no_grad():
            return self.model(state_tensor).item()

    # =============================
    # MULTI-STEP MINIMAX (Depth 2)
    # =============================
    def minimax(self, logic, depth, alpha, beta, maximizing_player):
        if depth == 0:
            return self.evaluate_board(logic.board)

        valid_moves = self.get_all_valid_moves(logic, ai_turn=maximizing_player)
        
        if not valid_moves:
            return -9999 if maximizing_player else 9999

        if maximizing_player:
            max_eval = -float('inf')
            for move in valid_moves:
                new_logic = copy.deepcopy(logic)
                new_logic.make_move(move['start'], move['end'], move['captured'])
                eval_score = self.minimax(new_logic, depth - 1, alpha, beta, False)
                max_eval = max(max_eval, eval_score)
                alpha = max(alpha, eval_score)
                if beta <= alpha: break
            return max_eval
        else:
            min_eval = float('inf')
            for move in valid_moves:
                new_logic = copy.deepcopy(logic)
                new_logic.make_move(move['start'], move['end'], move['captured'])
                eval_score = self.minimax(new_logic, depth - 1, alpha, beta, True)
                min_eval = min(min_eval, eval_score)
                beta = min(beta, eval_score)
                if beta <= alpha: break
            return min_eval

    def get_all_valid_moves(self, logic, ai_turn=True):
        moves = []
        target_pieces = [-1, -2] if ai_turn else [1, 2]
        
        for r in range(8):
            for c in range(8):
                if logic.board[r][c] in target_pieces:
                    piece_moves = logic.get_piece_moves(r, c)
                    for end_pos, captured in piece_moves.items():
                        moves.append({'start': (r, c), 'end': end_pos, 'captured': captured})
        return moves

    def choose_move(self, logic):
        valid_moves = self.get_all_valid_moves(logic, ai_turn=True)
        if not valid_moves: return None

        # Explore vs Exploit
        if random.random() < self.epsilon:
            return random.choice(valid_moves)

        best_move = None
        max_score = -float('inf')

        # Run 2-step lookahead for every possible move
        for move in valid_moves:
            temp_logic = copy.deepcopy(logic)
            temp_logic.make_move(move['start'], move['end'], move['captured'])
            
            # Use Minimax to see how the player might respond!
            score = self.minimax(temp_logic, depth=1, alpha=-float('inf'), beta=float('inf'), maximizing_player=False)
            
            if score > max_score:
                max_score = score
                best_move = move

        return best_move or random.choice(valid_moves)

    def record_player_move(self, start, end, captured, made_king):
        _, col = end
        if col < 4:
            self.match_stats["left_side_moves"] += 1
        else:
            self.match_stats["right_side_moves"] += 1

    # =============================
    # TRAINING (300 Epochs)
    # =============================
    def end_of_game_training(self):
        if len(self.experience_buffer) < 10: return

        # Massive 300x Experience Replay
        for _ in range(300): 
            batch = random.sample(self.experience_buffer, min(64, len(self.experience_buffer)))

            for state, reward, next_state in batch:
                state_tensor = self.get_state_vector(state)
                next_tensor = self.get_state_vector(next_state)

                # The Bellman Equation!
                target = reward + self.gamma * self.model(next_tensor).item()
                prediction = self.model(state_tensor)

                loss = self.criterion(prediction, torch.tensor([target]).to(self.device))

                self.optimizer.zero_grad()
                loss.backward()
                self.optimizer.step()

        self.epsilon = max(0.01, self.epsilon * 0.995)
        self.save_model()

    def generate_analysis_report(self):
        total_moves = self.match_stats["left_side_moves"] + self.match_stats["right_side_moves"]
        if total_moves == 0: return "Not enough data to analyze player behavior."

        left = self.match_stats["left_side_moves"]
        right = self.match_stats["right_side_moves"]

        tendency = "You play evenly across the board."
        if left > right: tendency = "You heavily favor the LEFT flank."
        elif right > left: tendency = "You heavily favor the RIGHT flank."

        return f"""Pilot Behavior Analysis:

- Combat Moves Analyzed: {total_moves}
- Left Flank Aggression: {left}
- Right Flank Aggression: {right}

Insight:
{tendency}

AI Neural Link:
The DQN has absorbed your positional data and is integrating it directly into its next-generation weights."""