# 🎮 Adaptive Game Learning AI

**An AI-powered game hub with Dynamic Difficulty Adjustment (DDA) — featuring real-time heuristic adaptation and post-game Deep Q-Network learning.**

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-DQN-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white)
![CustomTkinter](https://img.shields.io/badge/CustomTkinter-UI-1F6FEB?style=for-the-badge)

---

## 📖 About

Adaptive Game Learning AI is an interactive game platform that demonstrates two paradigms of artificial intelligence in gaming:

- **Mid-Game Adaptation** — Real-time heuristic algorithms that modify game physics (speed, spawn rates, gap sizes) based on live player performance.
- **Post-Game Adaptation** — PyTorch Deep Q-Networks (DQN) with Minimax lookahead that analyze match history via Experience Replay to exploit player behavioral weaknesses.

The system monitors player telemetry, builds behavioral profiles, and dynamically adjusts AI strategies to challenge players at their skill level.

---

## 🕹️ Games

### ⚡ Mid-Game Adaptation (Real-Time Heuristics)

| Game | Description | AI Technique |
|------|-------------|--------------|
| 🦅 **Adaptive Flappy Bird** | Navigate through pipes as gravity and gaps adapt in real-time | Heuristic difficulty scaling based on score vs. death ratio |
| ✈️ **Plane vs Drone** | Dodge enemy interceptors with dynamically scaling threat levels | Real-time adjustment of enemy speed, spawn rate, and tank drone deployment |

### 🧠 Post-Game Adaptation (Deep Q-Networks)

| Game | Description | AI Technique |
|------|-------------|--------------|
| ♟️ **Adaptive Checkers** | Classic checkers against a neural network that learns your moves | PyTorch DQN + Minimax (Depth 2) with 300-epoch Experience Replay |
| ⭐ **Adaptive Nira (നിര)** | Traditional Indian board game with AI that counters your strategy | Heuristic Minimax with center-control weighting and player profiling |

---

## ✨ Features

- **Premium Dark-Mode UI** — Glassmorphism-style cards, animated neural network splash screen, and neon color palette
- **User Authentication** — Secure login/registration system with SHA-256 password hashing
- **Pilot Analytics Dashboard** — Deep analysis views with interactive Matplotlib-powered performance graphs
- **Behavioral Profiling** — AI tracks spatial biases (left/right flank, center/edge tendencies) and adapts
- **Real-Time Telemetry Sidebar** — Live display of AI combat parameters, hostility levels, and system status
- **Per-User AI Models** — Each player gets personalized PyTorch neural network weights

---

## 🛠️ Tech Stack

- **Language:** Python 3.10+
- **UI Framework:** [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) + Tkinter Canvas
- **AI/ML:** [PyTorch](https://pytorch.org/) (Deep Q-Networks, Experience Replay)
- **Visualization:** [Matplotlib](https://matplotlib.org/) (embedded performance graphs)
- **Image Processing:** [Pillow (PIL)](https://pillow.readthedocs.io/)

---

## 📁 Project Structure

```
Mini-project/
├── main_hub.py          # Main application hub (login, dashboard, profile analytics)
├── flappy_bird.py       # Adaptive Flappy Bird game with real-time DDA
├── plane_vs_drone.py    # Plane vs Drone shooter with dynamic threat scaling
├── checkers_ai.py       # PyTorch DQN + Minimax AI for Checkers
├── checkers_ui.py       # Checkers game UI
├── nira_ai.py           # Minimax AI engine for Nira board game
├── nira_ui.py           # Nira game UI
├── users.json           # User credentials database
├── assets/              # Background images and visual assets
│   ├── login_bg.jpg
│   ├── dash_bg.jpg
│   ├── floppy_bg.webp
│   └── ...
├── games/               # Game-specific icons for the dashboard
│   ├── checkers.jpg
│   ├── flappy-bird.png
│   ├── nira.png
│   └── plane vs drone.jpg
└── ai_models/           # Per-user AI data (neural weights, stats, profiles)
    ├── <user>.pth       # Trained DQN model weights
    ├── <user>_ui_stats.json
    └── ...
```

---

## 🚀 Getting Started

### Prerequisites

Make sure you have **Python 3.10+** installed, then install the required packages:

```bash
pip install customtkinter torch numpy matplotlib pillow
```

### Run the Application

```bash
python main_hub.py
```

The application launches in **fullscreen mode**. Press `Escape` to exit at any time.

### First Time?

1. Press `Enter` on the splash screen
2. Register a new account
3. Log in and start playing!

---

## 🧪 How the AI Works

### Mid-Game (Flappy Bird & Plane vs Drone)
```
Player Scores → AI Calculates Hostility →
  → Adjusts pipe speed, gap size, spawn rate IN REAL-TIME
  → Higher skill = Narrower gaps, faster pipes, more enemies
  → Struggling? AI eases difficulty automatically
```

### Post-Game (Checkers & Nira)
```
Match Ends → AI Stores Experiences →
  → 300 Epochs of Experience Replay (Bellman Equation) →
  → DQN Updates Weights → Exploits Your Spatial Biases Next Game
```

---

## 👥 Team

Mini Project — Adaptive Game Learning AI using Dynamic Difficulty Adjustment (DDA)

---

## 📄 License

This project is for educational and academic purposes.
