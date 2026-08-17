# ♟️ Grandmaster AI Duel

[![Python](https://img.shields.io/badge/Python-3.14%2B-blue.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.35%2B-FF4B4B.svg?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![AG2 / AutoGen](https://img.shields.io/badge/Framework-AG2%20%2F%20AutoGen-purple.svg)](https://ag2.ai/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

An autonomous multi-agent chess arena where two LLM agents face off in strategic combat. Powered by **AutoGen (AG2)** and **Google Gemini** models via OpenAI-compatible routing, visualized on a glassmorphism dashboard built with **Streamlit**.

---

## 🌟 Features & Highlights

* **Autonomous Multi-Agent Architecture:** `Agent_White` (Aggressive Strategist) and `Agent_Black` (Tactical Counter-Attacker) evaluate board positions and execute strategies independently.
* **Referee Proxy Agent:** A dedicated `Game_Master` agent validates all legal moves in real-time using Universal Chess Interface (UCI) notation to prevent AI hallucinations and illegal plays.
* **Interactive Studio Dashboard:**
  * Real-time vector SVG chessboard rendering.
  * Live status metric cards (Move counters, Active player turn, Game status: Check, Stalemate, Checkmate).
  * Collapsible move log with piece symbols and notation.
  * **Step-by-Step Move Inspector:** Rewind and inspect any prior turn in the match.
* **Multi-Provider LLM Integration:** Configured to run smoothly with Google Gemini models (`gemini-2.5-flash`, `gemini-3.5-flash-lite`, etc.) using OpenAI-compatible base endpoints.

---

## 🏗️ System Architecture

           ┌────────────────────────┐
           │   Agent_White (LLM)    │
           │    (White Player)      │
           └───────────┬────────────┘
                       │ Available Moves / Execute Move
                       ▼
           ┌────────────────────────┐
           │   Game_Master (Proxy)  │ <─────> python-chess Engine (Board State)
           └───────────┬────────────┘
                       ▲
                       │ Available Moves / Execute Move
           ┌───────────┴────────────┐
           │   Agent_Black (LLM)    │
           │    (Black Player)      │
           └────────────────────────┘

---

## 🚀 Quick Start

Choose your operating system below and copy the entire block into your terminal to clone, setup, and run the app in one go.

**For Windows:**
```bash
git clone https://github.com/ankurdey01/Grandmaster-AI-Duel.git
cd Grandmaster-AI-Duel
python -m venv myenv
.\myenv\Scripts\activate.ps1
pip install -r requirements.txt
streamlit run ai_chess_agent.py
```