# 🐍 Snake Game AI - Deep Q-Learning

Welcome to my Reinforcement Learning project! In this repository, I built an AI agent from scratch that learns how to play the classic Snake game using **Deep Q-Networks (DQN)**. 

The AI starts with absolutely zero knowledge of the game. Through trial and error, it learns to avoid walls, avoid its own tail, and hunt for the apple to maximize its score.

## 🧠 How It Works (The Brain)
The AI doesn't "see" the screen like a human. Instead, it gets an 11-value array (the state) every frame, which tells it:
- **Danger:** Is there an obstacle straight, right, or left?
- **Direction:** Which way is the snake currently moving?
- **Food:** Is the apple above, below, left, or right?

Using **PyTorch**, the neural network predicts the best possible move based on a simple reward system:
- Eat an apple: `+10 points`
- Hit a wall or itself: `-10 points`

## 🛠️ Tech Stack
- **Python** - **PyTorch** (Deep Learning & Neural Network)
- **Pygame** (Game Engine & Graphics)
- **NumPy** (Vector math)

## 🚀 How to Run It Yourself
Want to watch the AI train on your own machine? 

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/ENG-Goktug/snake-ai-pytorch.git](https://github.com/ENG-Goktug/snake-ai-pytorch.git)
   cd snake-ai-pytorch
Install the required libraries:

Bash
pip install -r requirements.txt
Run the AI:

Bash
python agent.py
(Note: Make sure your main AI file is named agent.py)

Built in public by GKT. 🚀