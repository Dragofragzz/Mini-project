import customtkinter as ctk
import tkinter as tk
import os
import json
import numpy as np
import time
import random
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from checkers_ai import AdaptiveCheckersAI  

class CheckersBoard:
    def __init__(self):
        self.board = np.zeros((8, 8), dtype=int)
        self.setup_board()
        self.current_turn = 1 

    def setup_board(self):
        for row in range(3):
            for col in range(8):
                if (row + col) % 2 == 1: self.board[row][col] = -1
        for row in range(5, 8):
            for col in range(8):
                if (row + col) % 2 == 1: self.board[row][col] = 1

    def get_piece_moves(self, row, col):
        piece = self.board[row][col]
        if piece == 0: return {}

        jumps = self._get_jumps(self.board, row, col, piece, [])
        if jumps: return jumps 

        moves = {}
        directions = [-1] if piece == 1 else ([1] if piece == -1 else [-1, 1]) 
        for dr in directions:
            for dc in [-1, 1]:
                new_r, new_c = row + dr, col + dc
                if 0 <= new_r < 8 and 0 <= new_c < 8:
                    if self.board[new_r][new_c] == 0:
                        moves[(new_r, new_c)] = [] 
        return moves

    def _get_jumps(self, board_state, row, col, piece, current_captures):
        directions = [-1] if piece == 1 else ([1] if piece == -1 else [-1, 1])
        opponents = [-1, -2] if piece > 0 else [1, 2]
        jumps = {}
        
        for dr in directions:
            for dc in [-1, 1]:
                mid_r, mid_c = row + dr, col + dc
                end_r, end_c = row + 2*dr, col + 2*dc
                
                if 0 <= end_r < 8 and 0 <= end_c < 8:
                    if board_state[mid_r][mid_c] in opponents and board_state[end_r][end_c] == 0:
                        if (mid_r, mid_c) in current_captures: continue
                            
                        new_captures = current_captures + [(mid_r, mid_c)]
                        made_king = (piece == 1 and end_r == 0) or (piece == -1 and end_r == 7)
                        
                        if made_king:
                            jumps[(end_r, end_c)] = new_captures
                            continue 
                            
                        new_board = np.copy(board_state)
                        new_board[row][col] = 0
                        new_board[mid_r][mid_c] = 0
                        new_board[end_r][end_c] = piece
                        
                        further_jumps = self._get_jumps(new_board, end_r, end_c, piece, new_captures)
                        
                        if further_jumps: jumps.update(further_jumps) 
                        else: jumps[(end_r, end_c)] = new_captures 
        return jumps

    def make_move(self, start_pos, end_pos, captured_positions=[]):
        piece = self.board[start_pos[0]][start_pos[1]]
        self.board[start_pos[0]][start_pos[1]] = 0
        self.board[end_pos[0]][end_pos[1]] = piece
        
        for cap_r, cap_c in captured_positions:
            self.board[cap_r][cap_c] = 0
            
        if piece == 1 and end_pos[0] == 0: self.board[end_pos[0]][end_pos[1]] = 2
        elif piece == -1 and end_pos[0] == 7: self.board[end_pos[0]][end_pos[1]] = -2
            
        self.current_turn *= -1 


