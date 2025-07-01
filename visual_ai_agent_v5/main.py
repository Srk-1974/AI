import tkinter as tk
from tkinter import scrolledtext
import threading
import requests
import time

# MODEL SETTINGS
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3"  # Try qwen, llama3, phi, gemma etc.

# Streamed response reader
def ask_qwen_stream(prompt, update_callback):
    try:
        response = requests.post(
            OLLAMA_URL,
            json={"model": MODEL_NAME, "prompt": prompt, "stream": True},
            stream=True,
        )
        output = ""
        for line in response.iter_lines():
            if line:
                try:
                    data = eval(line.decode("utf-8"))
                    chunk = data.get("response", "")
                    output += chunk
                    update_callback(chunk)
                except Exception:
                    continue
        return output
    except Exception as e:
        update_callback(f"[Error] {e}")
        return ""

# GUI App class
class VisualAgentApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🧠 SRIRAM Visual AI Agent - Streaming Mode")
        self.root.geometry("820x520")
        self.root.configure(bg="#f0f4f7")
        self.root.resizable(False, False)

        self.setup_widgets()

    def setup_widgets(self):
        font_heading = ("Segoe UI", 16, "bold")
        font_label = ("Segoe UI", 12)
        font_text = ("Consolas", 11)

        tk.Label(self.root, text="🧠 SRIRAM Visual AI Agent", font=font_heading, bg="#f0f4f7", fg="#003366").pack(pady=10)

        tk.Label(self.root, text="Your Prompt:", font=font_label, bg="#f0f4f7").pack(anchor='w', padx=20)
        self.prompt_text = tk.Text(self.root, height=5, width=95, font=font_text, wrap=tk.WORD, bd=2, relief=tk.GROOVE)
        self.prompt_text.pack(padx=20, pady=(0, 10))

        self.run_button = tk.Button(self.root, text="▶️ Run Agent", font=font_label, bg="#0077cc", fg="white", width=20, command=self.start_agent_thread)
        self.run_button.pack(pady=5)
        self.run_button.bind("<Enter>", lambda e: self.run_button.config(bg="#005bbb"))
        self.run_button.bind("<Leave>", lambda e: self.run_button.config(bg="#0077cc"))

        self.status_label = tk.Label(self.root, text="", font=("Segoe UI", 10), bg="#f0f4f7", fg="#888888")
        self.status_label.pack()

        tk.Label(self.root, text="AI Response:", font=font_label, bg="#f0f4f7").pack(anchor='w', padx=20, pady=(10, 0))
        self.result_area = scrolledtext.ScrolledText(self.root, wrap=tk.WORD, width=95, height=13, font=font_text, state='disabled', bd=2, relief=tk.SUNKEN)
        self.result_area.pack(padx=20, pady=(0, 15))

        self.root.bind('<Return>', lambda e: self.start_agent_thread())

    def start_agent_thread(self):
        threading.Thread(target=self.run_agent, daemon=True).start()

    def run_agent(self):
        self.result_area.config(state='normal')
        self.result_area.delete("1.0", tk.END)
        self.result_area.config(state='disabled')
        self.run_button.config(state='disabled', text="⏳ Running...")
        self.status_label.config(text="Waiting for response...")

        prompt = self.prompt_text.get("1.0", tk.END).strip()
        if not prompt:
            self.update_result("[Info] Please enter a prompt.")
            self.reset_button()
            return

        start_time = time.time()

        def update_callback(chunk):
            self.result_area.config(state='normal')
            self.result_area.insert(tk.END, chunk)
            self.result_area.see(tk.END)
            self.result_area.config(state='disabled')

        ask_qwen_stream(prompt, update_callback)

        elapsed = round(time.time() - start_time, 2)
        self.status_label.config(text=f"Done in {elapsed} seconds.")
        self.reset_button()

    def reset_button(self):
        self.run_button.config(state='normal', text="▶️ Run Agent")

    def update_result(self, text):
        self.result_area.config(state='normal')
        self.result_area.delete('1.0', tk.END)
        self.result_area.insert(tk.END, text)
        self.result_area.config(state='disabled')

# Run the app
if __name__ == "__main__":
    root = tk.Tk()
    app = VisualAgentApp(root)
    root.mainloop()

