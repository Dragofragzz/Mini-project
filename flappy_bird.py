import customtkinter as ctk
import tkinter as tk
import random
import json
import os

class FlappyBirdApp:
    def __init__(self, parent_frame, return_callback, username="Player"):
        self.parent = parent_frame
        self.return_callback = return_callback
        self.username = username
        
        # --- GAME CONSTANTS (Adjusted for easier start) ---
        self.game_width = 450
        self.game_height = 600
        self.gravity = 0.5       # Makes the bird floatier
        self.jump_strength = -8  # Balances the lower gravity
        self.bird_x = 100
        
        # --- AI ADAPTATION VARIABLES (Mid-Way Logic) ---
        self.score = 0
        self.consecutive_deaths = 0 # Helps AI know if you are struggling
        
        # Base difficulty settings
        self.base_pipe_speed = 2.5  
        self.base_pipe_gap = 220    # Vertical gap between top and bottom pipe
        self.base_horizontal_gap = 380 # Physical distance between left and right pipes
        
        # Active difficulty settings (These change in real-time)
        self.current_pipe_speed = self.base_pipe_speed
        self.current_pipe_gap = self.base_pipe_gap
        self.current_horizontal_gap = self.base_horizontal_gap
        self.ai_hostility = 0 # 0% to 100%

        # State tracking
        self.bird_y = self.game_height // 2
        self.velocity = 0
        self.pipes = []
        self.game_active = False
        self.game_loop_id = None
        self.pipe_spawn_id = None

        # --- STATS TRACKING ---
        self.ai_data_dir = "ai_models"
        if not os.path.exists(self.ai_data_dir): os.makedirs(self.ai_data_dir)
        self.stats_file = os.path.join(self.ai_data_dir, f"{self.username}_flappy_stats.json")
        self.load_stats()

        self.build_ui()

    def load_stats(self):
        if os.path.exists(self.stats_file):
            with open(self.stats_file, "r") as f:
                self.stats = json.load(f)
        else:
            self.stats = {
                "games_played": 0,
                "highest_score": 0,
                "max_hostility": 0,
                "total_crashes": 0
            }

    def save_stats(self):
        with open(self.stats_file, "w") as f:
            json.dump(self.stats, f, indent=4)

    def build_ui(self):
        # --- BACKGROUND IMAGE ---
        base_dir = os.path.dirname(os.path.abspath(__file__))
        bg_path = os.path.join(base_dir, "assets", "floppy_bg.webp")
        if os.path.exists(bg_path):
            from PIL import Image
            img = Image.open(bg_path)
            self.flappy_bg = ctk.CTkImage(light_image=img, dark_image=img, size=(1920, 1080))
            bg_label = ctk.CTkLabel(self.parent, text="", image=self.flappy_bg)
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        # --- HEADER ---
        self.header_frame = ctk.CTkFrame(self.parent, fg_color="transparent", bg_color="transparent")
        self.header_frame.pack(fill="x", pady=10, padx=40)
        
        ctk.CTkLabel(self.header_frame, text="🦅 Adaptive Flappy Bird", font=("Segoe UI", 32, "bold")).pack(side="left")
        
        ctk.CTkButton(self.header_frame, text="Exit to Hub", font=("Segoe UI", 14, "bold"), 
                      fg_color="#C0392B", hover_color="#922B21", 
                      command=self.exit_game).pack(side="right")

        # --- MAIN LAYOUT ---
        self.main_layout = ctk.CTkFrame(self.parent, fg_color="transparent")
        self.main_layout.place(relx=0.5, rely=0.55, anchor="center")

        # 1. Game Canvas (Left)
        canvas_frame = ctk.CTkFrame(self.main_layout, fg_color="#1E1E1E", border_width=3, border_color="#3498DB")
        canvas_frame.pack(side="left", padx=(0, 20))
        
        self.canvas = tk.Canvas(canvas_frame, width=self.game_width, height=self.game_height, 
                                bg="#71C5CF", highlightthickness=0) # Classic Flappy Bird Sky Blue
        self.canvas.pack(padx=5, pady=5)
        
        # Bind controls
        self.canvas.bind("<Button-1>", self.jump)
        self.parent.winfo_toplevel().bind("<space>", self.jump)
        
        # 2. Real-Time Telemetry Sidebar (Right)
        sidebar = ctk.CTkFrame(self.main_layout, width=350, corner_radius=15, fg_color="#1E1E1E")
        sidebar.pack(side="right", fill="y")
        sidebar.pack_propagate(False)

        ctk.CTkLabel(sidebar, text="Real-Time AI Telemetry", font=("Segoe UI", 22, "bold"), text_color="#F1C40F").pack(pady=(20, 10))
        ctk.CTkLabel(sidebar, text=f"Player: {self.username}", font=("Segoe UI", 16)).pack(pady=(0, 20))

        # Live Stats
        self.score_lbl = ctk.CTkLabel(sidebar, text="Score: 0", font=("Segoe UI", 36, "bold"), text_color="white")
        self.score_lbl.pack(pady=10)

        stats_box = ctk.CTkFrame(sidebar, fg_color="#2C3E50", corner_radius=10)
        stats_box.pack(pady=20, padx=20, fill="x")
        
        ctk.CTkLabel(stats_box, text="AI Engine Parameters", font=("Segoe UI", 16, "bold")).pack(pady=10)
        self.speed_lbl = ctk.CTkLabel(stats_box, text=f"Pipe Speed: {self.current_pipe_speed} px/frame", font=("Segoe UI", 14))
        self.speed_lbl.pack(pady=5)
        self.gap_lbl = ctk.CTkLabel(stats_box, text=f"Vert. Gap: {self.current_pipe_gap} px", font=("Segoe UI", 14))
        self.gap_lbl.pack(pady=5)
        self.h_gap_lbl = ctk.CTkLabel(stats_box, text=f"Horiz. Distance: {self.current_horizontal_gap} px", font=("Segoe UI", 14))
        self.h_gap_lbl.pack(pady=5)
        
        # AI Hostility Progress Bar
        ctk.CTkLabel(sidebar, text="AI Hostility Level", font=("Segoe UI", 16, "bold")).pack(pady=(20, 5))
        self.hostility_bar = ctk.CTkProgressBar(sidebar, width=250, height=20, progress_color="#E74C3C")
        self.hostility_bar.pack(pady=5)
        self.hostility_bar.set(0)
        
        self.ai_status_lbl = ctk.CTkLabel(sidebar, text="Status: Observing Player...", font=("Segoe UI", 14, "italic"), text_color="#BDC3C7")
        self.ai_status_lbl.pack(pady=10)

        # Start Screen Overlay
        self.draw_start_screen()

    # ==========================================
    #          DRAWING & GRAPHICS
    # ==========================================
    def draw_start_screen(self):
        self.canvas.delete("all")
        self.draw_bird(self.bird_x, self.game_height // 2)
        self.canvas.create_text(self.game_width//2, self.game_height//2 - 50, 
                                text="Click or Press SPACE to Start", 
                                font=("Segoe UI", 20, "bold"), fill="white")

    def draw_bird(self, x, y):
        """Draws a custom geometric bird instead of a boring ball."""
        # Body
        self.canvas.create_oval(x - 15, y - 12, x + 15, y + 12, fill="#F1C40F", outline="#D4AC0D", width=2, tags="bird")
        # Beak
        self.canvas.create_polygon(x + 10, y - 5, x + 25, y, x + 10, y + 5, fill="#E67E22", outline="#D35400", tags="bird")
        # Eye (White part)
        self.canvas.create_oval(x + 5, y - 10, x + 13, y - 2, fill="white", outline="gray", tags="bird")
        # Pupil (Black part)
        self.canvas.create_oval(x + 9, y - 8, x + 12, y - 5, fill="black", outline="black", tags="bird")
        # Wing
        wing_y_offset = -5 if self.velocity < 0 else 2 # Flap wing based on velocity!
        self.canvas.create_oval(x - 12, y + wing_y_offset, x - 2, y + wing_y_offset + 8, fill="white", outline="gray", tags="bird")

    def render_frame(self):
        self.canvas.delete("all")
        
        # Draw Pipes
        for pipe in self.pipes:
            # Top Pipe
            self.canvas.create_rectangle(pipe['x'], 0, pipe['x'] + 60, pipe['top_height'], 
                                         fill="#2ECC71", outline="#27AE60", width=3)
            # Bottom Pipe
            self.canvas.create_rectangle(pipe['x'], pipe['bottom_y'], pipe['x'] + 60, self.game_height, 
                                         fill="#2ECC71", outline="#27AE60", width=3)
            
            # Draw a subtle "danger zone" indicator if AI is very hostile
            if self.ai_hostility > 70:
                self.canvas.create_line(pipe['x'], pipe['top_height'], pipe['x']+60, pipe['top_height'], fill="red", width=2)
                self.canvas.create_line(pipe['x'], pipe['bottom_y'], pipe['x']+60, pipe['bottom_y'], fill="red", width=2)

        # Draw Bird
        self.draw_bird(self.bird_x, self.bird_y)

    # ==========================================
    #          REAL-TIME AI ADAPTATION
    # ==========================================
    def adjust_difficulty_real_time(self):
        """Calculates player skill and actively changes game physics mid-flight."""
        if self.score == 0: return

        # AI calculates hostility based on current score vs consecutive deaths
        calculated_hostility = min(100, (self.score * 5) - (self.consecutive_deaths * 10))
        if calculated_hostility < 0: calculated_hostility = 0
        
        self.ai_hostility = calculated_hostility

        # Dynamic Adaptation Logic
        if self.ai_hostility < 20:
            status = "AI detects struggle. Easing difficulty."
            color = "#2ECC71"
            self.current_pipe_gap = self.base_pipe_gap
            self.current_pipe_speed = self.base_pipe_speed
            self.current_horizontal_gap = self.base_horizontal_gap
            
        elif self.ai_hostility < 50:
            status = "Player is doing well. Increasing pressure."
            color = "#F1C40F"
            self.current_pipe_gap = max(150, self.base_pipe_gap - (self.score * 3))
            self.current_pipe_speed = min(5.0, self.base_pipe_speed + (self.score * 0.15))
            # 🔥 Reduces horizontal distance as score goes up!
            self.current_horizontal_gap = max(260, self.base_horizontal_gap - (self.score * 8)) 
            
        elif self.ai_hostility < 80:
            status = "AI actively countering player rhythm."
            color = "#E67E22"
            self.current_pipe_gap = 130
            self.current_pipe_speed = 5.5
            self.current_horizontal_gap = 220 # Getting close!
            
        else:
            status = "MAXIMUM AI OVERDRIVE!"
            color = "#E74C3C"
            self.current_pipe_gap = 100  # Vertically Tight!
            self.current_pipe_speed = 6.5 # Extremely Fast!
            self.current_horizontal_gap = 180 # Horizontally Tight!

        # Update UI Telemetry
        self.hostility_bar.set(self.ai_hostility / 100)
        self.ai_status_lbl.configure(text=status, text_color=color)
        self.speed_lbl.configure(text=f"Pipe Speed: {round(self.current_pipe_speed, 1)} px/frame")
        self.gap_lbl.configure(text=f"Vert. Gap: {self.current_pipe_gap} px")
        self.h_gap_lbl.configure(text=f"Horiz. Distance: {int(self.current_horizontal_gap)} px")

    # ==========================================
    #          GAME LOOP & PHYSICS
    # ==========================================
    def jump(self, event=None):
        if not self.game_active:
            self.start_game()
        self.velocity = self.jump_strength

    def start_game(self):
        self.game_active = True
        self.bird_y = self.game_height // 2
        self.velocity = 0
        self.pipes = []
        self.score = 0
        
        # Reset Base Logic
        self.current_pipe_speed = self.base_pipe_speed
        self.current_pipe_gap = self.base_pipe_gap
        self.current_horizontal_gap = self.base_horizontal_gap
        self.ai_hostility = 0
        
        self.score_lbl.configure(text="Score: 0")
        self.adjust_difficulty_real_time()
        
        self.spawn_pipe()
        self.game_loop()

    def spawn_pipe(self):
        if not self.game_active: return
        
        # Determine pipe height based on current AI gap setting
        min_pipe_height = 50
        max_pipe_height = self.game_height - self.current_pipe_gap - 50
        top_height = random.randint(min_pipe_height, int(max_pipe_height))
        
        self.pipes.append({
            'x': self.game_width,
            'top_height': top_height,
            'bottom_y': top_height + self.current_pipe_gap,
            'passed': False
        })
        
        # 🔥 PHYSICS FIX: Calculate exact milliseconds needed to travel the desired horizontal gap
        frames_needed = self.current_horizontal_gap / max(1.0, self.current_pipe_speed)
        spawn_timer = int(frames_needed * 20) # 20ms per frame
        
        self.pipe_spawn_id = self.parent.after(spawn_timer, self.spawn_pipe)

    def game_loop(self):
        if not self.game_active: return

        # Apply Gravity
        self.velocity += self.gravity
        self.bird_y += self.velocity

        # Move Pipes
        for pipe in self.pipes:
            pipe['x'] -= self.current_pipe_speed
            
            # Scoring
            if pipe['x'] + 60 < self.bird_x and not pipe['passed']:
                pipe['passed'] = True
                self.score += 1
                self.score_lbl.configure(text=f"Score: {self.score}")
                # AI Adapts the moment you score!
                self.adjust_difficulty_real_time()

        # Remove off-screen pipes
        self.pipes = [p for p in self.pipes if p['x'] > -60]

        # Check Collisions
        if self.check_collisions():
            self.game_over()
            return

        self.render_frame()
        self.game_loop_id = self.parent.after(20, self.game_loop) # ~50 FPS

    def check_collisions(self):
        # Floor/Ceiling collision
        if self.bird_y >= self.game_height or self.bird_y <= 0:
            return True
            
        # Pipe collision
        bird_radius = 12
        for pipe in self.pipes:
            if pipe['x'] < self.bird_x + bird_radius and pipe['x'] + 60 > self.bird_x - bird_radius:
                if self.bird_y - bird_radius < pipe['top_height'] or self.bird_y + bird_radius > pipe['bottom_y']:
                    return True
        return False

    def game_over(self):
        self.game_active = False
        self.consecutive_deaths += 1
        
        # Save telemetry
        self.stats["games_played"] += 1
        self.stats["total_crashes"] += 1
        if self.score > self.stats.get("highest_score", 0):
            self.stats["highest_score"] = self.score
        if self.ai_hostility > self.stats.get("max_hostility", 0):
            self.stats["max_hostility"] = self.ai_hostility
        self.save_stats()
        
        if self.game_loop_id: self.parent.after_cancel(self.game_loop_id)
        if self.pipe_spawn_id: self.parent.after_cancel(self.pipe_spawn_id)
        
        self.canvas.create_text(self.game_width//2, self.game_height//2 - 20, 
                                text="CRASH!", font=("Segoe UI", 40, "bold"), fill="#E74C3C")
        self.canvas.create_text(self.game_width//2, self.game_height//2 + 30, 
                                text="Click or Press SPACE to Restart", font=("Segoe UI", 16), fill="white")
                                
        self.ai_status_lbl.configure(text="Match ended. AI re-evaluating player baseline.", text_color="gray")

    def exit_game(self):
        self.game_active = False
        if self.game_loop_id: self.parent.after_cancel(self.game_loop_id)
        if self.pipe_spawn_id: self.parent.after_cancel(self.pipe_spawn_id)
        
        # Unbind spacebar so it doesn't interfere with other menus
        self.parent.winfo_toplevel().unbind("<space>")
        self.return_callback()