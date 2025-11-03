# moodify.py
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import spotipy
from spotipy.oauth2 import SpotifyOAuth
import random
import os

# ------------------- USER / SPOTIFY CONFIG -------------------
CLIENT_ID = "b98815ad01674c5fa733e0627a1fb1cd"
CLIENT_SECRET = "a711d89dc892491d989deeb5ea79be5a"
REDIRECT_URI = "http://127.0.0.1:8888/callback"
SCOPE = "user-read-playback-state user-modify-playback-state playlist-read-private"

PLAYLISTS = {
    "Happy": "spotify:playlist:79r7FgppayJd3K5rZCiP5z",
    "Sad": "spotify:playlist:53U1Gdp85VDbhWSvSgE18i",
    "Angry": "spotify:playlist:6K2oQ4pQ30SSp7QbVrmXlr",
    "Relaxed": "spotify:playlist:3ij55AmuMYM0USDj6s48jL",
    "Energetic": "spotify:playlist:760QcvLZYwbrYgndWORVnl",
    "Romantic": "spotify:playlist:0flMftAP9yzW6JrZ48zamz"
}

# ------------------- TRY SPOTIPY AUTH -------------------
sp = None
try:
    sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
        client_id=CLIENT_ID,
        client_secret=CLIENT_SECRET,
        redirect_uri=REDIRECT_URI,
        scope=SCOPE
    ))
except Exception as e:
    print("Warning: Spotify auth failed or spotipy not installed:", e)
    sp = None

# ------------------- MAIN WINDOW -------------------
root = tk.Tk()
root.title("Moodify — Music that matches your emotions")
root.minsize(600, 500)
root.geometry("1000x700")

canvas = tk.Canvas(root, highlightthickness=0)
canvas.pack(fill="both", expand=True)

BG_FILE = "background.png"
LOGO_FILE = "logo_glow.png"

if not os.path.isfile(BG_FILE):
    messagebox.showerror("Missing file", f"Background image '{BG_FILE}' not found in script folder.")
    root.destroy()
if not os.path.isfile(LOGO_FILE):
    messagebox.showwarning("Missing file", f"Logo image '{LOGO_FILE}' not found; the UI will proceed without the glowing logo.")

_images = {"bg": None, "logo": None}

ui_frame = tk.Frame(canvas, bg="", highlightthickness=0)
card_frame = tk.Frame(canvas, bg="", highlightthickness=0)

now_playing_var = tk.StringVar()
now_playing_var.set("Welcome to Moodify 🎧 — choose your mood")

now_playing_lbl = tk.Label(card_frame, textvariable=now_playing_var,
                           font=("Helvetica", 16, "bold"), fg="white", bg="#1a1a1a",
                           wraplength=600, justify="center", padx=12, pady=10)

EMOJI = {
    "Happy": "🔥",
    "Sad": "🌧️",
    "Angry": "😡",
    "Relaxed": "🌤️",
    "Energetic": "⚡",
    "Romantic": "💖"
}

BUTTONS = {}

# ------------------- PLAY FUNCTIONS -------------------
def play_emotion_playlist(emotion):
    playlist_uri = PLAYLISTS.get(emotion)
    try:
        if sp:
            sp.shuffle(True)  # Enable shuffle mode
            sp.start_playback(context_uri=playlist_uri)
            now_playing_var.set(f"🎵 Now Playing: {emotion} Playlist")
            root.after(3000, update_now_playing)  # Check for actual song after 3 seconds
        else:
            now_playing_var.set(f"(Demo) Would play: {emotion} playlist")
            messagebox.showinfo("Demo Mode", f"Spotify not authenticated. Would play: {emotion}")
    except Exception as e:
        messagebox.showerror("Playback Error", f"Couldn't start playback:\n{e}")

def play_random():
    emotion = random.choice(list(PLAYLISTS.keys()))
    play_emotion_playlist(emotion)

def update_now_playing():
    """Fetch and display currently playing track."""
    try:
        if not sp:
            return
        current = sp.current_playback()
        if current and current.get("is_playing"):
            track = current["item"]
            if track:
                song = track["name"]
                artist = track["artists"][0]["name"]
                now_playing_var.set(f"🎶 {song} — {artist}")
    except Exception:
        pass
    finally:
        root.after(5000, update_now_playing)  # Update every 5 seconds

# ------------------- STOP & EXIT -------------------
def stop_and_exit():
    """Pause Spotify playback and close the window."""
    try:
        if sp:
            sp.pause_playback()
    except Exception as e:
        print("Error stopping playback:", e)
    root.destroy()

# ------------------- BUTTON STYLES -------------------
def on_enter(btn):
    btn.config(bg="#ffffff", fg="#111111", relief="raised", bd=4)

def on_leave(btn, color):
    btn.config(bg=color, fg="white", relief="flat", bd=2)

