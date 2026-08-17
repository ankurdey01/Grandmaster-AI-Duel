import base64
import time
import chess
import chess.svg
import streamlit as st
from autogen import ConversableAgent, register_function

# ---------------------------------------------------------
# Page Configuration & Custom CSS
# ---------------------------------------------------------
st.set_page_config(
    page_title="Grandmaster AI Duel | AutoGen & Gemini",
    page_icon="♟️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    /* Global Styles & Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    /* Header Gradient */
    .main-title {
        font-size: 2.3rem !important;
        font-weight: 800;
        background: linear-gradient(90deg, #38bdf8 0%, #818cf8 50%, #c084fc 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    
    .subtitle {
        color: #94a3b8;
        font-size: 1rem;
        margin-bottom: 1.5rem;
    }

    /* Agent Battle Cards */
    .agent-card-container {
        display: flex;
        gap: 1rem;
        margin-bottom: 1.2rem;
    }
    
    .agent-card {
        flex: 1;
        background: rgba(30, 41, 59, 0.7);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 1rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.2);
    }
    
    .agent-card.white {
        border-left: 4px solid #f8fafc;
    }
    
    .agent-card.black {
        border-left: 4px solid #38bdf8;
    }

    .agent-title {
        font-weight: 700;
        font-size: 1.1rem;
        margin-bottom: 0.3rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .badge {
        font-size: 0.75rem;
        padding: 0.2rem 0.6rem;
        border-radius: 9999px;
        font-weight: 600;
    }
    
    .badge-gemini {
        background-color: rgba(56, 189, 248, 0.15);
        color: #38bdf8;
        border: 1px solid rgba(56, 189, 248, 0.3);
    }

    /* Metric Tiles */
    .metric-container {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 0.8rem;
        margin: 1rem 0;
    }
    
    .metric-card {
        background: rgba(15, 23, 42, 0.6);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 10px;
        padding: 0.8rem;
        text-align: center;
    }
    
    .metric-val {
        font-size: 1.3rem;
        font-weight: 700;
        color: #f1f5f9;
    }
    
    .metric-lbl {
        font-size: 0.75rem;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    /* Board Frame */
    .board-frame {
        background: radial-gradient(circle at center, #1e293b 0%, #0f172a 100%);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 1.2rem;
        display: flex;
        justify-content: center;
        align-items: center;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.5);
    }

    /* Move history items */
    .move-log-item {
        background: rgba(30, 41, 59, 0.5);
        border-left: 3px solid #818cf8;
        padding: 0.6rem 0.8rem;
        margin-bottom: 0.5rem;
        border-radius: 0 8px 8px 0;
        font-size: 0.9rem;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# State Initialization
# ---------------------------------------------------------
if "gemini_api_key" not in st.session_state:
    st.session_state.gemini_api_key = None
if "board" not in st.session_state:
    st.session_state.board = chess.Board()
if "made_move" not in st.session_state:
    st.session_state.made_move = False
if "board_svg" not in st.session_state:
    st.session_state.board_svg = None
if "move_history" not in st.session_state:
    st.session_state.move_history = []
if "move_descriptions" not in st.session_state:
    st.session_state.move_descriptions = []
if "max_turns" not in st.session_state:
    st.session_state.max_turns = 5
if "game_status" not in st.session_state:
    st.session_state.game_status = "Ready to Begin"

# Helper for SVG display
def render_svg(svg_string):
    b64 = base64.b64encode(svg_string.encode('utf-8')).decode("utf-8")
    html = f'<div class="board-frame"><img src="data:image/svg+xml;base64,{b64}" width="380" height="380"/></div>'
    return html

# ---------------------------------------------------------
# Sidebar Configuration
# ---------------------------------------------------------
with st.sidebar:
    st.image("https://raw.githubusercontent.com/lichess-org/lila/master/public/images/favicon/android-chrome-192x192.png", width=50)
    st.title("Engine Config")
    st.markdown("Configure LLM agents powered by Google Gemini.")
    
    api_key_input = st.text_input(
        "Gemini API Key:",
        type="password",
        placeholder="AIzaSy...",
        help="Get a free key from Google AI Studio (aistudio.google.com)"
    )
    if api_key_input:
        st.session_state.gemini_api_key = api_key_input
        st.success("API Key Loaded!")
        
    st.divider()
    
    turns = st.slider(
        "Max Moves (Turns)",
        min_value=2,
        max_value=30,
        value=st.session_state.max_turns,
        step=1,
        help="Set lower turns (4-10) to avoid reaching API quota limits."
    )
    st.session_state.max_turns = turns

    st.markdown("""
    ---
    ### ⚙️ Engine Details
    - **Architecture:** AutoGen Multi-Agent
    - **Models:** `gemini-3.7-flash` (via OpenAI-compatible route)
    - **Rate-Limit Delay:** 12s per turn
    """)

# ---------------------------------------------------------
# AutoGen Logic & Functions
# ---------------------------------------------------------
def available_moves() -> str:
    moves = [str(m) for m in st.session_state.board.legal_moves]
    return "Available moves: " + ", ".join(moves)

def execute_move(move: str) -> str:
    # 12s sleep to strictly stay under free-tier 5 RPM limit
    time.sleep(12)
    try:
        chess_move = chess.Move.from_uci(move)
        if chess_move not in st.session_state.board.legal_moves:
            return f"Invalid move: {move}. Legal moves: {available_moves()}"
        
        st.session_state.board.push(chess_move)
        st.session_state.made_move = True

        # Render board SVG
        board_svg = chess.svg.board(
            st.session_state.board,
            arrows=[(chess_move.from_square, chess_move.to_square)],
            fill={chess_move.from_square: "#60a5fa"},
            size=400
        )
        st.session_state.board_svg = board_svg
        st.session_state.move_history.append(board_svg)

        moved_piece = st.session_state.board.piece_at(chess_move.to_square)
        piece_symbol = moved_piece.unicode_symbol()
        piece_type_name = chess.piece_name(moved_piece.piece_type).capitalize()
        from_sq = chess.SQUARE_NAMES[chess_move.from_square]
        to_sq = chess.SQUARE_NAMES[chess_move.to_square]
        
        move_desc = f"{piece_type_name} ({piece_symbol}) {from_sq} ➔ {to_sq}"
        
        if st.session_state.board.is_checkmate():
            winner = 'White' if st.session_state.board.turn == chess.BLACK else 'Black'
            move_desc += f" (Checkmate! {winner} wins!)"
            st.session_state.game_status = f"Checkmate! {winner} wins!"
        elif st.session_state.board.is_stalemate():
            move_desc += " (Stalemate)"
            st.session_state.game_status = "Stalemate!"
        elif st.session_state.board.is_check():
            move_desc += " (Check!)"
            st.session_state.game_status = "In Check!"
        else:
            st.session_state.game_status = "In Progress"

        st.session_state.move_descriptions.append(move_desc)
        return f"Move {move} executed successfully. {move_desc}"
    except ValueError:
        return f"Invalid move format: {move}. Use standard UCI format (e.g. 'e2e4')."

def check_made_move(msg):
    if st.session_state.made_move:
        st.session_state.made_move = False
        return True
    return False

# ---------------------------------------------------------
# App Main UI
# ---------------------------------------------------------
st.markdown('<div class="main-title">♟️ Grandmaster AI Duel</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Autonomous Chess Simulation featuring Dual AutoGen Agents powered by Gemini</div>', unsafe_allow_html=True)

# Agent Badges Top Row
st.markdown("""
<div class="agent-card-container">
    <div class="agent-card white">
        <div class="agent-title">
            <span>⚪ Agent White</span>
            <span class="badge badge-gemini">gemini-3.7-flash</span>
        </div>
        <div style="font-size: 0.85rem; color: #94a3b8;">Aggressive Strategist • Plays 1st</div>
    </div>
    <div class="agent-card black">
        <div class="agent-title">
            <span>⚫ Agent Black</span>
            <span class="badge badge-gemini">gemini-3.7-flash</span>
        </div>
        <div style="font-size: 0.85rem; color: #94a3b8;">Counter-Tactician • Plays 2nd</div>
    </div>
</div>
""", unsafe_allow_html=True)

# Main Grid Layout (2 Columns)
col_board, col_controls = st.columns([1.1, 1.2], gap="large")

with col_board:
    st.markdown("### 🏆 Active Match Board")
    
    # Board Visualizer
    current_svg = st.session_state.board_svg if st.session_state.board_svg else chess.svg.board(st.session_state.board, size=400)
    st.markdown(render_svg(current_svg), unsafe_allow_html=True)

    # Control Buttons
    btn_col1, btn_col2 = st.columns(2)
    with btn_col1:
        start_clicked = st.button("⚔️ Start Match", type="primary", use_container_width=True)
    with btn_col2:
        reset_clicked = st.button("🔄 Reset Board", use_container_width=True)

    if reset_clicked:
        st.session_state.board.reset()
        st.session_state.made_move = False
        st.session_state.move_history = []
        st.session_state.move_descriptions = []
        st.session_state.board_svg = None
        st.session_state.game_status = "Board Reset"
        st.rerun()

with col_controls:
    st.markdown("### 📊 Game Analytics & Log")
    
    # Dynamic Metric Cards
    turn_color = "⚪ White" if st.session_state.board.turn == chess.WHITE else "⚫ Black"
    total_moves = len(st.session_state.move_history)
    
    st.markdown(f"""
    <div class="metric-container">
        <div class="metric-card">
            <div class="metric-val">{total_moves}</div>
            <div class="metric-lbl">Moves Completed</div>
        </div>
        <div class="metric-card">
            <div class="metric-val">{turn_color}</div>
            <div class="metric-lbl">Next Turn</div>
        </div>
        <div class="metric-card">
            <div class="metric-val">{st.session_state.game_status}</div>
            <div class="metric-lbl">Status</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Tabs for Move Inspector & Summary
    tab_history, tab_inspector = st.tabs(["📜 Move History Log", "🔍 Step-by-Step Inspector"])
    
    with tab_history:
        if len(st.session_state.move_descriptions) == 0:
            st.info("No moves executed yet. Enter your API key and click 'Start Match' to begin!")
        else:
            for i, desc in enumerate(st.session_state.move_descriptions):
                agent_name = "⚪ Agent White" if i % 2 == 0 else "⚫ Agent Black"
                st.markdown(f"""
                <div class="move-log-item">
                    <strong>Turn {i+1}:</strong> {agent_name} &nbsp;▸&nbsp; <code>{desc}</code>
                </div>
                """, unsafe_allow_html=True)

    with tab_inspector:
        if len(st.session_state.move_history) > 0:
            selected_step = st.slider("Select Move Step", 1, len(st.session_state.move_history), len(st.session_state.move_history))
            inspected_svg = st.session_state.move_history[selected_step - 1]
            st.markdown(render_svg(inspected_svg), unsafe_allow_html=True)
            st.caption(f"Showing position after: {st.session_state.move_descriptions[selected_step - 1]}")
        else:
            st.info("Play a match first to inspect moves step-by-step.")

# ---------------------------------------------------------
# Execution Trigger
# ---------------------------------------------------------
if start_clicked:
    if not st.session_state.gemini_api_key:
        st.error("⚠️ Please enter your Gemini API Key in the left sidebar to start the agents.")
    else:
        st.session_state.board.reset()
        st.session_state.made_move = False
        st.session_state.move_history = []
        st.session_state.move_descriptions = []
        st.session_state.board_svg = None
        st.session_state.game_status = "In Progress"

        agent_config = [
            {
                "model": "gemini-3.5-flash-lite", 
                "api_key": st.session_state.gemini_api_key,
                "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
            }
        ]

        agent_white = ConversableAgent(
            name="Agent_White",
            system_message="You are a grandmaster chess player playing as White. "
            "1. Call available_moves() to get the list of legal UCI moves. "
            "2. Pick one valid move from the list. "
            "3. Call execute_move(move) with your chosen move.",
            llm_config={"config_list": agent_config, "cache_seed": None},
        )

        agent_black = ConversableAgent(
            name="Agent_Black",
            system_message="You are a grandmaster chess player playing as Black. "
            "1. Call available_moves() to get the list of legal UCI moves. "
            "2. Pick one valid move from the list. "
            "3. Call execute_move(move) with your chosen move.",
            llm_config={"config_list": agent_config, "cache_seed": None},
        )

        game_master = ConversableAgent(
            name="Game_Master",
            llm_config=False,
            is_termination_msg=check_made_move,
            default_auto_reply="Please make a move.",
            human_input_mode="NEVER",
        )

        # Register functions for both agents
        for agent in [agent_white, agent_black]:
            register_function(
                execute_move,
                caller=agent,
                executor=game_master,
                name="execute_move",
                description="Call this tool to execute a chess move.",
            )
            register_function(
                available_moves,
                caller=agent,
                executor=game_master,
                name="available_moves",
                description="Get current legal moves.",
            )

        agent_white.register_nested_chats(
            trigger=agent_black,
            chat_queue=[{"sender": game_master, "recipient": agent_white, "summary_method": "last_msg"}],
        )
        agent_black.register_nested_chats(
            trigger=agent_white,
            chat_queue=[{"sender": game_master, "recipient": agent_black, "summary_method": "last_msg"}],
        )

        with st.spinner("🤖 Grandmasters are calculating moves... (12s delay per turn for rate limits)"):
            try:
                agent_black.initiate_chat(
                    recipient=agent_white,
                    message="Let's play chess! You go first, its your move.",
                    max_turns=st.session_state.max_turns,
                    summary_method="reflection_with_llm"
                )
                st.session_state.game_status = "Match Concluded"
                st.rerun()
            except Exception as e:
                st.error(f"Error during match: {e}")