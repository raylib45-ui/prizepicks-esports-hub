import streamlit as st
from larry_model import evaluate_board, TITLE_CONFIG

st.title("PrizePicks Esports Hub — LCS Larry Rules")
st.subheader("Live Board Evaluation")

# Default example board from your script
board = [
    {"player":"berryx","title":"VAL","line":52.5,"mu":44.2,"win_prob":0.52,"star_vs_t2":False,"match":"G2 Gozen vs Gentle Mates GC","exp_maps":2.6},
    {"player":"Eddie","title":"LoL","line":16,"mu":12.4,"win_prob":0.68,"star_vs_t2":False,"match":"CFO vs TSW"},
    {"player":"w0nderful","title":"CS2","line":32,"mu":26.0,"win_prob":0.49,"star_vs_t2":False,"match":"G2 vs NAVI"},
    {"player":"XANTARES","title":"CS2","line":31.5,"mu":32.1,"win_prob":0.71,"star_vs_t2":True,"match":"AURORA vs M80"},
    {"player":"nAts","title":"VAL","line":48.5,"mu":42.5,"win_prob":0.52,"star_vs_t2":False,"match":"KC vs TL","exp_maps":2.5},
    {"player":"Booki","title":"LoL","line":3.5,"mu":5.8,"win_prob":0.62,"star_vs_t2":True,"match":"LEV vs FUR"},
]
sharp = {"XANTARES":35.2, "berryx":44.2, "nAts":42.5, "Booki":5.8, "Eddie":12.4, "w0nderful":26.0}

top6 = evaluate_board(board, sharp)
for t in top6:
    st.write(f"**{t['player']}** ({t['title']}) — Line: {t['line']} | **{t['lean']}** | Prob: {t['prob']:.1%} | EV: {t['ev']:.1%}")
