import os
import io
import time
import glob
import shutil
import asyncio
import imaplib
import smtplib
import email
from email.message import EmailMessage
from datetime import datetime
from threading import Thread

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import pyautogui
import edge_tts

# ==========================================
# CONFIGURATION (Fill in for Email Control)
# ==========================================
EMAIL_ADDRESS = "your_email@gmail.com"      # Optional: for reading/sending emails
EMAIL_APP_PASS = "your_16_char_app_pass"  # Gmail App Password
IMAP_SERVER = "imap.gmail.com"
SMTP_SERVER = "smtp.gmail.com"
JARVIS_VOICE = "en-GB-RyanNeural"         # Crisp British JARVIS voice
SCREENSHOT_DIR = os.path.expanduser(r"~\Pictures\JARVIS_Screenshots")
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

app = Flask(__name__)
CORS(app)

# ---------- 1. NEURAL BRITISH TTS ----------
@app.route("/tts", methods=["POST"])
def tts():
    text = request.json.get("text", "").strip()
    if not text:
        return jsonify({"error": "No text"}), 400

    async def generate_audio():
        communicate = edge_tts.Communicate(text, JARVIS_VOICE, rate="+4%", pitch="-4Hz")
        mp3_bytes = io.BytesIO()
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                mp3_bytes.write(chunk["data"])
        mp3_bytes.seek(0)
        return mp3_bytes

    audio_stream = asyncio.run(generate_audio())
    return send_file(audio_stream, mimetype="audio/mpeg")

# ---------- 2. SCREENSHOT CONTROL ----------
@app.route("/action/screenshot", methods=["POST"])
def take_screenshot():
    fname = f"JARVIS_Capture_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    fpath = os.path.join(SCREENSHOT_DIR, fname)
    img = pyautogui.screenshot()
    img.save(fpath)
    return jsonify({"status": "ok", "message": f"Screenshot saved to Pictures/JARVIS_Screenshots/{fname}", "path": fpath})

# ---------- 3. FILE MANAGEMENT ----------
@app.route("/action/files", methods=["POST"])
def manage_files():
    data = request.json or {}
    cmd = data.get("command", "")
    target_dir = os.path.expanduser(data.get("path", r"~\Downloads"))

    if cmd == "list":
        files = os.listdir(target_dir)[:20]
        return jsonify({"status": "ok", "message": f"Found {len(files)} items in {os.path.basename(target_dir)}: {', '.join(files)}"})

    elif cmd == "organize":
        categories = {
            "Images": [".png", ".jpg", ".jpeg", ".gif", ".webp"],
            "Documents": [".pdf", ".docx", ".txt", ".xlsx", ".pptx", ".csv"],
            "Code": [".py", ".c", ".cpp", ".html", ".js", ".json"],
            "Archives": [".zip", ".rar", ".7z"],
            "Installers": [".exe", ".msi"]
        }
        moved = 0
        for item in os.listdir(target_dir):
            full_path = os.path.join(target_dir, item)
            if os.path.isfile(full_path):
                ext = os.path.splitext(item)[1].lower()
                for folder, exts in categories.items():
                    if ext in exts:
                        dest_folder = os.path.join(target_dir, folder)
                        os.makedirs(dest_folder, exist_ok=True)
                        shutil.move(full_path, os.path.join(dest_folder, item))
                        moved += 1
                        break
        return jsonify({"status": "ok", "message": f"Organized {moved} files in {os.path.basename(target_dir)} into categorized folders."})

    return jsonify({"status": "error", "message": "Unknown file operation."})

# ---------- 4. EMAIL MANAGEMENT ----------
@app.route("/action/email", methods=["POST"])
def manage_email():
    data = request.json or {}
    action = data.get("action", "read")

    if "your_email" in EMAIL_ADDRESS:
        return jsonify({"status": "error", "message": "Configure EMAIL_ADDRESS and EMAIL_APP_PASS in jarvis_bridge.py first."})

    try:
        if action == "read":
            mail = imaplib.IMAP4_SSL(IMAP_SERVER)
            mail.login(EMAIL_ADDRESS, EMAIL_APP_PASS)
            mail.select("inbox")
            _, search_data = mail.search(None, "UNSEEN")
            mail_ids = search_data[0].split()[-5:]  # Latest 5 unread
            summaries = []
            for m_id in reversed(mail_ids):
                _, msg_data = mail.fetch(m_id, "(RFC822)")
                msg = email.message_from_bytes(msg_data[0][1])
                sender = msg.get("From", "Unknown").split("<")[0].strip()
                subject = msg.get("Subject", "(No Subject)")
                summaries.append(f"From {sender}: {subject}")
            mail.logout()
            if not summaries:
                return jsonify({"status": "ok", "message": "Your inbox has no unread messages, sir."})
            return jsonify({"status": "ok", "message": f"You have {len(summaries)} unread emails. " + " | ".join(summaries)})

        elif action == "send":
            to_addr = data.get("to")
            subject = data.get("subject", "Message from JARVIS")
            body = data.get("body", "")
            msg = EmailMessage()
            msg.set_content(body)
            msg["Subject"] = subject
            msg["From"] = EMAIL_ADDRESS
            msg["To"] = to_addr
            with smtplib.SMTP_SSL(SMTP_SERVER, 465) as smtp:
                smtp.login(EMAIL_ADDRESS, EMAIL_APP_PASS)
                smtp.send_message(msg)
            return jsonify({"status": "ok", "message": f"Email dispatched to {to_addr}."})
    except Exception as e:
        return jsonify({"status": "error", "message": f"Email error: {str(e)}"})

# ---------- 5. LAUNCH APPS ----------
@app.route("/action/launch", methods=["POST"])
def launch_app():
    target = request.json.get("target", "")
    apps = {
        "calculator": "calc.exe",
        "notepad": "notepad.exe",
        "vscode": "code",
        "spotify": "spotify:",
        "whatsapp": "whatsapp:",
        "explorer": "explorer.exe"
    }
    cmd = apps.get(target.lower())
    if cmd:
        os.system(f"start {cmd}")
        return jsonify({"status": "ok", "message": f"Launching {target}."})
    return jsonify({"status": "error", "message": f"Target {target} not mapped."})
@app.route("/")
def serve_hud():
    return send_file("jarvis-dasboard.html")
if __name__ == "__main__":
    print("J.A.R.V.I.S. System Bridge active on http://127.0.0.1:5000")
    app.run(host="127.0.0.1", port=5000, debug=False)