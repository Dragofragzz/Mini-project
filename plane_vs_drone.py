import customtkinter as ctk
import tkinter as tk
import random
import json
import os
import math

# Premium Color Palette
BG_DARK = "#060A13"
BG_CARD = "#0D1422"
BORDER = "#1A2744"
NEON_CYAN = "#00F0FF"
NEON_GREEN = "#2ECC71"
NEON_RED = "#FF3B5C"
NEON_PURPLE = "#A855F7"
NEON_ORANGE = "#FF8C42"
NEON_YELLOW = "#FBBF24"
TEXT_DIM = "#5C6B8A"
TEXT_LIGHT = "#C9D1E0"

class PlaneVsDroneApp:
    def __init__(self, master_frame, exit_callback, username):
        self.master = master_frame
        self.exit_callback = exit_callback
        self.username = username
        
        self.game_frame = ctk.CTkFrame(self.master, fg_color="transparent")
        
        self.WIDTH = 650
        self.HEIGHT = 720
        
        self.ai_data_dir = "ai_models"
        if not os.path.exists(self.ai_data_dir): os.makedirs(self.ai_data_dir)
        self.stats_file = os.path.join(self.ai_data_dir, f"{self.username}_drone_stats.json")
        self.load_stats()
        
        self.setup_game_ui()
        self.start_game()

    def load_stats(self):
        if os.path.exists(self.stats_file):
            with open(self.stats_file, "r") as f:
                self.stats = json.load(f)
        else:
            self.stats = {
                "games_played": 0,
                "highest_score": 0,
                "max_threat_level": 1,
                "total_deaths": 0
            }

    def save_stats(self):
        with open(self.stats_file, "w") as f:
            json.dump(self.stats, f, indent=4)

    def setup_game_ui(self):
        self.game_frame.pack(expand=True, fill="both", padx=10, pady=10)
        
        # --- HEADER HUD ---
        top_frame = ctk.CTkFrame(self.game_frame, fg_color=BG_CARD, corner_radius=12, border_width=1, border_color=BORDER)
        top_frame.pack(fill="x", pady=(0, 8))
        
        ctk.CTkButton(top_frame, text="⬅ DISENGAGE", command=self.exit_game, 
                      fg_color="transparent", text_color=NEON_CYAN, hover_color="#0D1422", 
                      font=("Consolas", 12, "bold"), width=130, corner_radius=8).pack(side="left", padx=12, pady=12)
        
        # Health display
        health_box = ctk.CTkFrame(top_frame, fg_color="transparent")
        health_box.pack(side="left", padx=15)
        ctk.CTkLabel(health_box, text="HULL", font=("Consolas", 10, "bold"), text_color=TEXT_DIM).pack()
        self.health_label = ctk.CTkLabel(health_box, text="■ ■ ■ ■ ■", font=("Segoe UI", 18, "bold"), text_color=NEON_RED)
        self.health_label.pack()
        
        # Score display  
        score_box = ctk.CTkFrame(top_frame, fg_color="transparent")
        score_box.pack(side="left", expand=True)
        ctk.CTkLabel(score_box, text="COMBAT SCORE", font=("Consolas", 10, "bold"), text_color=TEXT_DIM).pack()
        self.score_label = ctk.CTkLabel(score_box, text="0", font=("Segoe UI Black", 32), text_color=NEON_CYAN)
        self.score_label.pack()

        # Level display
        level_box = ctk.CTkFrame(top_frame, fg_color="transparent")
        level_box.pack(side="right", padx=20)
        ctk.CTkLabel(level_box, text="THREAT LEVEL", font=("Consolas", 10, "bold"), text_color=TEXT_DIM).pack()
        self.level_label = ctk.CTkLabel(level_box, text="1", font=("Segoe UI Black", 28), text_color=NEON_YELLOW)
        self.level_label.pack()

        # --- MAIN LAYOUT ---
        main_layout = ctk.CTkFrame(self.game_frame, fg_color="transparent")
        main_layout.pack(fill="both", expand=True)

        # Game Canvas
        board_container = ctk.CTkFrame(main_layout, fg_color=BG_CARD, border_width=2, border_color=BORDER, corner_radius=12)
        board_container.pack(side="left", expand=True, pady=5)
        
        self.canvas = tk.Canvas(board_container, width=self.WIDTH, height=self.HEIGHT, bg=BG_DARK, highlightthickness=0)
        self.canvas.pack(padx=3, pady=3)

        # Telemetry Sidebar
        sidebar = ctk.CTkFrame(main_layout, width=320, corner_radius=12, fg_color=BG_CARD, border_width=1, border_color=BORDER)
        sidebar.pack(side="right", fill="y", padx=(10, 0), pady=5)
        sidebar.pack_propagate(False)

        # Sidebar Header
        ctk.CTkLabel(sidebar, text="🛰️ AI TELEMETRY", font=("Consolas", 20, "bold"), text_color=NEON_CYAN).pack(pady=(25, 5))
        ctk.CTkLabel(sidebar, text=f"Pilot: {self.username}", font=("Segoe UI", 14), text_color=TEXT_DIM).pack(pady=(0, 25))

        # Combat Parameters Card
        stats_box = ctk.CTkFrame(sidebar, fg_color=BG_DARK, corner_radius=10, border_width=1, border_color=BORDER)
        stats_box.pack(pady=10, padx=20, fill="x")
        
        ctk.CTkLabel(stats_box, text="AI COMBAT PARAMS", font=("Consolas", 13, "bold"), text_color=TEXT_LIGHT).pack(pady=(15, 10))
        
        self.speed_lbl = self._create_stat_row(stats_box, "VELOCITY", "3.5", NEON_CYAN)
        self.spawn_lbl = self._create_stat_row(stats_box, "SPAWN RATE", "56 frm", NEON_GREEN)
        self.tank_lbl = self._create_stat_row(stats_box, "TANK DEPLOY", "0%", NEON_PURPLE)
        
        # Hostility Section
        hostility_card = ctk.CTkFrame(sidebar, fg_color=BG_DARK, corner_radius=10, border_width=1, border_color=BORDER)
        hostility_card.pack(pady=15, padx=20, fill="x")
        
        ctk.CTkLabel(hostility_card, text="SYSTEM HOSTILITY", font=("Consolas", 13, "bold"), text_color=NEON_RED).pack(pady=(15, 10))
        self.hostility_bar = ctk.CTkProgressBar(hostility_card, width=220, height=14, progress_color=NEON_RED, fg_color="#1A0A10", corner_radius=7)
        self.hostility_bar.pack(pady=(0, 5))
        self.hostility_bar.set(0.1)
        self.hostility_pct = ctk.CTkLabel(hostility_card, text="10%", font=("Consolas", 14, "bold"), text_color=NEON_RED)
        self.hostility_pct.pack(pady=(0, 15))

        # Status
        self.ai_status_lbl = ctk.CTkLabel(sidebar, text="⚡ SCANNING PILOT...", font=("Consolas", 13, "italic"), text_color=TEXT_DIM)
        self.ai_status_lbl.pack(pady=15)

        # Session stats
        session_card = ctk.CTkFrame(sidebar, fg_color=BG_DARK, corner_radius=10, border_width=1, border_color=BORDER)
        session_card.pack(pady=10, padx=20, fill="x")
        ctk.CTkLabel(session_card, text="CAREER RECORD", font=("Consolas", 13, "bold"), text_color=TEXT_LIGHT).pack(pady=(15, 8))
        ctk.CTkLabel(session_card, text=f"Best Score: {self.stats.get('highest_score', 0)}", font=("Segoe UI", 13), text_color=NEON_YELLOW).pack(pady=2)
        ctk.CTkLabel(session_card, text=f"Peak Threat: Lv.{self.stats.get('max_threat_level', 1)}", font=("Segoe UI", 13), text_color=NEON_ORANGE).pack(pady=2)
        ctk.CTkLabel(session_card, text=f"Deployments: {self.stats.get('games_played', 0)}", font=("Segoe UI", 13), text_color=TEXT_DIM).pack(pady=(2, 15))

        # Key Bindings
        self.keys = {"Left": False, "Right": False}
        self.master.winfo_toplevel().bind("<KeyPress-Left>", lambda e: self.keys.update({"Left": True}))
        self.master.winfo_toplevel().bind("<KeyPress-Right>", lambda e: self.keys.update({"Right": True}))
        self.master.winfo_toplevel().bind("<KeyRelease-Left>", lambda e: self.keys.update({"Left": False}))
        self.master.winfo_toplevel().bind("<KeyRelease-Right>", lambda e: self.keys.update({"Right": False}))
        self.master.winfo_toplevel().bind("<Return>", self.restart_game)

    def _create_stat_row(self, parent, label, value, color):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=15, pady=4)
        ctk.CTkLabel(row, text=label, font=("Consolas", 11), text_color=TEXT_DIM).pack(side="left")
        val_lbl = ctk.CTkLabel(row, text=value, font=("Consolas", 13, "bold"), text_color=color)
        val_lbl.pack(side="right")
        return val_lbl

    def start_game(self):
        self.init_game_vars()
        self.game_loop()

    def restart_game(self, event=None):
        if not self.is_playing:
            self.init_game_vars()
            self.game_loop()

    def init_game_vars(self):
        self.is_playing = True
        self.score = 0
        self.health = 5
        self.level = 1
        self.plane_x = self.WIDTH // 2
        self.plane_y = self.HEIGHT - 80
        self.plane_speed = 8
        self.bullets = []
        self.drones = []
        self.enemy_bullets = []
        self.explosions = []
        self.stars = [{"x": random.randint(0, self.WIDTH), "y": random.randint(0, self.HEIGHT), 
                       "speed": random.uniform(0.5, 4), "size": random.randint(1, 3)} for _ in range(80)]
        self.frame_count = 0
        self.engine_glow = 0
        self.update_hud()
        self.canvas.configure(bg=BG_DARK)

    def update_hud(self):
        self.score_label.configure(text=f"{self.score}")
        hearts = "■ " * max(0, self.health) + "□ " * max(0, 5 - self.health)
        self.health_label.configure(text=hearts.strip())
        self.level_label.configure(text=f"{self.level}")
        
        # Threat level color coding
        if self.level < 3:
            self.level_label.configure(text_color=NEON_GREEN)
        elif self.level < 6:
            self.level_label.configure(text_color=NEON_YELLOW)
        else:
            self.level_label.configure(text_color=NEON_RED)

    def update_telemetry(self, speed, rate, tank_chance):
        self.speed_lbl.configure(text=f"{round(speed, 1)}")
        self.spawn_lbl.configure(text=f"{int(rate)} frm")
        self.tank_lbl.configure(text=f"{int(tank_chance * 100)}%")
        hostility = min(1.0, self.level / 10.0)
        self.hostility_bar.set(hostility)
        self.hostility_pct.configure(text=f"{int(hostility * 100)}%")
        
        if self.level < 3:
            self.ai_status_lbl.configure(text="⚡ BASIC SWARM PROTOCOL", text_color=NEON_GREEN)
        elif self.level < 6:
            self.ai_status_lbl.configure(text="⚠ UPGRADING ARSENAL...", text_color=NEON_YELLOW)
        elif self.level < 8:
            self.ai_status_lbl.configure(text="🔥 LETHAL FORCE ACTIVE", text_color=NEON_ORANGE)
        else:
            self.ai_status_lbl.configure(text="☠ EXTERMINATION MODE", text_color=NEON_RED)

    def draw_plane(self, px, py):
        """Draw a detailed neon-styled player plane"""
        # Engine glow animation
        self.engine_glow = (self.engine_glow + 0.15) % (2 * math.pi)
        glow_size = 8 + 4 * math.sin(self.engine_glow)
        
        # Engine exhaust glow
        self.canvas.create_oval(px-glow_size, py+15, px+glow_size, py+15+glow_size*2, 
                               fill="#FF6B1A", outline="", stipple="gray50")
        self.canvas.create_oval(px-glow_size*0.6, py+12, px+glow_size*0.6, py+12+glow_size*1.5, 
                               fill="#FFAA00", outline="")
        
        # Main fuselage
        self.canvas.create_polygon(
            px, py-25,       # Nose
            px-8, py-10,     # Left shoulder
            px-22, py+5,     # Left wing tip
            px-8, py+5,      # Left wing inner
            px-6, py+18,     # Left tail
            px, py+12,       # Tail center
            px+6, py+18,     # Right tail
            px+8, py+5,      # Right wing inner
            px+22, py+5,     # Right wing tip
            px+8, py-10,     # Right shoulder
            fill=NEON_CYAN, outline="#00AACC", width=2
        )
        
        # Cockpit glass
        self.canvas.create_oval(px-4, py-15, px+4, py-5, fill="#00AACC", outline=NEON_CYAN)
        
        # Wing accent lines
        self.canvas.create_line(px-20, py+4, px-8, py+0, fill="#00AACC", width=1)
        self.canvas.create_line(px+20, py+4, px+8, py+0, fill="#00AACC", width=1)

    def draw_drone(self, dx, dy, dtype):
        """Draw detailed drone sprites"""
        if dtype == "tank":
            # Tank drone - bigger, purple, with a shield effect
            self.canvas.create_polygon(
                dx, dy+22,
                dx-28, dy-8,
                dx-20, dy-18,
                dx, dy-12,
                dx+20, dy-18,
                dx+28, dy-8,
                fill=NEON_PURPLE, outline="#7C3AED", width=2
            )
            # Core reactor
            self.canvas.create_oval(dx-8, dy-5, dx+8, dy+10, fill="#C084FC", outline=NEON_PURPLE)
            # Shield shimmer
            if self.frame_count % 20 < 10:
                self.canvas.create_oval(dx-32, dy-22, dx+32, dy+26, outline="#6B21A8", width=1, dash=(4, 4))
            return [dx-28, dy-18, dx+28, dy+22]
        else:
            # Basic drone
            self.canvas.create_polygon(
                dx, dy+15,
                dx-10, dy+5, 
                dx-18, dy-5,
                dx-12, dy-15,
                dx, dy-10,
                dx+12, dy-15,
                dx+18, dy-5,
                dx+10, dy+5,
                fill=NEON_RED, outline="#CC2244", width=2
            )
            # Core
            self.canvas.create_oval(dx-4, dy-3, dx+4, dy+5, fill="#FF6B8A", outline="")
            return [dx-18, dy-15, dx+18, dy+15]

    def draw_explosion(self, x, y, radius):
        """Draw an animated explosion"""
        colors = ["#FFAA00", "#FF6B1A", NEON_RED, "#FF003C"]
        for i, c in enumerate(colors):
            r = radius * (1 - i * 0.2)
            if r > 0:
                self.canvas.create_oval(x-r, y-r, x+r, y+r, fill=c, outline="", stipple="gray50" if i > 1 else "")

    def game_loop(self):
        if not self.is_playing: return
        self.frame_count += 1
        self.canvas.delete("all")
        
        self.level = max(1, (self.score // 15) + 1)
        base_spawn_rate = max(15, 60 - (self.level * 4)) 
        drone_speed = min(12, 3 + (self.level * 0.5))    
        
        tank_chance = 0.0
        if self.score >= 45:
            tank_chance = 0.2 if self.score < 225 else 0.4
            
        if self.frame_count % 30 == 0: 
            self.update_telemetry(drone_speed, base_spawn_rate, tank_chance)
        self.update_hud()
        
        # Draw starfield with depth effect
        for star in self.stars:
            star["y"] += star["speed"]
            if star["y"] > self.HEIGHT:
                star["y"] = 0
                star["x"] = random.randint(0, self.WIDTH)
            brightness = int(40 + star["speed"] * 40)
            if star["speed"] > 3:
                color = f"#{brightness:02x}{brightness:02x}{int(brightness*1.2):02x}"
                # Fast stars get a trail
                self.canvas.create_line(star["x"], star["y"]-star["speed"]*2, star["x"], star["y"]+star["size"], 
                                       fill=color, width=1)
            else:
                color = f"#{int(brightness*0.5):02x}{int(brightness*0.6):02x}{brightness:02x}"
            self.canvas.create_oval(star["x"], star["y"], star["x"]+star["size"], star["y"]+star["size"], fill=color, outline="")

        # Player movement
        if self.keys["Left"] and self.plane_x > 30: self.plane_x -= self.plane_speed
        if self.keys["Right"] and self.plane_x < self.WIDTH - 30: self.plane_x += self.plane_speed
        
        px, py = self.plane_x, self.plane_y
        self.draw_plane(px, py)

        # Auto-fire
        if self.frame_count % 8 == 0:
            self.bullets.append({"x": px - 12, "y": py - 20})
            self.bullets.append({"x": px + 12, "y": py - 20})

        # Player bullets - neon laser style
        for b in self.bullets[:]:
            b["y"] -= 15
            self.canvas.create_rectangle(b["x"]-1, b["y"]-12, b["x"]+1, b["y"]+4, fill=NEON_CYAN, outline="")
            self.canvas.create_rectangle(b["x"]-2, b["y"]-8, b["x"]+2, b["y"], fill="#00AACC", outline="")
            if b["y"] < 0: self.bullets.remove(b)

        # Drone spawning
        if self.frame_count % int(base_spawn_rate) == 0:
            is_tank = False
            if self.score >= 45:
                if random.random() < tank_chance: is_tank = True
            x_pos = random.randint(40, self.WIDTH - 40)
            if is_tank:
                self.drones.append({"x": x_pos, "y": -40, "type": "tank", "hp": 3, "speed": drone_speed * 0.6})
            else:
                self.drones.append({"x": x_pos, "y": -20, "type": "basic", "hp": 1, "speed": drone_speed})

        plane_bbox = [px-20, py-20, px+20, py+20]
        surviving_drones = []
        
        for d in self.drones:
            d["y"] += d["speed"]
            dx, dy = d["x"], d["y"]
            
            drone_bbox = self.draw_drone(dx, dy, d["type"])
            
            # Tank shooting
            if d["type"] == "tank" and self.frame_count % 45 == 0:
                self.enemy_bullets.append({"x": dx, "y": dy+25})

            if self.check_collision(plane_bbox, drone_bbox):
                self.take_damage()
                self.explosions.append({"x": dx, "y": dy, "r": 5, "max_r": 30})
                continue 

            if dy > self.HEIGHT:
                self.score -= 5
                continue 
                
            hit = False
            for b in self.bullets[:]:
                if b["x"] > drone_bbox[0] and b["x"] < drone_bbox[2] and b["y"] > drone_bbox[1] and b["y"] < drone_bbox[3]:
                    self.bullets.remove(b)
                    d["hp"] -= 1
                    # Hit flash
                    self.canvas.create_oval(dx-15, dy-15, dx+15, dy+15, fill="", outline=NEON_YELLOW, width=3) 
                    if d["hp"] <= 0:
                        self.score += 3
                        self.explosions.append({"x": dx, "y": dy, "r": 5, "max_r": 35})
                        hit = True
                        break 
            
            if not hit: surviving_drones.append(d)
                
        self.drones = surviving_drones

        # Enemy bullets - red plasma style
        surviving_enemy_bullets = []
        for eb in self.enemy_bullets:
            eb["y"] += 10
            self.canvas.create_oval(eb["x"]-5, eb["y"]-5, eb["x"]+5, eb["y"]+5, fill=NEON_RED, outline=NEON_ORANGE, width=1)
            self.canvas.create_oval(eb["x"]-2, eb["y"]-2, eb["x"]+2, eb["y"]+2, fill="#FFFFFF", outline="")
            if eb["x"] > plane_bbox[0] and eb["x"] < plane_bbox[2] and eb["y"] > plane_bbox[1] and eb["y"] < plane_bbox[3]:
                self.take_damage()
                continue 
            if eb["y"] < self.HEIGHT: surviving_enemy_bullets.append(eb)
        self.enemy_bullets = surviving_enemy_bullets

        # Explosions
        surviving_explosions = []
        for exp in self.explosions:
            exp["r"] += 3
            self.draw_explosion(exp["x"], exp["y"], exp["r"])
            if exp["r"] < exp["max_r"]:
                surviving_explosions.append(exp)
        self.explosions = surviving_explosions

        if self.health <= 0:
            self.end_game()
        else:
            self.loop_id = self.master.after(30, self.game_loop)

    def check_collision(self, box1, box2):
        return not (box1[2] < box2[0] or box1[0] > box2[2] or box1[3] < box2[1] or box1[1] > box2[3])

    def take_damage(self):
        self.health -= 1
        self.score -= 10
        self.update_hud()
        self.canvas.configure(bg="#1A0005")
        self.master.after(100, lambda: self.canvas.configure(bg=BG_DARK))

    def end_game(self):
        self.is_playing = False
        self.update_hud()
        
        self.stats["games_played"] += 1
        self.stats["total_deaths"] += 1
        if self.score > self.stats.get("highest_score", 0):
            self.stats["highest_score"] = self.score
        if self.level > self.stats.get("max_threat_level", 0):
            self.stats["max_threat_level"] = self.level
        self.save_stats()
        
        if hasattr(self, 'loop_id') and self.loop_id: self.master.after_cancel(self.loop_id)
        
        # Draw game over screen
        self.canvas.create_rectangle(0, 0, self.WIDTH, self.HEIGHT, fill=BG_DARK, stipple="gray50")
        
        # Red warning lines
        for i in range(3):
            y_off = 180 + i * 120
            self.canvas.create_line(0, y_off, self.WIDTH, y_off, fill="#1A0008", width=40)
        
        self.canvas.create_text(self.WIDTH//2, self.HEIGHT//2 - 80, text="⚠", font=("Segoe UI", 50), fill=NEON_RED)
        self.canvas.create_text(self.WIDTH//2, self.HEIGHT//2 - 20, text="SYSTEM FAILURE", font=("Segoe UI Black", 42), fill=NEON_RED)
        self.canvas.create_text(self.WIDTH//2, self.HEIGHT//2 + 40, text=f"FINAL SCORE: {self.score}", font=("Segoe UI", 26, "bold"), fill=NEON_CYAN)
        self.canvas.create_text(self.WIDTH//2, self.HEIGHT//2 + 80, text=f"THREAT LEVEL REACHED: {self.level}", font=("Segoe UI", 16), fill=NEON_YELLOW)
        self.canvas.create_text(self.WIDTH//2, self.HEIGHT//2 + 130, text="[ PRESS ENTER TO REDEPLOY ]", font=("Consolas", 16, "bold"), fill=TEXT_DIM)

    def exit_game(self):
        self.is_playing = False
        if hasattr(self, 'loop_id') and self.loop_id: self.master.after_cancel(self.loop_id)
        
        top = self.master.winfo_toplevel()
        top.unbind("<KeyPress-Left>")
        top.unbind("<KeyPress-Right>")
        top.unbind("<KeyRelease-Left>")
        top.unbind("<KeyRelease-Right>")
        top.unbind("<Return>")
        
        self.exit_callback()