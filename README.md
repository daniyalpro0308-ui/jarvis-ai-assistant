# JARVIS — Personal AI Assistant

**By DST — Daniyal Science and Technology**

Jarvis is a personal AI assistant that runs on your own Windows PC. It can use the
world's best AI models (GPT, Claude, Gemini, Grok, DeepSeek, Llama and more), and on
top of that it can do things a normal chatbot website cannot: look at your screen,
control your PC, run code, read your files and talk with a natural human voice.

## Features

- **Any AI brain**: a free AI with no key at all; free keys for Gemini, Groq, Cerebras, Mistral and OpenRouter; paid keys for OpenAI GPT, Anthropic Claude, xAI Grok and DeepSeek; or fully offline with Ollama.
- **Sees pictures and your screen**: attach, paste or drop images, or press 🖥 to share your screen.
- **Reads files**: PDF, Word, Excel, PowerPoint, CSV and code.
- **Deep Research**: searches the web from many angles, reads the sources and writes a full report with citations.
- **Live web + YouTube**: fresh answers with sources, and summaries of YouTube videos.
- **Code power**: syntax highlighting, **▶ Run** for Python and **▶ Preview** for websites.
- **Natural voice**: Urdu, Hindi and English neural voices, a microphone, and a hands-free Talk mode.
- **PC control**: open apps, folders and sites; change the volume; lock the PC; set timers; check battery, CPU and RAM; search Google and YouTube; play music.
- **Memory and Library**: remembers you and searches your own books and notes.
- **Pro mode**: image generation, deeper answers and Deep Research, with licence codes you can sell.

Your chats, memories and files are saved on your own computer.

## Install (Windows)

Jarvis runs on top of [OpenJarvis](https://github.com/open-jarvis/OpenJarvis) (Stanford, Apache-2.0), which provides its web search and safety helpers.

```bat
git clone https://github.com/open-jarvis/OpenJarvis openjarvis
cd openjarvis
uv sync --frozen --extra server
git clone <this repo> ..\jarvis
xcopy /E /I ..\jarvis\assistant assistant
copy "..\jarvis\Start Jarvis.bat" ..\
uv pip install -r assistant\requirements.txt
```

Then double-click **Start Jarvis.bat**. Jarvis opens at http://127.0.0.1:8765.

For a smarter brain, open **Settings** and add a free Google Gemini key from https://aistudio.google.com/apikey.

## Selling Pro

See [assistant/HOSTING-AND-SELLING.md](assistant/HOSTING-AND-SELLING.md). On first run, your private owner code and signing secret are created in `%USERPROFILE%\.openjarvis\assistant\secrets.json`. Never share or upload that file.

Third-party libraries in `assistant/static/vendor` (highlight.js, KaTeX, Mermaid) keep their own licences.
