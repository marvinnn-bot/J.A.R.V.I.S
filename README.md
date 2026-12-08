# J.A.R.V.I.S. — Mark VII Holographic Desktop Assistant

A local, voice-activated AI desktop assistant inspired by J.A.R.V.I.S. Built with a 3D Three.js holographic HUD, a Python/Flask OS control bridge, Microsoft Edge neural text-to-speech, and a local Ollama LLM backend.

## Features
- **3D Holographic HUD:** Interactive Three.js arc-reactor core that shifts colors and animations dynamically across Idle, Listening, Thinking, and Speaking states.
- **Hands-Free Voice Control:** Wake-word detection (`"Hello JARVIS"`) and natural British neural voice output powered by `edge-tts`.
- **Local AI Brain:** Runs completely offline via Ollama with a custom `Modelfile` (`jarvis-core`) tuned for fast, concise responses.
- **Windows OS Automation:** Launch desktop applications (VS Code, Spotify, Calculator, WhatsApp), capture screenshots, organize Downloads, and read PDF files directly from the dashboard.

## Tech Stack
- **Frontend:** HTML5, CSS3, JavaScript, Three.js (WebGL)
- **Backend:** Python 3, Flask, `edge-tts`
- **Local LLM:** Ollama (`jarvis-core`)

## Prerequisites
1. **Python 3.10+** installed on Windows.
2. **Ollama** installed and running locally ([ollama.com](https://ollama.com)).

## Installation & Setup

### 1. Clone the Repository
```bash
git clone [https://github.com/marvinnn-bot/J.A.R.V.I.S.git](https://github.com/marvinnn-bot/J.A.R.V.I.S.git)
cd J.A.R.V.I.S
