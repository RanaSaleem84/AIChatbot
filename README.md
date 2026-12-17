# Local AI Chatbot

A chatbot that runs entirely on your own computer. It uses [Ollama](https://ollama.com) to run the language models and [Chainlit](https://chainlit.io) for the chat interface. No API keys, no usage fees, and your conversations never leave your machine.

## Features

- **Chat with memory:** each browser chat keeps its own conversation history, so follow-up questions work.
- **Streaming replies:** answers appear word by word instead of all at once.
- **Model picker:** switch between installed models from the settings panel in the chat window.
- **Image input:** attach an image and ask about it (for example, extracting an equation as LaTeX) when a vision-capable model is selected.
- **Thinking panel:** reasoning models show their step-by-step thinking in a collapsible block, separate from the final answer.
- **Error handling:** if Ollama is not running or a model fails, the app shows a clear message and stays usable.

## Design choices
- **Lightweight default:** chats start with `deepseek-r1:1.5b`.
- **Automatic vision model:** when an image is attached, that message goes to `qwen3.5:2b`.
- **Images are not kept in memory:** this keeps later requests small. To ask about an image again, attach it again.

## Requirements

- **Python 3.10 to 3.13.** Python 3.14 and newer are not supported by the Chainlit version used here.
- **Ollama**, installed and running: https://ollama.com/download
- Models pulled with Ollama:

```bash
ollama pull llama3.2
ollama pull qwen3.5:2b
ollama pull deepseek-r1:1.5b
```

The first model in the list is a general text model, and the other two can show their reasoning. To check what a model supports, run `ollama show <model>` and look under **Capabilities** (`vision` for images, `thinking` for reasoning).

## Setup

```bash
git clone <your-repo-url>
cd AIChatbot

python3 -m venv venv
source venv/bin/activate        # Windows (PowerShell): venv\Scripts\activate

pip install -r requirements.txt
```

## Run

Make sure Ollama is running, then start the app:

```bash
chainlit run app.py -w
```

Open the address shown in the terminal, usually http://localhost:8000. The `-w` flag reloads the app automatically when you edit `app.py`.

## Usage

1. Pick a model from the settings icon next to the message box.
2. Type a message and press Enter.
3. To ask about an image, select a vision-capable model, attach the image with the paperclip, and type your question.

## Configuration

Both settings are near the top of `app.py`:

- **Model list:** the names offered in the dropdown. Each name must match what `ollama list` shows exactly.
- **`THINKING_MODELS`:** the models that support reasoning output. Thinking is only requested for models in this set, because Ollama rejects it for models that do not support it.

The system prompt, which sets the assistant's behavior, is created in the chat-start handler of `app.py`.

## Troubleshooting

- **"All connection attempts failed":** Ollama is not running. Start it (`ollama serve`, or `sudo systemctl start ollama` on Linux) and try again.
- **"model not found":** the model is not pulled. Run `ollama pull <model>` and check the name with `ollama list`.
- **A 400 error when thinking is on:** the selected model does not support thinking, so remove it from `THINKING_MODELS`.
- **Windows blocks Chainlit with "Application Control policy has blocked this file":** a dependency's compiled file is blocked by Windows security. Running the project in WSL (Ubuntu) avoids it. Install Ollama inside WSL and follow the same setup steps there.
- **Slow replies:** small models on a CPU can generate only a few words per second. A smaller model or a machine with a GPU will be faster.

## Project structure

```
AIchatbot/
├── app.py              # the whole app: UI handlers and model calls
├── requirements.txt    # Python dependencies
└── README.md
```

## How it works

Language models have no memory between calls. The app keeps a list of messages (system prompt, user messages, assistant replies) for each chat and sends the whole list to the model on every turn. Ollama runs the model and streams the reply back, and Chainlit displays it as it arrives.
