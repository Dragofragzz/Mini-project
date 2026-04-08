import customtkinter as ctk
import tkinter as tk
import json
import os
import hashlib
import random
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import math
from PIL import Image

# --- Sub-Game Imports ---
from checkers_ui import CheckersApp 
from flappy_bird import FlappyBirdApp
from nira_ui import NiraApp
from plane_vs_drone import PlaneVsDroneApp

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")
ctk.set_widget_scaling(0.85)
ctk.set_window_scaling(0.85)

USER_DB = "users.json"

# Premium UI Constants
BG_COLOR = "#0A0F1D"
CARD_COLOR = "#141A29"
BORDER_COLOR = "#1F2940"
TEXT_COLOR = "#E6EDF3"
MUTED_TEXT = "#8B949E"

ACCENT_CYAN = "#00F0FF"
ACCENT_GREEN = "#2EA043"
ACCENT_RED = "#F85149"
ACCENT_PURPLE = "#8A2BE2"
ACCENT_ORANGE = "#F0883E"
ACCENT_YELLOW = "#F1C40F"

class MainAppHub(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Adaptive Game Learning AI Hub")
        
        self.attributes('-fullscreen', True)
        self.bind("<Escape>", lambda event: self.destroy())

        self.current_user = "Player" 
        self.ensure_database_exists()

        self.main_container = ctk.CTkFrame(self, fg_color=BG_COLOR)
        self.main_container.pack(fill="both", expand=True)

        self.exit_btn = ctk.CTkButton(
            self.main_container, text="✕ Exit", font=("Segoe UI", 14, "bold"), 
            fg_color="#21262D", hover_color="#F85149", text_color="#C9D1D9",
            corner_radius=8, width=80, height=35, command=self.destroy
        )

        self.splash_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.login_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.dashboard_frame = ctk.CTkFrame(self.main_container, fg_color="transparent") 
        self.profile_frame = ctk.CTkFrame(self.main_container, fg_color="transparent") 
        self.about_frame = ctk.CTkFrame(self.main_container, fg_color="transparent") 
        self.loading_frame = ctk.CTkFrame(self.main_container, fg_color="transparent") 
        self.game_container = ctk.CTkFrame(self.main_container, fg_color="transparent") 

        self.setup_splash_screen()
        self.setup_login_screen()
        self.setup_loading_screen()
        self.setup_about_screen() 

        self.show_frame(self.splash_frame)
        
        self.bind("<Return>", lambda e: self.show_frame(self.login_frame))

    def clear_main_container(self):
        for frame in (self.splash_frame, self.login_frame, self.dashboard_frame, self.profile_frame, self.about_frame, self.loading_frame, self.game_container):
            frame.pack_forget()

    def show_frame(self, frame_to_show):
        self.clear_main_container()
        frame_to_show.pack(fill="both", expand=True)
        self.exit_btn.lift()
        self.exit_btn.place(relx=0.98, rely=0.02, anchor="ne")

    def get_base_dir(self):
        return os.path.dirname(os.path.abspath(__file__))

    def load_icon(self, filename, width=60, height=60):
        path = os.path.join(self.get_base_dir(), "games", filename)
        if os.path.exists(path):
            img = Image.open(path)
            if not hasattr(self, 'icon_refs'): self.icon_refs = []
            ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(width, height))
            self.icon_refs.append(ctk_img)
            return ctk_img
        return None

    def load_bg(self, filename, width=1920, height=1080):
        path = os.path.join(self.get_base_dir(), "assets", filename)
        if os.path.exists(path):
            img = Image.open(path)
            return ctk.CTkImage(light_image=img, dark_image=img, size=(width, height))
        return None

    def ensure_database_exists(self):
        if not os.path.exists(USER_DB):
            with open(USER_DB, "w") as f: json.dump({}, f)

    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def handle_login(self):
        user = self.username_entry.get().strip()
        pwd = self.password_entry.get().strip()
        with open(USER_DB, "r") as f: users_db = json.load(f)

        if user in users_db and users_db[user]["password"] == self.hash_password(pwd):
            self.current_user = user
            self.setup_dashboard() 
            self.show_frame(self.dashboard_frame)
        else:
            self.auth_msg_label.configure(text="Invalid credentials!", text_color=ACCENT_RED)

    def handle_register(self):
        user = self.username_entry.get().strip()
        pwd = self.password_entry.get().strip()
        if not user or not pwd: return
        with open(USER_DB, "r") as f: users_db = json.load(f)
        
        if user in users_db:
            self.auth_msg_label.configure(text="User exists!", text_color=ACCENT_RED)
        else:
            users_db[user] = {"password": self.hash_password(pwd)}
            with open(USER_DB, "w") as f: json.dump(users_db, f, indent=4)
            self.auth_msg_label.configure(text="Registered! Please Login.", text_color=ACCENT_GREEN)

    # ==========================================
    # FLOATING PANEL ARCHITECTURE (GUARANTEED BACKGROUNDS)
    # ==========================================
    
    def setup_splash_screen(self):
        self.splash_canvas = tk.Canvas(self.splash_frame, bg=BG_COLOR, highlightthickness=0)
        self.splash_canvas.place(x=0, y=0, relwidth=1, relheight=1)
        
        # Neural network nodes for luxury effect
        self.nodes = []
        for _ in range(120):
            x = random.randint(0, 1920)
            y = random.randint(0, 1080)
            vx = random.uniform(-0.8, 0.8)
            vy = random.uniform(-0.8, 0.8)
            self.nodes.append([x, y, vx, vy])
            
        self.animate_splash()

        box = ctk.CTkFrame(self.splash_frame, fg_color=CARD_COLOR, corner_radius=20, border_width=1, border_color=BORDER_COLOR)
        box.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(box, text="⚡", font=("Segoe UI", 40)).pack(pady=(40, 0))
        ctk.CTkLabel(box, text="Adaptive Game Learning AI", font=("Segoe UI", 55, "bold"), text_color=TEXT_COLOR).pack(pady=(10, 5), padx=80)
        ctk.CTkLabel(box, text="Powered by Real-Time Heuristics & Deep Neural Networks", font=("Segoe UI", 18), text_color=MUTED_TEXT).pack(pady=(5, 40))
        
        self.enter_label = ctk.CTkLabel(box, text="[ PRESS ENTER TO INITIALIZE ]", font=("Consolas", 20, "bold"), text_color=ACCENT_CYAN)
        self.enter_label.pack(pady=(0, 40))
        self.blink_text()

    def animate_splash(self):
        try:
            if self.splash_frame.winfo_ismapped():
                width = self.splash_frame.winfo_width()
                height = self.splash_frame.winfo_height()
                
                if width > 1 and height > 1:
                    self.splash_canvas.delete("all")
                    for node in self.nodes:
                        node[0] += node[2]
                        node[1] += node[3]
                        if node[0] < 0 or node[0] > width: node[2] *= -1
                        if node[1] < 0 or node[1] > height: node[3] *= -1
                        self.splash_canvas.create_oval(node[0]-2, node[1]-2, node[0]+2, node[1]+2, fill="#121826", outline="")

                    for i in range(len(self.nodes)):
                        n1 = self.nodes[i]
                        for j in range(i+1, len(self.nodes)):
                            n2 = self.nodes[j]
                            dist = math.hypot(n1[0] - n2[0], n1[1] - n2[1])
                            if dist < 120:
                                intensity = int(180 * (1 - dist/120))
                                # Cyan matrix glow effect
                                color = f"#{int(intensity*0.1):02x}{int(intensity*0.8):02x}{int(intensity*0.9):02x}"
                                self.splash_canvas.create_line(n1[0], n1[1], n2[0], n2[1], fill=color, width=1)
            self.after(25, self.animate_splash)
        except tk.TclError:
            pass 

    def blink_text(self):
        current_text = self.enter_label.cget("text")
        next_text = "" if current_text == "[ PRESS ENTER TO INITIALIZE ]" else "[ PRESS ENTER TO INITIALIZE ]"
        self.enter_label.configure(text=next_text)
        self.after(700, self.blink_text)

    def setup_login_screen(self):
        self.unbind("<Return>")
        bg_img = self.load_bg("login_bg.jpg")
        
        master_container = self.login_frame
        if bg_img:
            bg_label = ctk.CTkLabel(self.login_frame, text="", image=bg_img)
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
            master_container = bg_label

        # --- LOGIN BOX (Left Side) ---
        box = ctk.CTkFrame(master_container, width=400, height=420, fg_color="transparent", corner_radius=20, border_width=2, border_color=ACCENT_CYAN)
        box.place(relx=0.18, rely=0.45, anchor="center")
        box.pack_propagate(False)
        
        ctk.CTkLabel(box, text="Pilot Authentication", font=("Segoe UI", 28, "bold"), text_color=TEXT_COLOR).pack(pady=(40, 35))
        
        self.username_entry = ctk.CTkEntry(box, placeholder_text="Pilot Designation (Username)", placeholder_text_color=MUTED_TEXT, width=320, height=50,
                                           fg_color="#0D1117", border_color=BORDER_COLOR, corner_radius=8, font=("Segoe UI", 15))
        self.username_entry.pack(pady=10)
        
        self.password_entry = ctk.CTkEntry(box, placeholder_text="Access Code (Password)", placeholder_text_color=MUTED_TEXT, show="*", width=320, height=50,
                                           fg_color="#0D1117", border_color=BORDER_COLOR, corner_radius=8, font=("Segoe UI", 15))
        self.password_entry.pack(pady=10)
        
        btn_f = ctk.CTkFrame(box, fg_color="transparent")
        btn_f.pack(pady=25)
        
        ctk.CTkButton(btn_f, text="Initialize Link", width=150, height=45, font=("Segoe UI", 15, "bold"), 
                      corner_radius=8, fg_color=ACCENT_CYAN, text_color="#0A0F1D", hover_color="#00C0CC",
                      command=self.handle_login).pack(side="left", padx=5)
                      
        ctk.CTkButton(btn_f, text="Register", width=150, height=45, font=("Segoe UI", 15, "bold"),
                      corner_radius=8, fg_color="#21262D", border_color=BORDER_COLOR, border_width=1, 
                      hover_color="#30363D", text_color=TEXT_COLOR, command=self.handle_register).pack(side="left", padx=5)
                      
        self.auth_msg_label = ctk.CTkLabel(box, text="", font=("Segoe UI", 14))
        self.auth_msg_label.pack()

        # --- INFO CARD (Bottom Right) ---
        info_box = ctk.CTkFrame(master_container, width=420, height=230, fg_color="transparent", corner_radius=15, border_width=1, border_color=BORDER_COLOR)
        info_box.place(relx=0.78, rely=0.78, anchor="center")
        info_box.pack_propagate(False)

        ctk.CTkLabel(info_box, text="ABOUT THE ADAPTIVE AI PROGRAM", font=("Consolas", 13, "bold"), 
                     text_color=TEXT_COLOR).pack(anchor="w", padx=25, pady=(25, 10))
        
        about_text = (
            "Become an elite pilot in the Adaptive Game Learning AI system. "
            "Train against neural networks that learn your exact behavioral patterns. "
            "Each match triggers a deep Experience Replay loop, updating AI weights "
            "to exploit your spatial biases and movement habits. "
            "Registration grants access to all four adaptive simulation environments."
        )
        ctk.CTkLabel(info_box, text=about_text, font=("Segoe UI", 13), text_color=MUTED_TEXT, 
                     wraplength=370, justify="left").pack(anchor="w", padx=25, pady=(0, 20))

    def create_game_card(self, parent, title, desc, icon_name, color, command, row, col, about=""):
        card = ctk.CTkFrame(parent, fg_color="transparent", bg_color="transparent", corner_radius=15, border_width=1, border_color=BORDER_COLOR)
        card.grid(row=row, column=col, sticky="ew", padx=20, pady=12)
        
        img = self.load_icon(icon_name, width=50, height=50)
        btn = ctk.CTkButton(card, text="▶" if not img else "", image=img, width=80, height=80, font=("Segoe UI", 24, "bold"),
                            fg_color=color, hover_color=color, corner_radius=12, command=command)
        btn.pack(side="left", padx=15, pady=15)
        
        text_f = ctk.CTkFrame(card, fg_color="transparent")
        text_f.pack(side="left", fill="both", expand=True, padx=(0, 20), pady=15)
        
        ctk.CTkLabel(text_f, text=title, font=("Segoe UI", 20, "bold"), text_color=TEXT_COLOR).pack(anchor="w")
        ctk.CTkLabel(text_f, text=desc, font=("Segoe UI", 13), text_color=MUTED_TEXT, wraplength=280, justify="left").pack(anchor="w", pady=(2, 0))
        
        if about:
            info_btn = ctk.CTkLabel(card, text="ⓘ", font=("Segoe UI", 20), text_color=ACCENT_CYAN, cursor="hand2")
            info_btn.pack(side="right", anchor="se", padx=15, pady=15)
            
            tooltip = ctk.CTkFrame(self, fg_color=CARD_COLOR, corner_radius=10, border_width=1, border_color=ACCENT_CYAN)
            ctk.CTkLabel(tooltip, text=about, font=("Segoe UI", 12), text_color=TEXT_COLOR, wraplength=300, justify="left").pack(padx=15, pady=12)
            
            def show_tip(e):
                x = e.x_root - self.winfo_rootx() + 15
                y = e.y_root - self.winfo_rooty() - 10
                if x + 330 > self.winfo_width(): x = self.winfo_width() - 340
                if y + 80 > self.winfo_height(): y = y - 80
                tooltip.place(x=x, y=y)
                tooltip.lift()
            
            def hide_tip(e):
                tooltip.place_forget()
            
            info_btn.bind("<Enter>", show_tip)
            info_btn.bind("<Leave>", hide_tip)
        
        return card

    def setup_dashboard(self):
        for widget in self.dashboard_frame.winfo_children(): widget.destroy()

        master_container = self.dashboard_frame
        bg_img = self.load_bg("dash_bg.jpg")
        if bg_img:
            bg_label = ctk.CTkLabel(self.dashboard_frame, text="", image=bg_img)
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
            master_container = bg_label

        box = ctk.CTkFrame(master_container, fg_color="transparent")
        box.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.9, relheight=0.9)
        box.grid_columnconfigure((0, 1), weight=1)

        # Header Banner
        header = ctk.CTkFrame(box, fg_color="transparent", bg_color="transparent", corner_radius=15, border_width=1, border_color=BORDER_COLOR)
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=20, pady=20)
        
        ctk.CTkLabel(header, text="🎮 Adaptive AI Hub", font=("Segoe UI", 28, "bold"), text_color=TEXT_COLOR).pack(side="left", padx=30, pady=25)
        
        ctk.CTkButton(header, text="Log Out", width=100, height=35, fg_color="#F85149", hover_color="#C93C37", text_color="#FFF", corner_radius=8,
                      command=lambda: self.show_frame(self.login_frame)).pack(side="right", padx=30)
        ctk.CTkButton(header, text="👤 Profile", width=100, height=35, fg_color="#21262D", hover_color="#30363D", text_color=TEXT_COLOR, corner_radius=8,
                      command=self.setup_profile_screen).pack(side="right", padx=10)
        ctk.CTkButton(header, text="ℹ️ About", width=100, height=35, fg_color="#21262D", hover_color="#30363D", text_color=TEXT_COLOR, corner_radius=8,
                      command=lambda: self.show_frame(self.about_frame)).pack(side="right", padx=10)

        # Welcome Text
        ctk.CTkLabel(box, text=f"Welcome back, {self.current_user}", font=("Segoe UI", 24, "bold"), text_color=ACCENT_CYAN, bg_color="transparent").grid(row=1, column=0, columnspan=2, pady=(10, 5))
        ctk.CTkLabel(box, text="Your AI models are active and eager to challenge you.", font=("Segoe UI", 15), text_color=MUTED_TEXT, bg_color="transparent").grid(row=2, column=0, columnspan=2, pady=(0, 20))

        # Real Time section
        ctk.CTkLabel(box, text="⚡ Mid-Game Adaptation", font=("Segoe UI", 20, "bold"), text_color=ACCENT_YELLOW, bg_color="transparent").grid(row=3, column=0, columnspan=2, sticky="w", padx=20, pady=(20, 5))
        ctk.CTkLabel(box, text="Real-Time modifications of engine variables like speed and gap sizes based on live pilot telemetry.", font=("Segoe UI", 14), text_color=MUTED_TEXT, bg_color="transparent").grid(row=4, column=0, columnspan=2, sticky="w", padx=20, pady=(0, 10))

        self.create_game_card(box, "Adaptive Flappy Bird", "Survive as long as possible while the gravity and pipe frequencies adapt.", "flappy-bird.png", ACCENT_ORANGE, self.launch_flappy, 5, 0,
                              about="🦅 Uses real-time heuristic AI that adjusts pipe speed, gap size, and spawn rate based on your score. AI hostility increases as you survive longer.")
        self.create_game_card(box, "Plane vs Drone", "Dodge enemy interceptors as threat levels dynamically scale with your score.", "plane vs drone.jpg", ACCENT_GREEN, self.launch_plane, 5, 1,
                              about="✈️ Scales enemy speed, spawn rate, and tank drone deployment in real-time. Higher scores unlock tank enemies that shoot back at you.")

        # Post Game section
        ctk.CTkLabel(box, text="🧠 Post-Game Adaptation", font=("Segoe UI", 20, "bold"), text_color=ACCENT_PURPLE, bg_color="transparent").grid(row=6, column=0, columnspan=2, sticky="w", padx=20, pady=(30, 5))
        ctk.CTkLabel(box, text="Experience Replay loop (PyTorch DQNs) analyzes match history to exploit your behavioral weaknesses.", font=("Segoe UI", 14), text_color=MUTED_TEXT, bg_color="transparent").grid(row=7, column=0, columnspan=2, sticky="w", padx=20, pady=(0, 10))

        self.create_game_card(box, "Adaptive Checkers", "Play against a Deep Q-Network that learns spatial tactics from every move.", "checkers.jpg", ACCENT_PURPLE, self.launch_checkers, 8, 0,
                              about="♟ Uses a PyTorch DQN with Minimax lookahead. Tracks your left/right flank tendencies and runs 300 epochs of Experience Replay after each match.")
        self.create_game_card(box, "Adaptive Nira (നിര)", "Advanced Minimax + DQN logic designed to counter your exact placement strategy.", "nira.png", ACCENT_CYAN, self.launch_nira, 8, 1,
                              about="⭐ Uses a heuristic Minimax engine with center-control weighting. Profiles whether you prefer center or edge positions and adjusts its defensive strategy.")

    def setup_about_screen(self):
        master_container = self.about_frame
        bg_img = self.load_bg("dash_bg.jpg")
        if bg_img:
            bg_label = ctk.CTkLabel(self.about_frame, text="", image=bg_img)
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
            master_container = bg_label

        box = ctk.CTkFrame(master_container, fg_color="transparent", corner_radius=20, border_width=1, border_color=BORDER_COLOR)
        box.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.85, relheight=0.85)

        header = ctk.CTkFrame(box, fg_color="transparent")
        header.pack(fill="x", padx=40, pady=(40, 20))
        ctk.CTkLabel(header, text="ℹ️ System Overview", font=("Segoe UI", 32, "bold"), text_color=TEXT_COLOR).pack(side="left")
        ctk.CTkButton(header, text="⬅ Back to Hub", width=120, height=35, fg_color="#21262D", hover_color="#30363D", corner_radius=8,
                      command=lambda: self.show_frame(self.dashboard_frame)).pack(side="right")

        content = ctk.CTkFrame(box, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=40, pady=(0, 40))

        intro_text = (
            "Adaptive Game Learning AI is an advanced architecture designed to demonstrate "
            "the spectrum of artificial intelligence in interactive environments. The system dynamically monitors "
            "pilot telemetry and adjusts its computational strategies to counter human behavior."
        )
        ctk.CTkLabel(content, text=intro_text, font=("Segoe UI", 16), wraplength=900, justify="left", text_color=TEXT_COLOR).pack(pady=30, padx=20)

        mid_card = ctk.CTkFrame(content, fg_color=BG_COLOR, corner_radius=12, border_width=1, border_color=BORDER_COLOR)
        mid_card.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(mid_card, text="⚡ Mid-Game Adaptation (Real-Time Heuristics)", font=("Segoe UI", 20, "bold"), text_color=ACCENT_YELLOW).pack(anchor="w", padx=25, pady=(20, 5))
        ctk.CTkLabel(mid_card, text="These simulations monitor live telemetry (score vs. survival rate) to dynamically alter physics variables like speed, gap size, and spawn rates mid-flight.", font=("Segoe UI", 15), text_color=MUTED_TEXT, wraplength=850, justify="left").pack(anchor="w", padx=25, pady=(0, 20))

        post_card = ctk.CTkFrame(content, fg_color=BG_COLOR, corner_radius=12, border_width=1, border_color=BORDER_COLOR)
        post_card.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(post_card, text="🧠 Post-Game Adaptation (Deep Q-Networks)", font=("Segoe UI", 20, "bold"), text_color=ACCENT_CYAN).pack(anchor="w", padx=25, pady=(20, 5))
        ctk.CTkLabel(post_card, text="Powered by PyTorch, these modules utilize Dual-Network DQNs and Minimax lookahead. After every match, the AI triggers a massive Experience Replay loop (300 epochs) to update its neural weights.", font=("Segoe UI", 15), text_color=MUTED_TEXT, wraplength=850, justify="left").pack(anchor="w", padx=25, pady=(0, 20))

    def create_stat_card(self, parent, title, primary_stat, primary_lbl, sec_stat, sec_lbl, insight, insight_color, row, col, click_cmd=None):
        card = ctk.CTkFrame(parent, fg_color=CARD_COLOR, corner_radius=15, border_width=1, border_color=BORDER_COLOR)
        card.grid(row=row, column=col, sticky="nsew", padx=15, pady=15)
        
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.9, relheight=0.9)
        
        ctk.CTkLabel(inner, text=title, font=("Segoe UI", 22, "bold"), text_color=TEXT_COLOR).pack(pady=(0, 20))
        
        stats_f = ctk.CTkFrame(inner, fg_color="transparent")
        stats_f.pack(fill="x", pady=10)
        stats_f.columnconfigure((0,1), weight=1)
        
        v1 = ctk.CTkFrame(stats_f, fg_color="transparent")
        v1.grid(row=0, column=0, padx=10)
        ctk.CTkLabel(v1, text=str(primary_stat), font=("Segoe UI", 32, "bold"), text_color=ACCENT_CYAN).pack()
        ctk.CTkLabel(v1, text=primary_lbl, font=("Segoe UI", 12), text_color=MUTED_TEXT).pack()
        
        v2 = ctk.CTkFrame(stats_f, fg_color="transparent")
        v2.grid(row=0, column=1, padx=10)
        ctk.CTkLabel(v2, text=str(sec_stat), font=("Segoe UI", 32, "bold"), text_color=ACCENT_PURPLE).pack()
        ctk.CTkLabel(v2, text=sec_lbl, font=("Segoe UI", 12), text_color=MUTED_TEXT).pack()
        
        ctk.CTkLabel(inner, text="Behavioral Insight:", font=("Segoe UI", 13, "bold"), text_color=MUTED_TEXT).pack(pady=(20, 0))
        ctk.CTkFrame(inner, fg_color=insight_color, height=2, width=40).pack(pady=5)
        ctk.CTkLabel(inner, text=insight, font=("Segoe UI", 15, "italic"), text_color=insight_color).pack(pady=2)
        
        if click_cmd:
            ctk.CTkLabel(inner, text="▸ Click for Deep Analysis", font=("Consolas", 11), text_color=ACCENT_CYAN).pack(pady=(8, 0))
            # Make the whole card clickable
            def bind_click(widget, cmd):
                widget.bind("<Button-1>", lambda e: cmd())
                for child in widget.winfo_children():
                    bind_click(child, cmd)
            bind_click(card, click_cmd)

    def setup_profile_screen(self):
        for widget in self.profile_frame.winfo_children(): widget.destroy()
        
        master_container = self.profile_frame
        bg_img = self.load_bg("dash_bg.jpg")
        if bg_img:
            bg_label = ctk.CTkLabel(self.profile_frame, text="", image=bg_img)
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
            master_container = bg_label

        box = ctk.CTkFrame(master_container, fg_color="transparent")
        box.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.9, relheight=0.9)

        header = ctk.CTkFrame(box, fg_color=CARD_COLOR, corner_radius=15, border_width=1, border_color=BORDER_COLOR)
        header.pack(fill="x", padx=20, pady=20)
        ctk.CTkLabel(header, text="👤 Pilot Analytics & Deep Insights", font=("Segoe UI", 28, "bold"), text_color=TEXT_COLOR).pack(side="left", padx=30, pady=25)
        ctk.CTkButton(header, text="⬅ Back to Hub", width=120, height=35, fg_color="#21262D", hover_color="#30363D", corner_radius=8, 
                      command=lambda: self.show_frame(self.dashboard_frame)).pack(side="right", padx=30)

        content = ctk.CTkFrame(box, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=5, pady=5)
        content.grid_columnconfigure((0, 1), weight=1)
        content.grid_rowconfigure((0, 1), weight=1)

        def get_stats(filename):
            path = f"ai_models/{self.current_user}_{filename}"
            if os.path.exists(path):
                with open(path, "r") as f: return json.load(f)
            return {"games_played": 0, "player_wins": 0, "player_win_rate": 0.0, "total_epochs": 0}

        def get_arcade_stats(filename):
            path = f"ai_models/{self.current_user}_{filename}"
            if os.path.exists(path):
                with open(path, "r") as f: return json.load(f)
            return {"games_played": 0, "highest_score": 0, "max_hostility": 0, "max_threat_level": 1, "total_crashes": 0, "total_deaths": 0}

        chk_stats = get_stats("ui_stats.json")
        nira_stats = get_stats("nira_ui_stats.json")
        flap_stats = get_arcade_stats("flappy_stats.json")
        drone_stats = get_arcade_stats("drone_stats.json")

        chk_insight = "Awaiting combat telemetry..."
        chk_color = MUTED_TEXT
        chk_prof_path = f"ai_models/{self.current_user}.json"
        if os.path.exists(chk_prof_path):
            try:
                with open(chk_prof_path, "r") as f:
                    c_data = json.load(f)
                    c_stats = c_data.get("stats", {})
                    left = c_stats.get("left_side_moves", 0)
                    right = c_stats.get("right_side_moves", 0)
                    if left > right * 1.2: 
                        chk_insight = "Favors Left Flank Offense"
                        chk_color = ACCENT_RED
                    elif right > left * 1.2: 
                        chk_insight = "Favors Right Flank Offense"
                        chk_color = ACCENT_RED
                    elif left > 0 or right > 0: 
                        chk_insight = "Balanced Spatial Control"
                        chk_color = ACCENT_GREEN
            except: pass

        self.create_stat_card(content, "♟ Adaptive Checkers", chk_stats['games_played'], "Matches Played", 
                              f"{chk_stats['player_win_rate']}%", "Win Rate", chk_insight, chk_color, 0, 0,
                              click_cmd=lambda: self.show_deep_analysis("checkers"))

        nira_insight = "Awaiting combat telemetry..."
        nira_color = MUTED_TEXT
        nira_prof_path = f"ai_models/{self.current_user}_nira_profile.json"
        if os.path.exists(nira_prof_path):
            try:
                with open(nira_prof_path, "r") as f:
                    n_data = json.load(f)
                    n_stats = n_data.get("stats", {})
                    center = n_stats.get("center_moves", 0)
                    edge = n_stats.get("edge_moves", 0)
                    if center > edge: 
                        nira_insight = "Prioritizes Center Control"
                        nira_color = ACCENT_GREEN
                    elif edge > center: 
                        nira_insight = "Favors Edge/Corner Tactics"
                        nira_color = ACCENT_YELLOW
                    elif center > 0 or edge > 0: 
                        nira_insight = "Unpredictable Placement"
                        nira_color = ACCENT_CYAN
            except: pass

        self.create_stat_card(content, "⭐ Adaptive Nira", nira_stats['games_played'], "Matches Played", 
                              f"{nira_stats['player_win_rate']}%", "Win Rate", nira_insight, nira_color, 0, 1,
                              click_cmd=lambda: self.show_deep_analysis("nira"))

        self.create_stat_card(content, "🦅 Adaptive Flappy Bird", flap_stats['total_crashes'], "Total Crashes", 
                              flap_stats['highest_score'], "Highest Score", f"Pushed engine hostility to {flap_stats['max_hostility']}%", ACCENT_ORANGE, 1, 0,
                              click_cmd=lambda: self.show_deep_analysis("flappy"))

        self.create_stat_card(content, "✈️ Plane vs Drone", drone_stats['games_played'], "Deployments", 
                              drone_stats['highest_score'], "Highest Score", f"Survived up to Threat Level {drone_stats['max_threat_level']}", ACCENT_RED, 1, 1,
                              click_cmd=lambda: self.show_deep_analysis("drone"))

        self.show_frame(self.profile_frame)

    def show_deep_analysis(self, game_type):
        """Shows a detailed analysis view with graphs for the selected game."""
        for widget in self.profile_frame.winfo_children(): widget.destroy()
        
        bg_img = self.load_bg("dash_bg.jpg")
        master_container = self.profile_frame
        if bg_img:
            bg_label = ctk.CTkLabel(self.profile_frame, text="", image=bg_img)
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
            master_container = bg_label

        box = ctk.CTkScrollableFrame(master_container, fg_color="transparent")
        box.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.9, relheight=0.9)

        # Back button
        header = ctk.CTkFrame(box, fg_color=CARD_COLOR, corner_radius=15, border_width=1, border_color=BORDER_COLOR)
        header.pack(fill="x", padx=20, pady=15)

        ctk.CTkButton(header, text="⬅ Back to Analytics", width=160, height=35, fg_color="#21262D", hover_color="#30363D", corner_radius=8,
                      command=self.setup_profile_screen).pack(side="right", padx=20, pady=15)

        if game_type == "checkers":
            self._analysis_checkers(header, box)
        elif game_type == "nira":
            self._analysis_nira(header, box)
        elif game_type == "flappy":
            self._analysis_flappy(header, box)
        elif game_type == "drone":
            self._analysis_drone(header, box)

    def _make_graph(self, parent, fig):
        """Embed a matplotlib figure into a CTk frame."""
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
        return canvas

    def _analysis_checkers(self, header, box):
        ctk.CTkLabel(header, text="♟ Adaptive Checkers — Deep Analysis", font=("Segoe UI", 26, "bold"), text_color=TEXT_COLOR).pack(side="left", padx=25, pady=15)

        stats = {"games_played": 0, "player_wins": 0, "player_win_rate": 0.0, "total_epochs": 0}
        path = f"ai_models/{self.current_user}_ui_stats.json"
        if os.path.exists(path):
            with open(path, "r") as f: stats = json.load(f)

        prof_data = {"left_side_moves": 0, "right_side_moves": 0}
        prof_path = f"ai_models/{self.current_user}.json"
        if os.path.exists(prof_path):
            try:
                with open(prof_path, "r") as f: 
                    prof_data = json.load(f).get("stats", prof_data)
            except: pass

        content = ctk.CTkFrame(box, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=10)
        content.columnconfigure((0, 1), weight=1)

        # Stats panel
        stats_card = ctk.CTkFrame(content, fg_color=CARD_COLOR, corner_radius=12, border_width=1, border_color=BORDER_COLOR)
        stats_card.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        ctk.CTkLabel(stats_card, text="Performance Metrics", font=("Segoe UI", 20, "bold"), text_color=TEXT_COLOR).pack(pady=(20, 15))
        
        metrics = [
            ("Games Played", str(stats['games_played']), ACCENT_CYAN),
            ("Player Wins", str(stats['player_wins']), ACCENT_GREEN),
            ("Win Rate", f"{stats['player_win_rate']}%", ACCENT_YELLOW),
            ("Total Training Epochs", str(stats['total_epochs']), ACCENT_PURPLE),
            ("AI Losses", str(stats['games_played'] - stats['player_wins']), ACCENT_RED),
            ("Left Flank Moves", str(prof_data.get('left_side_moves', 0)), ACCENT_ORANGE),
            ("Right Flank Moves", str(prof_data.get('right_side_moves', 0)), ACCENT_ORANGE),
        ]
        for label, value, color in metrics:
            row_f = ctk.CTkFrame(stats_card, fg_color="transparent")
            row_f.pack(fill="x", padx=25, pady=4)
            ctk.CTkLabel(row_f, text=label, font=("Segoe UI", 14), text_color=MUTED_TEXT).pack(side="left")
            ctk.CTkLabel(row_f, text=value, font=("Segoe UI", 16, "bold"), text_color=color).pack(side="right")
        
        ctk.CTkFrame(stats_card, height=1).pack()  # spacer

        # Graph panel
        graph_card = ctk.CTkFrame(content, fg_color=CARD_COLOR, corner_radius=12, border_width=1, border_color=BORDER_COLOR)
        graph_card.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        ctk.CTkLabel(graph_card, text="Spatial Bias Analysis", font=("Segoe UI", 20, "bold"), text_color=TEXT_COLOR).pack(pady=(20, 10))

        left = prof_data.get('left_side_moves', 0)
        right = prof_data.get('right_side_moves', 0)
        wins = stats['player_wins']
        losses = stats['games_played'] - wins

        fig = plt.Figure(figsize=(5, 4), dpi=100, facecolor='#141A29')
        
        ax1 = fig.add_subplot(211)
        ax1.set_facecolor('#141A29')
        bars = ax1.bar(['Left Flank', 'Right Flank'], [left, right], color=[ACCENT_RED, ACCENT_CYAN], width=0.5)
        ax1.set_title('Board Position Preference', color='white', fontweight='bold', fontsize=12)
        ax1.tick_params(colors='white')
        for spine in ax1.spines.values(): spine.set_visible(False)
        for b in bars:
            h = b.get_height()
            ax1.annotate(str(int(h)), xy=(b.get_x() + b.get_width()/2, h), ha='center', va='bottom', color='white', fontweight='bold')

        ax2 = fig.add_subplot(212)
        ax2.set_facecolor('#141A29')
        if wins + losses > 0:
            ax2.pie([wins, losses], labels=['Wins', 'Losses'], colors=[ACCENT_GREEN, ACCENT_RED], autopct='%1.0f%%', textprops={'color': 'white', 'fontweight': 'bold'})
        else:
            ax2.text(0.5, 0.5, 'No data yet', ha='center', va='center', color='gray', fontsize=14)
        ax2.set_title('Win/Loss Distribution', color='white', fontweight='bold', fontsize=12)
        fig.tight_layout(pad=2.0)
        self._make_graph(graph_card, fig)

    def _analysis_nira(self, header, box):
        ctk.CTkLabel(header, text="⭐ Adaptive Nira — Deep Analysis", font=("Segoe UI", 26, "bold"), text_color=TEXT_COLOR).pack(side="left", padx=25, pady=15)

        stats = {"games_played": 0, "player_wins": 0, "player_win_rate": 0.0, "total_epochs": 0}
        path = f"ai_models/{self.current_user}_nira_ui_stats.json"
        if os.path.exists(path):
            with open(path, "r") as f: stats = json.load(f)

        prof_data = {"center_moves": 0, "edge_moves": 0}
        prof_path = f"ai_models/{self.current_user}_nira_profile.json"
        if os.path.exists(prof_path):
            try:
                with open(prof_path, "r") as f: 
                    prof_data = json.load(f).get("stats", prof_data)
            except: pass

        content = ctk.CTkFrame(box, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=10)
        content.columnconfigure((0, 1), weight=1)

        stats_card = ctk.CTkFrame(content, fg_color=CARD_COLOR, corner_radius=12, border_width=1, border_color=BORDER_COLOR)
        stats_card.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        ctk.CTkLabel(stats_card, text="Performance Metrics", font=("Segoe UI", 20, "bold"), text_color=TEXT_COLOR).pack(pady=(20, 15))
        
        center = prof_data.get('center_moves', 0)
        edge = prof_data.get('edge_moves', 0)
        wins = stats['player_wins']
        losses = stats['games_played'] - wins
        
        metrics = [
            ("Games Played", str(stats['games_played']), ACCENT_CYAN),
            ("Player Wins", str(wins), ACCENT_GREEN),
            ("Win Rate", f"{stats['player_win_rate']}%", ACCENT_YELLOW),
            ("Training Epochs", str(stats['total_epochs']), ACCENT_PURPLE),
            ("Center Moves", str(center), ACCENT_CYAN),
            ("Edge Moves", str(edge), ACCENT_ORANGE),
        ]
        for label, value, color in metrics:
            row_f = ctk.CTkFrame(stats_card, fg_color="transparent")
            row_f.pack(fill="x", padx=25, pady=4)
            ctk.CTkLabel(row_f, text=label, font=("Segoe UI", 14), text_color=MUTED_TEXT).pack(side="left")
            ctk.CTkLabel(row_f, text=value, font=("Segoe UI", 16, "bold"), text_color=color).pack(side="right")

        # AI Insight
        insight_f = ctk.CTkFrame(stats_card, fg_color="transparent")
        insight_f.pack(fill="x", padx=25, pady=(15, 20))
        strategy = "Center-dominant" if center > edge else ("Edge-focused" if edge > center else "Balanced")
        ctk.CTkLabel(insight_f, text=f"AI Assessment: Player uses {strategy} strategy", font=("Segoe UI", 14, "italic"), text_color=ACCENT_GREEN).pack()

        graph_card = ctk.CTkFrame(content, fg_color=CARD_COLOR, corner_radius=12, border_width=1, border_color=BORDER_COLOR)
        graph_card.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        ctk.CTkLabel(graph_card, text="Spatial & Win Analysis", font=("Segoe UI", 20, "bold"), text_color=TEXT_COLOR).pack(pady=(20, 10))

        fig = plt.Figure(figsize=(5, 4), dpi=100, facecolor='#141A29')
        ax1 = fig.add_subplot(211)
        ax1.set_facecolor('#141A29')
        bars = ax1.bar(['Center', 'Edge'], [center, edge], color=[ACCENT_PURPLE, ACCENT_ORANGE], width=0.5)
        ax1.set_title('Position Preference', color='white', fontweight='bold', fontsize=12)
        ax1.tick_params(colors='white')
        for spine in ax1.spines.values(): spine.set_visible(False)
        for b in bars:
            h = b.get_height()
            ax1.annotate(str(int(h)), xy=(b.get_x() + b.get_width()/2, h), ha='center', va='bottom', color='white', fontweight='bold')

        ax2 = fig.add_subplot(212)
        ax2.set_facecolor('#141A29')
        if wins + losses > 0:
            ax2.pie([wins, losses], labels=['Wins', 'Losses'], colors=[ACCENT_GREEN, ACCENT_RED], autopct='%1.0f%%', textprops={'color': 'white', 'fontweight': 'bold'})
        else:
            ax2.text(0.5, 0.5, 'No data yet', ha='center', va='center', color='gray', fontsize=14)
        ax2.set_title('Win/Loss Ratio', color='white', fontweight='bold', fontsize=12)
        fig.tight_layout(pad=2.0)
        self._make_graph(graph_card, fig)

    def _analysis_flappy(self, header, box):
        ctk.CTkLabel(header, text="🦅 Flappy Bird — Deep Analysis", font=("Segoe UI", 26, "bold"), text_color=TEXT_COLOR).pack(side="left", padx=25, pady=15)

        stats = {"games_played": 0, "highest_score": 0, "max_hostility": 0, "total_crashes": 0}
        path = f"ai_models/{self.current_user}_flappy_stats.json"
        if os.path.exists(path):
            with open(path, "r") as f: stats = json.load(f)

        content = ctk.CTkFrame(box, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=10)
        content.columnconfigure((0, 1), weight=1)

        stats_card = ctk.CTkFrame(content, fg_color=CARD_COLOR, corner_radius=12, border_width=1, border_color=BORDER_COLOR)
        stats_card.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        ctk.CTkLabel(stats_card, text="Flight Telemetry", font=("Segoe UI", 20, "bold"), text_color=TEXT_COLOR).pack(pady=(20, 15))

        avg_score = round(stats['highest_score'] / max(1, stats['games_played']), 1)
        survival_rating = "Elite" if stats['highest_score'] > 20 else ("Veteran" if stats['highest_score'] > 10 else ("Rookie" if stats['highest_score'] > 5 else "Cadet"))
        
        metrics = [
            ("Total Flights", str(stats['games_played']), ACCENT_CYAN),
            ("Total Crashes", str(stats['total_crashes']), ACCENT_RED),
            ("Best Score", str(stats['highest_score']), ACCENT_GREEN),
            ("Max AI Hostility", f"{stats['max_hostility']}%", ACCENT_ORANGE),
            ("Avg Score/Flight", str(avg_score), ACCENT_YELLOW),
            ("Pilot Rank", survival_rating, ACCENT_PURPLE),
        ]
        for label, value, color in metrics:
            row_f = ctk.CTkFrame(stats_card, fg_color="transparent")
            row_f.pack(fill="x", padx=25, pady=4)
            ctk.CTkLabel(row_f, text=label, font=("Segoe UI", 14), text_color=MUTED_TEXT).pack(side="left")
            ctk.CTkLabel(row_f, text=value, font=("Segoe UI", 16, "bold"), text_color=color).pack(side="right")

        # AI adaptation explanation
        insight_f = ctk.CTkFrame(stats_card, fg_color="transparent")
        insight_f.pack(fill="x", padx=25, pady=(15, 20))
        if stats['max_hostility'] >= 80:
            insight = "⚠ AI reached MAXIMUM OVERDRIVE against you"
            ic = ACCENT_RED
        elif stats['max_hostility'] >= 50:
            insight = "⚡ AI actively countered your flight rhythm"
            ic = ACCENT_YELLOW
        else:
            insight = "📊 AI is still calibrating to your skill level"
            ic = ACCENT_GREEN
        ctk.CTkLabel(insight_f, text=insight, font=("Segoe UI", 14, "italic"), text_color=ic).pack()

        graph_card = ctk.CTkFrame(content, fg_color=CARD_COLOR, corner_radius=12, border_width=1, border_color=BORDER_COLOR)
        graph_card.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        ctk.CTkLabel(graph_card, text="AI Adaptation Graph", font=("Segoe UI", 20, "bold"), text_color=TEXT_COLOR).pack(pady=(20, 10))

        fig = plt.Figure(figsize=(5, 4), dpi=100, facecolor='#141A29')
        ax1 = fig.add_subplot(211)
        ax1.set_facecolor('#141A29')
        categories = ['Best Score', 'Crashes', 'Max Hostility']
        values = [stats['highest_score'], stats['total_crashes'], stats['max_hostility']]
        colors = [ACCENT_GREEN, ACCENT_RED, ACCENT_ORANGE]
        bars = ax1.barh(categories, values, color=colors, height=0.5)
        ax1.set_title('Performance Overview', color='white', fontweight='bold', fontsize=12)
        ax1.tick_params(colors='white')
        for spine in ax1.spines.values(): spine.set_visible(False)
        for b in bars:
            w = b.get_width()
            ax1.annotate(str(int(w)), xy=(w, b.get_y() + b.get_height()/2), ha='left', va='center', color='white', fontweight='bold', fontsize=10)

        ax2 = fig.add_subplot(212)
        ax2.set_facecolor('#141A29')
        # Simulated difficulty curve
        scores = list(range(0, max(5, stats['highest_score'] + 1)))
        hostility = [min(100, s * 5) for s in scores]
        ax2.fill_between(scores, hostility, alpha=0.3, color=ACCENT_RED)
        ax2.plot(scores, hostility, color=ACCENT_RED, linewidth=2)
        ax2.set_title('Hostility Curve (Score vs AI Aggression)', color='white', fontweight='bold', fontsize=10)
        ax2.set_xlabel('Score', color='gray')
        ax2.set_ylabel('Hostility %', color='gray')
        ax2.tick_params(colors='white')
        for spine in ax2.spines.values(): spine.set_visible(False)
        fig.tight_layout(pad=2.0)
        self._make_graph(graph_card, fig)

    def _analysis_drone(self, header, box):
        ctk.CTkLabel(header, text="✈️ Plane vs Drone — Deep Analysis", font=("Segoe UI", 26, "bold"), text_color=TEXT_COLOR).pack(side="left", padx=25, pady=15)

        stats = {"games_played": 0, "highest_score": 0, "max_threat_level": 1, "total_deaths": 0}
        path = f"ai_models/{self.current_user}_drone_stats.json"
        if os.path.exists(path):
            with open(path, "r") as f: stats = json.load(f)

        content = ctk.CTkFrame(box, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=10)
        content.columnconfigure((0, 1), weight=1)

        stats_card = ctk.CTkFrame(content, fg_color=CARD_COLOR, corner_radius=12, border_width=1, border_color=BORDER_COLOR)
        stats_card.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        ctk.CTkLabel(stats_card, text="Combat Telemetry", font=("Segoe UI", 20, "bold"), text_color=TEXT_COLOR).pack(pady=(20, 15))

        kill_estimate = stats['highest_score'] // 3
        combat_rating = "Ace Pilot" if stats['highest_score'] > 200 else ("Veteran" if stats['highest_score'] > 100 else ("Recruit" if stats['highest_score'] > 30 else "Cadet"))
        
        metrics = [
            ("Total Deployments", str(stats['games_played']), ACCENT_CYAN),
            ("Total KIAs", str(stats['total_deaths']), ACCENT_RED),
            ("Best Score", str(stats['highest_score']), ACCENT_GREEN),
            ("Peak Threat Level", str(stats['max_threat_level']), ACCENT_ORANGE),
            ("Est. Kills", str(kill_estimate), ACCENT_YELLOW),
            ("Combat Rating", combat_rating, ACCENT_PURPLE),
        ]
        for label, value, color in metrics:
            row_f = ctk.CTkFrame(stats_card, fg_color="transparent")
            row_f.pack(fill="x", padx=25, pady=4)
            ctk.CTkLabel(row_f, text=label, font=("Segoe UI", 14), text_color=MUTED_TEXT).pack(side="left")
            ctk.CTkLabel(row_f, text=value, font=("Segoe UI", 16, "bold"), text_color=color).pack(side="right")

        insight_f = ctk.CTkFrame(stats_card, fg_color="transparent")
        insight_f.pack(fill="x", padx=25, pady=(15, 20))
        if stats['max_threat_level'] >= 10:
            insight = "☠ Reached extreme threat levels — elite combat skills"
            ic = ACCENT_RED
        elif stats['max_threat_level'] >= 5:
            insight = "🔥 Strong endurance under escalating AI pressure"
            ic = ACCENT_ORANGE
        else:
            insight = "📊 AI is still profiling your combat patterns"
            ic = ACCENT_GREEN
        ctk.CTkLabel(insight_f, text=insight, font=("Segoe UI", 14, "italic"), text_color=ic).pack()

        graph_card = ctk.CTkFrame(content, fg_color=CARD_COLOR, corner_radius=12, border_width=1, border_color=BORDER_COLOR)
        graph_card.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        ctk.CTkLabel(graph_card, text="Threat Escalation Graph", font=("Segoe UI", 20, "bold"), text_color=TEXT_COLOR).pack(pady=(20, 10))

        fig = plt.Figure(figsize=(5, 4), dpi=100, facecolor='#141A29')
        ax1 = fig.add_subplot(211)
        ax1.set_facecolor('#141A29')
        cats = ['Score', 'Threat Lv', 'Deaths', 'Deploys']
        vals = [stats['highest_score'], stats['max_threat_level'], stats['total_deaths'], stats['games_played']]
        colors = [ACCENT_GREEN, ACCENT_ORANGE, ACCENT_RED, ACCENT_CYAN]
        bars = ax1.barh(cats, vals, color=colors, height=0.5)
        ax1.set_title('Combat Summary', color='white', fontweight='bold', fontsize=12)
        ax1.tick_params(colors='white')
        for spine in ax1.spines.values(): spine.set_visible(False)
        for b in bars:
            w = b.get_width()
            ax1.annotate(str(int(w)), xy=(w, b.get_y() + b.get_height()/2), ha='left', va='center', color='white', fontweight='bold', fontsize=10)

        ax2 = fig.add_subplot(212)
        ax2.set_facecolor('#141A29')
        # Threat level progression curve
        score_range = list(range(0, max(30, stats['highest_score'] + 1), 15))
        threat_levels = [max(1, (s // 15) + 1) for s in score_range]
        ax2.fill_between(score_range, threat_levels, alpha=0.3, color=ACCENT_ORANGE)
        ax2.plot(score_range, threat_levels, color=ACCENT_ORANGE, linewidth=2, marker='o', markersize=4)
        ax2.axhline(y=stats['max_threat_level'], color=ACCENT_RED, linestyle='--', linewidth=1, label=f"Peak: Lv.{stats['max_threat_level']}")
        ax2.legend(facecolor='#141A29', edgecolor='gray', labelcolor='white')
        ax2.set_title('Threat Escalation Curve', color='white', fontweight='bold', fontsize=10)
        ax2.set_xlabel('Score', color='gray')
        ax2.set_ylabel('Threat Level', color='gray')
        ax2.tick_params(colors='white')
        for spine in ax2.spines.values(): spine.set_visible(False)
        fig.tight_layout(pad=2.0)
        self._make_graph(graph_card, fig)

    def setup_loading_screen(self):
        loading_box = ctk.CTkFrame(self.loading_frame, fg_color=CARD_COLOR, corner_radius=20, border_width=1, border_color=BORDER_COLOR)
        loading_box.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.4, relheight=0.3)
        
        self.loading_text = ctk.CTkLabel(loading_box, text="COMPILING NEURAL WEIGHTS...", font=("Consolas", 18, "bold"), text_color=ACCENT_CYAN)
        self.loading_text.pack(pady=(50, 20))
        
        self.loading_bar = ctk.CTkProgressBar(loading_box, width=300, height=10, progress_color=ACCENT_CYAN, fg_color=BG_COLOR)
        self.loading_bar.pack()
        self.loading_bar.set(0)

    def launch_with_loading(self, app_class, return_mode):
        self.show_frame(self.loading_frame)
        self.loading_bar.set(0)
        
        def animate_progress(step=0):
            if step <= 100:
                self.loading_bar.set(step / 100.0)
                delay = 8 if step < 80 else 25 
                self.after(delay, lambda: animate_progress(step + 2))
            else:
                self.launch_game(app_class, return_mode)
                
        animate_progress()

    def launch_game(self, app_class, return_mode):
        for widget in self.game_container.winfo_children(): widget.destroy()
        self.show_frame(self.game_container)
        callback = lambda: self.show_frame(self.dashboard_frame)
        app_class(self.game_container, callback, self.current_user)

    def launch_checkers(self): self.launch_with_loading(CheckersApp, "postgame")
    def launch_nira(self): self.launch_with_loading(NiraApp, "postgame")
    def launch_flappy(self): self.launch_with_loading(FlappyBirdApp, "midway")
    def launch_plane(self): self.launch_with_loading(PlaneVsDroneApp, "midway")

if __name__ == "__main__":
    app = MainAppHub()
    app.mainloop()