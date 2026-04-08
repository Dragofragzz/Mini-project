import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import random
import os
import json
import copy
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from nira_ai import AdaptiveNiraAI

class NiraApp:
    def __init__(self, master_frame, exit_callback, username):
        self.master = master_frame
        self.exit_callback = exit_callback
        self.username = username
        
        self.game_frame = ctk.CTkFrame(self.master, fg_color="transparent")
        self.analysis_frame = ctk.CTkFrame(self.master, fg_color="transparent")
        
        self.ai_data_dir = "ai_models"
        self.ensure_ai_profile_exists()
        
        self.ai = AdaptiveNiraAI(username=f"{self.ai_data_dir}/{self.username}")
        
        self.ui_stats_file = f"{self.ai_data_dir}/{self.username}_nira_ui_stats.json"
        self.ensure_ui_stats_exist()
        
        self.points = {
            0: (100, 100), 1: (250, 100), 2: (400, 100),
            3: (100, 250), 4: (250, 250), 5: (400, 250),
            6: (100, 400), 7: (250, 400), 8: (400, 400)
        }
        
        self.valid_moves = {
            0: [1, 3, 4], 1: [0, 2, 4], 2: [1, 5, 4],
            3: [0, 6, 4], 4: [0, 1, 2, 3, 5, 6, 7, 8], 5: [2, 8, 4],
            6: [3, 7, 4], 7: [6, 8, 4], 8: [5, 7, 4]
        }
        
        self.win_lines = [
            (0,1,2), (3,4,5), (6,7,8), 
            (0,3,6), (1,4,7), (2,5,8), 
            (0,4,8), (2,4,6)           
        ]
        
        self.setup_game_ui()
        self.start_game() 

    def ensure_ai_profile_exists(self):
        if not os.path.exists(self.ai_data_dir): os.makedirs(self.ai_data_dir)

    def ensure_ui_stats_exist(self):
        if not os.path.exists(self.ui_stats_file):
            initial_data = {"games_played": 0, "player_wins": 0, "player_win_rate": 0.0, "total_epochs": 0}
            with open(self.ui_stats_file, "w") as f: json.dump(initial_data, f, indent=4)

    def setup_game_ui(self):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        bg_path = os.path.join(base_dir, "assets", "nira_bg.jpg")
        
        # Place the image strictly at the bottom of the game frame
        if os.path.exists(bg_path):
            from PIL import Image
            img = Image.open(bg_path)
            self.nira_bg = ctk.CTkImage(light_image=img, dark_image=img, size=(1920, 1080))
            self.bg_label = ctk.CTkLabel(self.game_frame, text="", image=self.nira_bg)
            self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        top_frame = ctk.CTkFrame(self.game_frame, fg_color="transparent", bg_color="transparent")
        top_frame.pack(fill="x", pady=(0, 10))
        
        ctk.CTkButton(top_frame, text="Abort (No Save)", command=self.exit_callback, fg_color="transparent", border_width=1, hover_color="#34495E", font=("Segoe UI", 12, "bold"), width=120).pack(side="right", padx=10)
        ctk.CTkButton(top_frame, text="Surrender & Report", command=lambda: self.end_game("AI Wins by Surrender!"), fg_color="#E74C3C", hover_color="#C0392B", font=("Segoe UI", 12, "bold"), width=140).pack(side="right")
        
        self.status_label = ctk.CTkLabel(top_frame, text="", font=("Segoe UI", 20, "bold"), text_color="#3498DB", bg_color="transparent")
        self.status_label.pack(side="left", expand=True)

        board_container = ctk.CTkFrame(self.game_frame, fg_color="#1E1E1E", border_width=2, border_color="#3A3A3A")
        board_container.pack(expand=True)
        
        self.canvas = tk.Canvas(board_container, width=500, height=500, bg="#1E1E1E", highlightthickness=0)
        self.canvas.pack(padx=20, pady=20)
        self.canvas.bind("<Button-1>", self.on_click)

    def start_game(self):
        self.analysis_frame.pack_forget()
        self.game_frame.pack(expand=True, fill="both", padx=20, pady=20)
        
        self.board = {
            6: {"player": 1, "moved": False}, 7: {"player": 1, "moved": False}, 8: {"player": 1, "moved": False},
            0: {"player": 2, "moved": False}, 1: {"player": 2, "moved": False}, 2: {"player": 2, "moved": False}
        }
        
        self.current_turn = 1
        self.selected_pos = None
        self.last_move = None  
        self.game_over = False
        
        self.match_history = [] 
        self.move_count = 0
        self.player_center_visits = 0
        self.ai.match_stats["teacher_interventions"] = 0 
        
        self.status_label.configure(text=f"Playing as: {self.username}")
        self.draw_board()

    def draw_board(self):
        self.canvas.delete("all")
        
        edges = [(0,2), (2,8), (8,6), (6,0), (1,7), (3,5), (0,8), (2,6)]
        for start, end in edges:
            x1, y1 = self.points[start]
            x2, y2 = self.points[end]
            self.canvas.create_line(x1, y1, x2, y2, fill="#7F8C8D", width=3)
            
        for pos, (x, y) in self.points.items():
            color = "#F1C40F" if self.selected_pos == pos else "#34495E"
            self.canvas.create_oval(x-12, y-12, x+12, y+12, fill=color, outline="#2C3E50")

        if self.last_move:
            prev_pos, _ = self.last_move
            px, py = self.points[prev_pos]
            self.canvas.create_oval(px-8, py-8, px+8, py+8, fill="#F1C40F", outline="")

        for pos, data in self.board.items():
            x, y = self.points[pos]
            color = "#3498DB" if data["player"] == 1 else "#E67E22"
            self.canvas.create_oval(x-20, y-20, x+20, y+20, fill=color, outline="white", width=2)
            
            if not data["moved"]:
                self.canvas.create_oval(x-6, y-6, x+6, y+6, fill="#E74C3C", outline="")

    def get_state_string(self):
        state = ["E"] * 9
        for pos, data in self.board.items():
            state[pos] = f'P{data["player"]}{"M" if data["moved"] else "U"}'
        return "-".join(state)

    def on_click(self, event):
        if self.current_turn != 1 or self.game_over: return
        
        clicked_pos = None
        for pos, (x, y) in self.points.items():
            if abs(event.x - x) < 25 and abs(event.y - y) < 25:
                clicked_pos = pos
                break
                
        if clicked_pos is None: return

        if clicked_pos in self.board and self.board[clicked_pos]["player"] == 1:
            self.selected_pos = clicked_pos
            self.draw_board()
        elif self.selected_pos is not None and clicked_pos not in self.board:
            if clicked_pos in self.valid_moves[self.selected_pos]:
                
                self.match_history.append({
                    "player": 1,
                    "board": copy.deepcopy(self.board),
                    "move": (self.selected_pos, clicked_pos)
                })
                
                self.execute_move(self.selected_pos, clicked_pos, 1)

    def execute_move(self, start, end, player):
        if player == 1 and end == 4:
            self.player_center_visits += 1

        piece = self.board.pop(start)
        piece["moved"] = True
        self.board[end] = piece
        self.selected_pos = None
        self.last_move = (start, end)
        self.move_count += 1
        
        self.draw_board()
        
        if self.check_win(player):
            self.end_game(f"{'You Win!' if player == 1 else 'AI Wins!'}")
            return

        self.current_turn = 2 if player == 1 else 1
        self.status_label.configure(text="AI is calculating..." if self.current_turn == 2 else f"Playing as: {self.username}")
        
        if self.current_turn == 2:
            base_delay = 200
            uncertainty_delay = int(self.ai.epsilon * 800)
            jitter = random.randint(-100, 150)
            calculated_delay = max(150, base_delay + uncertainty_delay + jitter)
            
            self.master.after(calculated_delay, self.ai_move)
        else:
            # Check if player is trapped
            has_moves = False
            for pos, data in self.board.items():
                if data["player"] == 1:
                    for dest in self.valid_moves[pos]:
                        if dest not in self.board:
                            has_moves = True
                            break
                if has_moves: break
            
            if not has_moves:
                self.end_game("AI Wins! You are trapped.")
                return

    def ai_move(self):
        if self.game_over: return
        
        best_move = self.ai.choose_move(self.board, self.valid_moves)
        
        if not best_move:
            self.end_game("You Win! AI is trapped.")
            return

        self.match_history.append({
            "player": 2,
            "board": copy.deepcopy(self.board),
            "move": best_move
        })

        self.execute_move(best_move[0], best_move[1], 2)

    def check_win(self, player):
        player_positions = [pos for pos, data in self.board.items() if data["player"] == player]
        moved_status = [self.board[pos]["moved"] for pos in player_positions]
        if False in moved_status: return False
        for line in self.win_lines:
            if all(pos in player_positions for pos in line): return True
        return False

    def end_game(self, result_text):
        self.game_over = True
        self.status_label.configure(text="Game Over!")
        self.master.after(1000, lambda: self.show_analysis(result_text))

    def show_analysis(self, result_text):
        self.game_frame.pack_forget()
        self.analysis_frame.pack(expand=True, fill="both", padx=20, pady=20)
        
        for widget in self.analysis_frame.winfo_children(): widget.destroy()
            
        ctk.CTkLabel(self.analysis_frame, text="Nira AI Analysis Report", font=("Segoe UI", 36, "bold")).pack(pady=(20, 5))
        color = "#2ECC71" if "You Win" in result_text else ("#F1C40F" if "Draw" in result_text else "#E74C3C")
        ctk.CTkLabel(self.analysis_frame, text=result_text, font=("Segoe UI", 24, "bold"), text_color=color).pack(pady=(0, 20))

        content_frame = ctk.CTkFrame(self.analysis_frame, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=20)

        text_stats = ctk.CTkFrame(content_frame, fg_color="#2C3E50", corner_radius=10)
        text_stats.pack(side="left", fill="both", expand=True, padx=(0, 10))

        ctk.CTkLabel(text_stats, text="AI Engine Telemetry", font=("Segoe UI", 20, "bold")).pack(pady=(20, 10))
        
        eps_percent = int((1.0 - self.ai.epsilon) * 100)
        interventions = self.ai.match_stats["teacher_interventions"]
        
        ctk.CTkLabel(text_stats, text=f"Total Moves: {self.move_count}", font=("Segoe UI", 16)).pack(pady=5)
        ctk.CTkLabel(text_stats, text=f"Neural Confidence: {eps_percent}%", font=("Segoe UI", 18, "bold"), text_color="#3498DB").pack(pady=(15, 5))
        ctk.CTkLabel(text_stats, text=f"Teacher Interventions: {interventions}", font=("Segoe UI", 16), text_color="#E67E22").pack(pady=5)
        
        insight = "AI Update: Player favors edge movement. Adjusting weights to control the center." 
        edge_visits = self.move_count - self.player_center_visits
        if self.player_center_visits > edge_visits:
            insight = "AI Update: Player aggressively fights for the center. Adjusting diagonal defense weights."
            
        report_box = ctk.CTkTextbox(text_stats, font=("Segoe UI", 16), text_color="#ECF0F1", fg_color="transparent", height=80)
        report_box.pack(fill="x", padx=20, pady=20)
        report_box.insert("0.0", insight)
        report_box.configure(state="disabled")

        graph_frame = ctk.CTkFrame(content_frame, fg_color="#2C3E50", corner_radius=10)
        graph_frame.pack(side="right", fill="both", expand=True, padx=(10, 0))

        fig = Figure(figsize=(4, 2.5), dpi=100)
        fig.patch.set_facecolor('#2C3E50') 
        ax = fig.add_subplot(111)
        ax.set_facecolor('#2C3E50')
        
        if edge_visits < 0: edge_visits = 0
        
        ax.bar(['Center Uses', 'Edge Uses'], [self.player_center_visits, edge_visits], color=['#9B59B6', '#3498DB'])
        ax.set_title("Player Spatial Bias", color="white", fontweight="bold")
        ax.tick_params(colors="white") 
        ax.spines['bottom'].set_color('white')
        ax.spines['left'].set_color('white')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        fig.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, master=graph_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(pady=20, fill="both", expand=True)
        
        self.training_status_lbl = ctk.CTkLabel(self.analysis_frame, text="🧠 AI is analyzing match data... Please wait.", 
                                                font=("Segoe UI", 16, "italic"), text_color="#E67E22")
        self.training_status_lbl.pack(pady=10)
        
        self.return_btn = ctk.CTkButton(self.analysis_frame, text="Return to Hub", command=self.exit_callback, font=("Segoe UI", 16, "bold"), fg_color="#34495E", hover_color="#922B21", width=250, height=50, state="disabled")
        self.return_btn.pack(pady=10)

        player_won = "You Win" in result_text
        self.master.after(1500, lambda: self.process_background_training(player_won))

    def process_background_training(self, player_won):
        ai_reward = -1.0 if player_won else 1.0
        if "Draw" in self.status_label.cget("text"): ai_reward = 0.0

        for i in range(len(self.match_history)):
            if self.match_history[i]["player"] == 2:
                state = self.match_history[i]["board"]
                action = self.match_history[i]["move"]
                
                next_state = None
                done = False
                for j in range(i + 1, len(self.match_history)):
                    if self.match_history[j]["player"] == 2:
                        next_state = self.match_history[j]["board"]
                        break
                        
                if next_state is None:
                    next_state = self.board 
                    done = True
                    
                self.ai.remember(state, action, ai_reward, next_state, done)

        self.ai.experience_replay_overdrive(epochs=300)
        self.ai.save_knowledge()

        with open(self.ui_stats_file, "r") as f: ui_stats = json.load(f)

        ui_stats["games_played"] += 1
        if player_won: ui_stats["player_wins"] += 1
            
        win_rate = (ui_stats["player_wins"] / max(1, ui_stats["games_played"])) * 100
        ui_stats["player_win_rate"] = round(win_rate, 2)
        ui_stats["total_epochs"] += 300 
        
        with open(self.ui_stats_file, "w") as f: json.dump(ui_stats, f, indent=4)
            
        self.training_status_lbl.configure(text="✅ PyTorch Model Updated! Neural Weights Saved.", text_color="#27AE60")
        self.return_btn.configure(state="normal", fg_color="#27AE60", hover_color="#1E8449")