class CheckersApp:
    def __init__(self, parent_frame, return_callback, username):
        self.parent = parent_frame
        self.return_callback = return_callback
        self.username = username
        
        self.logic = CheckersBoard()
        self.selected_piece = None
        self.valid_moves = {}
        self.game_active = True
        
        self.match_history = [] 
        self.player_move_times = [] 
        self.turn_start_time = time.time()
        self.player_moves_count = 0
        self.ai_moves_count = 0
        
        self.ai_data_dir = "ai_models"
        self.ensure_directories_exist()
        self.ai = AdaptiveCheckersAI(username=f"{self.ai_data_dir}/{self.username}")
        
        self.ui_stats_file = f"{self.ai_data_dir}/{self.username}_ui_stats.json"
        self.ensure_ui_stats_exist()

        self.build_ui()

    def ensure_directories_exist(self):
        if not os.path.exists(self.ai_data_dir): os.makedirs(self.ai_data_dir)

    def ensure_ui_stats_exist(self):
        if not os.path.exists(self.ui_stats_file):
            initial_data = {"games_played": 0, "player_wins": 0, "player_win_rate": 0.0, "total_epochs": 0}
            with open(self.ui_stats_file, "w") as f: json.dump(initial_data, f, indent=4)

    def build_ui(self):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        bg_path = os.path.join(base_dir, "assets", "checkers_bg.jpg")
        
        # Place the image strictly at the bottom of self.parent
        if os.path.exists(bg_path):
            from PIL import Image
            img = Image.open(bg_path)
            self.chk_bg = ctk.CTkImage(light_image=img, dark_image=img, size=(1920, 1080))
            self.bg_label = ctk.CTkLabel(self.parent, text="", image=self.chk_bg)
            self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        self.header_frame = ctk.CTkFrame(self.parent, fg_color="transparent", bg_color="transparent")
        self.header_frame.pack(fill="x", pady=20, padx=40)
        
        ctk.CTkLabel(self.header_frame, text="👑 Adaptive Checkers", font=("Segoe UI", 32, "bold"), text_color="white", bg_color="transparent").pack(side="left")
        
        btn_container = ctk.CTkFrame(self.header_frame, fg_color="transparent", bg_color="transparent")
        btn_container.pack(side="right")
        
        self.abort_btn = ctk.CTkButton(btn_container, text="Abort (No Save)", font=("Segoe UI", 14), 
                                       fg_color="transparent", border_width=1, hover_color="#34495E", command=self.return_callback)
        self.abort_btn.pack(side="left", padx=10)

        self.surrender_btn = ctk.CTkButton(btn_container, text="Surrender & Report", font=("Segoe UI", 14, "bold"), 
                                           fg_color="#E74C3C", hover_color="#C0392B", command=lambda: self.trigger_match_report(player_won=False))
        self.surrender_btn.pack(side="right")

        self.main_layout = ctk.CTkFrame(self.parent, fg_color="transparent", bg_color="transparent")
        self.main_layout.place(relx=0.5, rely=0.55, anchor="center")

        self.board_size = 600
        self.square_size = self.board_size // 8
        self.canvas = tk.Canvas(self.main_layout, width=self.board_size, height=self.board_size, bg="#2C3E50", highlightthickness=2, highlightbackground="#34495E")
        self.canvas.pack(side="left")
        self.canvas.bind("<Button-1>", self.handle_click)

        sidebar = ctk.CTkFrame(self.main_layout, width=300, corner_radius=15, fg_color="#1E1E1E")
        sidebar.pack(side="right", fill="y", padx=(20, 0))
        sidebar.pack_propagate(False)

        ctk.CTkLabel(sidebar, text="Opponent AI", font=("Segoe UI", 24, "bold"), text_color="#8E44AD").pack(pady=(20, 10))
        ctk.CTkLabel(sidebar, text=f"Adapting to: {self.username}", font=("Segoe UI", 16)).pack(pady=(0, 20))

        with open(self.ui_stats_file, "r") as f: ui_stats = json.load(f)

        self.epoch_label = ctk.CTkLabel(sidebar, text=f"Total Epochs: {ui_stats['total_epochs']}", font=("Segoe UI", 18))
        self.epoch_label.pack(pady=10)
        ctk.CTkLabel(sidebar, text=f"Your Win Rate: {ui_stats['player_win_rate']}%", font=("Segoe UI", 18)).pack(pady=10)
        
        eps_percent = int(self.ai.epsilon * 100)
        ctk.CTkLabel(sidebar, text=f"AI Predictability: {100 - eps_percent}%", font=("Segoe UI", 16), text_color="gray").pack(pady=10)

        self.status_label = ctk.CTkLabel(sidebar, text="Status: Your move! (Red)", font=("Segoe UI", 16, "bold"), text_color="#27AE60")
        self.status_label.pack(side="bottom", pady=30)
        
        self.report_frame = ctk.CTkFrame(self.parent, corner_radius=20, fg_color="#1E1E1E")
        self.update_board_ui()

    def update_board_ui(self):
        self.canvas.delete("all")
        color1, color2 = "#ECF0F1", "#34495E"
        for row in range(8):
            for col in range(8):
                color = color1 if (row + col) % 2 == 0 else color2
                x1, y1 = col * self.square_size, row * self.square_size
                x2, y2 = x1 + self.square_size, y1 + self.square_size
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="")

        if self.selected_piece:
            r, c = self.selected_piece
            x1, y1 = c * self.square_size, r * self.square_size
            x2, y2 = x1 + self.square_size, y1 + self.square_size
            self.canvas.create_rectangle(x1, y1, x2, y2, fill="#F39C12", outline="") 

            for move_r, move_c in self.valid_moves.keys():
                x = move_c * self.square_size + self.square_size // 2
                y = move_r * self.square_size + self.square_size // 2
                self.canvas.create_oval(x - 10, y - 10, x + 10, y + 10, fill="#2ecc71", outline="") 

        for row in range(8):
            for col in range(8):
                piece = self.logic.board[row][col]
                if piece != 0:
                    x = col * self.square_size + self.square_size // 2
                    y = row * self.square_size + self.square_size // 2
                    radius = self.square_size // 2 - 10
                    fill, outline = ("#1A252F", "#000000") if piece in [-1, -2] else ("#E74C3C", "#C0392B")
                    self.canvas.create_oval(x - radius, y - radius, x + radius, y + radius, fill=fill, outline=outline, width=3)
                    if abs(piece) == 2: self.canvas.create_text(x, y, text="K", font=("Arial", 20, "bold"), fill="#F1C40F")

    def handle_click(self, event):
        if self.logic.current_turn != 1 or not self.game_active: return 

        col = event.x // self.square_size
        row = event.y // self.square_size

        if self.selected_piece and (row, col) in self.valid_moves:
            self.player_move_times.append(time.time() - self.turn_start_time)

            piece = self.logic.board[self.selected_piece[0]][self.selected_piece[1]]
            made_king = (piece == 1 and row == 0)
            captured_pieces = self.valid_moves[(row, col)]
            
            intermediate_reward = len(captured_pieces) * 2.0
            if made_king: intermediate_reward += 5.0
            
            self.match_history.append({
                "board": self.logic.board.copy().tolist(),
                "reward": intermediate_reward
            })
            
            self.ai.record_player_move(self.selected_piece, (row, col), captured_pieces, made_king)
            self.player_moves_count += 1
            self.logic.make_move(self.selected_piece, (row, col), captured_pieces)
            
            self.selected_piece = None
            self.valid_moves = {}
            self.update_board_ui()
            
            if self.logic.current_turn == -1:
                self.status_label.configure(text="Status: AI is calculating...", text_color="#E67E22")
                
                base_delay = 200
                uncertainty_delay = int(self.ai.epsilon * 800) 
                jitter = random.randint(-100, 150) 
                calculated_delay = max(150, base_delay + uncertainty_delay + jitter)
                
                self.parent.after(calculated_delay, self.ai_play_turn) 
            return

        piece = self.logic.board[row][col]
        if piece in [1, 2]: 
            moves = self.logic.get_piece_moves(row, col)
            if moves:
                self.selected_piece = (row, col)
                self.valid_moves = moves
            else:
                self.selected_piece = None
                self.valid_moves = {}
            self.update_board_ui()

    def ai_play_turn(self):
        if not self.game_active: return
        best_move = self.ai.choose_move(self.logic)
        
        if best_move:
            self.logic.make_move(best_move['start'], best_move['end'], best_move['captured'])
            self.ai_moves_count += 1
            self.update_board_ui()
            self.status_label.configure(text="Status: Your move! (Red)", text_color="#27AE60")
            self.turn_start_time = time.time()
        else:
            self.trigger_match_report(player_won=True)

    def trigger_match_report(self, player_won):
        self.game_active = False
        self.header_frame.pack_forget()
        self.main_layout.pack_forget()
        self.report_frame.pack(fill="both", expand=True, padx=50, pady=40)
        
        title_text = "🏆 Victory!" if player_won else "💀 Defeat / Surrendered"
        title_color = "#F1C40F" if player_won else "#E74C3C"

        ctk.CTkLabel(self.report_frame, text="Match Analysis Report", font=("Segoe UI", 36, "bold")).pack(pady=(20, 5))
        ctk.CTkLabel(self.report_frame, text=title_text, font=("Segoe UI", 24, "bold"), text_color=title_color).pack(pady=(0, 20))

        content_frame = ctk.CTkFrame(self.report_frame, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=20)

        text_stats = ctk.CTkFrame(content_frame, fg_color="#2C3E50", corner_radius=10)
        text_stats.pack(side="left", fill="both", expand=True, padx=(0, 10))

        ctk.CTkLabel(text_stats, text="AI Profiling Engine", font=("Segoe UI", 20, "bold")).pack(pady=(20, 10))
        ai_generated_report = self.ai.generate_analysis_report()
        
        report_box = ctk.CTkTextbox(text_stats, font=("Segoe UI", 16), text_color="#ECF0F1", fg_color="transparent")
        report_box.pack(fill="both", expand=True, padx=20, pady=10)
        report_box.insert("0.0", ai_generated_report)
        report_box.configure(state="disabled")

        graph_frame = ctk.CTkFrame(content_frame, fg_color="#2C3E50", corner_radius=10)
        graph_frame.pack(side="right", fill="both", expand=True, padx=(10, 0))
        
        ctk.CTkLabel(graph_frame, text="Board Usage Analytics", font=("Segoe UI", 20, "bold")).pack(pady=(20, 10))
        
        left_moves = self.ai.match_stats.get("left_side_moves", 0)
        right_moves = self.ai.match_stats.get("right_side_moves", 0)
        center_moves = max(0, self.player_moves_count - left_moves - right_moves)
        
        self.draw_analytics_graph(graph_frame, left_moves, center_moves, right_moves)

        self.return_btn = ctk.CTkButton(self.report_frame, text="Return to Hub", font=("Segoe UI", 18, "bold"), 
                                        width=250, height=50, fg_color="#27AE60", hover_color="#1E8449",
                                        command=self.return_callback)
        self.return_btn.pack(pady=20)

        self.parent.after(100, lambda: self.process_background_training(player_won))

    def draw_analytics_graph(self, parent_frame, left, center, right):
        fig = plt.Figure(figsize=(4, 2.5), dpi=100, facecolor='#2C3E50')
        ax = fig.add_subplot(111)
        ax.set_facecolor('#2C3E50')
        
        bars = ax.bar(['Left', 'Center', 'Right'], [left, center, right], color=['#E74C3C', '#3498DB', '#2ECC71'], width=0.6)
        
        ax.tick_params(colors='#ECF0F1')
        ax.spines['bottom'].set_color('#ECF0F1')
        ax.spines['left'].set_color('#ECF0F1')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        
        for bar in bars:
            height = bar.get_height()
            ax.annotate(f'{int(height)}', xy=(bar.get_x() + bar.get_width() / 2, height), xytext=(0, 3), textcoords="offset points", ha='center', va='bottom', color='#ECF0F1', fontweight='bold')

        canvas = FigureCanvasTkAgg(fig, master=parent_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(pady=10, fill="both", expand=True)

    def process_background_training(self, player_won):
        final_reward = -10.0 if player_won else 10.0
        
        for i in range(len(self.match_history) - 1):
            old_b = np.array(self.match_history[i]["board"])
            new_b = np.array(self.match_history[i+1]["board"])
            reward = self.match_history[i].get("reward", 0.0)
            self.ai.experience_buffer.append((old_b, reward, new_b))
            
        if self.match_history:
            last_b = np.array(self.match_history[-1]["board"])
            self.ai.experience_buffer.append((last_b, final_reward, self.logic.board.copy()))
            
        self.ai.end_of_game_training()

        with open(self.ui_stats_file, "r") as f: ui_stats = json.load(f)
        ui_stats["games_played"] += 1
        if player_won: ui_stats["player_wins"] += 1
        ui_stats["player_win_rate"] = round((ui_stats["player_wins"] / max(1, ui_stats["games_played"])) * 100, 2)
        ui_stats["total_epochs"] += 300 
        
        with open(self.ui_stats_file, "w") as f: json.dump(ui_stats, f, indent=4)