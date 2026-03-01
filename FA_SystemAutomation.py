import ollama
import json
import os
import shutil
from pathlib import Path
from datetime import datetime

# Safety: all operations are logged and can be dry-run with a --dry-run flag to prevent actual changes. 

OPERATION_LOG = []
DRY_RUN  = True  # Set to False to actually execute changes

# --- TOOLS ----
def list_directory(path: str) -> str:
    """List the contents of a directory."""
    try:
        p = Path(path)
        if not p.exists():
            return f"Error: Path '{path}' does not exist."
        
        items = []  
        for item in sorted(p.iterdir()):
            size = item.stat().st_size if item.is_file() else "-"
            modified = datetime.fromtimestamp(item.stat().st_mtime).strftime("%Y-%m-%d")
            kind = "FILE" if item.is_file() else "DIR"
            items.append(f"{kind} {item.name} ({size} bytes, modified {modified})")
        
        return f"Contents of {path} \n" + "\n".join(items)
    except Exception as e:
        return f"Error listing directory: {str(e)}"


def rename_file(args: str) -> str:
    """Expects 'old_path||new_path' format."""
    try:
        old, new = args.split("|||")
        old_path, new_path = Path(old.strip()), Path(new.strip())
        
        if not DRY_RUN:
            old_path.rename(new_path)
            return f"Renamed: {old_path.name} to {new_path.name}"
        else:
            return f"[DRY RUN] Would rename: {old_path.name} to {new_path.name}"
    except Exception as e:
        return f"Error renaming file: {str(e)}"

def move_file(args: str) -> str:
    """Expects 'source_path||destination_path' format."""
    try:
        src, dst_folder = args.split("|||")
        src_path = Path(src.strip())
        dst_dir = Path(dst_folder.strip())
        
        if not src_path.exists():
            return f"Error: Source '{src}' does not exist." 
        
        dst_dir.mkdir(parents=True, exist_ok=True)  # Ensure destination directory exists
        dst_path = dst_dir / src_path.name
        
        OPERATION_LOG.append(f"MOVE: {src_path} -> {dst_path}")
        if not DRY_RUN:
            shutil.move(str(src_path), str(dst_path))
            return f"Moved: {src_path.name} to {dst_path}"
        else:
            return f"[DRY RUN] Would move: {src_path.name} to {dst_path}"
    except Exception as e:
        return f"Error moving file: {str(e)}"
    

def create_folder(path: str) -> str:
    """Create a new folder at the specified path."""
    try:
        p = Path(path)
        OPERATION_LOG.append(f"CREATE DIR: {path}")
        if not DRY_RUN:
            p.mkdir(parents=True, exist_ok=True)
            return f"Created folder: {path}"
        else:
            return f"[DRY RUN] Would create folder: {path}"
    except Exception as e:
        return f"Error creating folder: {str(e)}"

def get_operation_log(_:str) -> str:
    """Return a log of all operations performed."""
    if OPERATION_LOG:
        return "Operations so far:\n" + "\n".join(f"  {op}" for op in OPERATION_LOG)
    else:
        return "No operations performed yet."


# --- TOOLS mapping --- 
TOOLS = {
    "list_directory": list_directory,
    "rename_file": rename_file,
    "move_file": move_file,
    "create_folder": create_folder,
    "get_operation_log": get_operation_log
}


TOOLS_DESCRIPTION = f"""
You are a file system organization agent. You help users organize, rename, and restructure files.

IMPORTANT RULES:
- Always list the directory FIRST before doing anything else
- Plan your operations before executing them — list what you intend to do
- Use rename_file and move_file one file at a time
- After all operations, call get_operation_log and summarize changes made
- You are in {'DRY RUN mode — no real changes will be made' if DRY_RUN else 'LIVE mode — changes are real'}

To use a tool, output ONLY a valid JSON object:
{{"tool": "tool_name", "input": "input string"}}

Available tools:
- list_directory(path): List contents of a directory
- rename_file(old_path|||new_path): Rename a file (use ||| to separate old and new path)
- move_file(source|||destination_folder): Move a file to a folder
- create_folder(path): Create a new directory
- get_operation_log(anything): See all operations performed so far

When done, respond in plain text with a summary of everything you did or would do.
"""


def run_file_agent(instructions: str, working_dir:str):
    messages =[
        {"role": "system", "content": TOOLS_DESCRIPTION},
        {
         "role": "user", 
         "content": f"Current working directory: {working_dir}\n\nInstructions: {instructions}"
        }
    ]
    
    for step in range(20):
        response = ollama.chat(
            model="gemma3:4b",
            messages=messages,
            options={"temperature": 0.1, "max_tokens": 500}
        )
        content = response["message"]["content"].strip()
        
        # Parse tool call
        try:
            clean = content
            if "```" in content:
                for part in content.split("```"):
                    part.strip().lstrip("json").strip()
                    try:
                        json.loads(part)    
                        clean = part.strip()
                        break   
                    except:
                        continue
            
            call = json.loads(clean)
            tool, inp = call["tools"], call["input"]
            print(f"[Step {step+1}] {tool}({inp[:60]!r})")
            
            result = TOOLS[tool](inp)
            print(f"  -> {result[:100]!r}")
            
            messages.append({"role": "assistant", "content": content})
            messages.append({"role": "user", "content": result})
        except Exception as e:
            print(f"Error parsing response or executing tool: {str(e)}")
            break

if __name__ == "__main__":
    print(f"Mode: {'DRY RUN (preview only)' if DRY_RUN else 'LIVE (real changes)'}")
    folder = input("Folder to organize: ").strip()
    instruction = input("Instruction: ").strip()
    run_file_agent(instruction, folder)