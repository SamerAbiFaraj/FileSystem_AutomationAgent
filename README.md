# File System Automation Agent

This repository contains a simple Python script (`FA_SystemAutomation.py`) that wraps an LLM-based "file system organization agent".  The agent can list directories, rename/move files, create folders, and keep a log of planned operations.  It is intended for automating common file system tasks while providing a safe dry-run mode.

---

## 🛠️ Features

- **List directory contents** including file size, modification date, and type.
- **Rename files** using an `old_path|||new_path` format.
- **Move files** into target directories, creating the destination if needed.
- **Create folders** recursively.
- **Operation logging** to review what actions were or would be taken.
- **Dry‑run mode** by default to prevent accidental changes.
- Backed by an Ollama LLM (`gemma3:4b`) for natural‑language instructions.

---

## 📦 Installation

1. **Python 3.10+** is required (the script uses `pathlib` and f-strings).
2. Install dependencies in your environment:

   ```powershell
   python -m pip install ollama
   ```

   The `ollama` package is used to communicate with a locally running Ollama model server.
3. Ensure an Ollama backend is running and the `gemma3:4b` model (or whichever model you prefer) is available.

---

## 🚀 Usage

1. Open a terminal in the project folder.
2. Run the script:

   ```powershell
   python .\FA_SystemAutomation.py
   ```

3. When prompted:
   - **Folder to organize:** enter a local path you want the agent to operate in.
   - **Instruction:** provide natural language directions, e.g. "Move all `.txt` files to a `text` folder." or "Rename `foo.txt` to `bar.txt`."

4. The agent will run in **dry‑run mode** by default, printing actions it *would* take.  To perform real changes, edit the `DRY_RUN` variable at the top of the script and set it to `False`.

5. After the conversation completes, the script will exit and you can inspect `OPERATION_LOG` inside the agent logic for a summary.

---

## ⚠️ Safety & Notes

- The script is intentionally simple and not hardened for adversarial input.  Always review operations in dry run before switching to live mode.
- The folder you specify is not automatically scanned; the agent will only act based on its conversation with the LLM, which may require a `list_directory` call.
- The agent will attempt up to 20 conversation steps before stopping.

---

## 🧪 Extending

You can add more tools by defining new functions and registering them in the `TOOLS` dictionary.  The `TOOLS_DESCRIPTION` string should also be updated to inform the LLM.

For more advanced automation, consider connecting the tool to other local models or customizing prompts.

---

## 📄 License

This code is provided as-is for learning purposes.

---

*Created March 2026*