def make_emotion_button(parent, emotion, width_factor=0.22):
    color_map = {
        "Happy": "#FF7F50",
        "Sad": "#4A90E2",
        "Angry": "#D64550",
        "Relaxed": "#6CCECB",
        "Energetic": "#F5C542",
        "Romantic": "#E56EB5"
    }
    bg_color = color_map.get(emotion, "#888")
    text = f"{EMOJI.get(emotion,'')}  {emotion}"
    btn = tk.Button(parent, text=text, font=("Helvetica", 14, "bold"),
                    bg=bg_color, fg="white", activebackground="#ffffff",
                    activeforeground="#111", relief="flat", bd=2, padx=12, pady=8,
                    command=lambda e=emotion: play_emotion_playlist(e))
    btn.bind("<Enter>", lambda ev, b=btn: on_enter(b))
    btn.bind("<Leave>", lambda ev, b=btn, c=bg_color: on_leave(b, c))
    return btn

# ------------------- LAYOUT -------------------
def redraw_background(w, h):
    try:
        bg_img = Image.open(BG_FILE).convert("RGBA")
    except Exception as e:
        print("Background load error:", e)
        return

    bg_aspect = bg_img.width / bg_img.height
    canvas_aspect = w / h
    if canvas_aspect > bg_aspect:
        new_w = w
        new_h = int(new_w / bg_aspect)
    else:
        new_h = h
        new_w = int(new_h * bg_aspect)

    bg_resized = bg_img.resize((new_w, new_h), Image.LANCZOS)
    _images["bg"] = ImageTk.PhotoImage(bg_resized)
    canvas.delete("bg_img")
    canvas.create_image(w//2, h//2, image=_images["bg"], tags="bg_img")

    canvas.delete("overlay")
    canvas.create_rectangle(0, 0, w, h, fill="#000000", stipple="gray25", outline="", tags="overlay")

    if os.path.isfile(LOGO_FILE):
        try:
            logo_img = Image.open(LOGO_FILE).convert("RGBA")
            logo_w = int(w * 0.18)
            logo_h = int(logo_w * (logo_img.height / logo_img.width))
            logo_resized = logo_img.resize((logo_w, logo_h), Image.LANCZOS)
            _images["logo"] = ImageTk.PhotoImage(logo_resized)
            canvas.delete("logo_img")
            canvas.create_image(w//2, int(h*0.16), image=_images["logo"], tags="logo_img")
        except Exception as e:
            print("Logo load error:", e)

def do_layout(w, h):
    canvas.delete("ui_windows")

    card_w = int(min(w*0.9, 900))
    card_h = int(min(h*0.22, 140))

    card_frame.config(bg="#2b2b2b")
    now_playing_lbl.config(bg="#2b2b2b", fg="white")
    now_playing_lbl.configure(font=("Helvetica", max(12, int(w*0.02)), "bold"))
    canvas.create_window(w//2, int(h*0.45), window=card_frame, width=card_w, height=card_h, tags="ui_windows")
    now_playing_lbl.pack(expand=True, fill="both", padx=8, pady=6)

    ui_frame.config(bg="", padx=10, pady=10)
    cols = 3 if w >= 700 else 2
    for child in ui_frame.winfo_children():
        child.destroy()

    emotions = list(PLAYLISTS.keys())
    r, c = 0, 0
    for idx, emo in enumerate(emotions):
        btn = make_emotion_button(ui_frame, emo)
        BUTTONS[emo] = btn
        btn.grid(row=r, column=c, padx=12, pady=12, sticky="nsew")
        ui_frame.grid_columnconfigure(c, weight=1)
        c += 1
        if c >= cols:
            c = 0
            r += 1

    ctrl_frame = tk.Frame(canvas, bg="", padx=6, pady=6)
    rand_btn = tk.Button(ctrl_frame, text="🎲 Play Random", font=("Helvetica", 12, "bold"),
                         command=play_random, bg="#2b2b2b", fg="white", relief="raised", bd=3, padx=10, pady=8)
    exit_btn = tk.Button(ctrl_frame, text="Exit", font=("Helvetica", 12, "bold"),
                         command=stop_and_exit, bg="#b22222", fg="white", relief="raised", bd=3, padx=10, pady=8)
    rand_btn.pack(side="left", padx=8)
    exit_btn.pack(side="left", padx=8)

    canvas.create_window(w//2, int(h*0.68), window=ui_frame, width=int(min(w*0.9, 1000)), tags="ui_windows")
    canvas.create_window(w//2, int(h*0.82), window=ctrl_frame, tags="ui_windows")

def on_resize(event):
    w = max(event.width, 200)
    h = max(event.height, 200)
    redraw_background(w, h)
    do_layout(w, h)

canvas.bind("<Configure>", on_resize)

# ------------------- INITIAL SETUP -------------------
root.update_idletasks()
w, h = root.winfo_width(), root.winfo_height()
redraw_background(w, h)
do_layout(w, h)

root.protocol("WM_DELETE_WINDOW", stop_and_exit)
update_now_playing()

root.mainloop()
