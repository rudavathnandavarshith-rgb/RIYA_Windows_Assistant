
import os
import threading
import queue
import customtkinter as ctk

from pi.assistant import RIYA


class RIYAApp:
    def __init__(self, root):
        self.root = root
        self.root.title("RIYA - Personal AI Assistant")
        self.root.geometry("900x620")
        self.root.minsize(700, 500)

        self.messages = queue.Queue()
        self.stop_event = threading.Event()
        self.worker = None
        self.assistant = None

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.root.configure(fg_color="#10131C")

        title = ctk.CTkLabel(
            root, text="RIYA",
            font=("Segoe UI", 38, "bold"),
            text_color="#65C8FF"
        )
        title.pack(pady=(25, 0))

        subtitle = ctk.CTkLabel(
            root, text="YOUR PERSONAL AI ASSISTANT",
            font=("Segoe UI", 12),
            text_color="#AAB4C5"
        )
        subtitle.pack(pady=(0, 15))

        self.status = ctk.CTkLabel(
            root, text="● RIYA is ready",
            font=("Segoe UI", 14),
            text_color="#65D6A5"
        )
        self.status.pack(pady=10)

        self.chat = ctk.CTkTextbox(
            root, corner_radius=15,
            font=("Segoe UI", 14),
            wrap="word",
            fg_color="#191F2D",
            text_color="#E8EDF5"
        )
        self.chat.pack(fill="both", expand=True, padx=25, pady=15)
        self.chat.configure(state="disabled")

        buttons = ctk.CTkFrame(root, fg_color="transparent")
        buttons.pack(pady=(5, 25))

        self.start_button = ctk.CTkButton(
            buttons, text="Start Listening",
            width=180, height=45,
            command=self.start_listening
        )
        self.start_button.pack(side="left", padx=10)

        self.stop_button = ctk.CTkButton(
            buttons, text="Stop Listening",
            width=180, height=45,
            fg_color="#A33D4B",
            hover_color="#822E3B",
            command=self.stop_listening,
            state="disabled"
        )
        self.stop_button.pack(side="left", padx=10)

        self.add_message("RIYA", "Welcome! Press Start Listening to begin.")
        self.root.after(100, self.process_messages)
        self.root.protocol("WM_DELETE_WINDOW", self.close_app)

    def add_message(self, speaker, message):
        self.chat.configure(state="normal")
        self.chat.insert("end", f"{speaker}: {message}\n\n")
        self.chat.see("end")
        self.chat.configure(state="disabled")

    def start_listening(self):
        if self.worker and self.worker.is_alive():
            return

        if not os.getenv("GROQ_API_KEY"):
            self.add_message("RIYA", "GROQ_API_KEY is not set.")
            return

        try:
            self.assistant = RIYA()
        except Exception as exc:
            self.add_message("Error", str(exc))
            return

        self.stop_event.clear()
        self.start_button.configure(state="disabled")
        self.stop_button.configure(state="normal")
        self.status.configure(text="● RIYA is starting...")

        self.worker = threading.Thread(
            target=self.voice_loop, daemon=True
        )
        self.worker.start()

    def stop_listening(self):
        self.stop_event.set()
        self.status.configure(text="● Stopping RIYA...")
        self.add_message("RIYA", "Stopping listening...")

    def voice_loop(self):
        try:
            self.messages.put(("status", "RIYA is listening..."))
            self.assistant.speak(
                "Welcome back, Boss. RIYA is ready to assist you."
            )

            while not self.stop_event.is_set():
                try:
                    user_text = self.assistant.listen()
                except Exception as exc:
                    self.messages.put(("log", ("Microphone error", str(exc))))
                    continue

                if self.stop_event.is_set():
                    break

                if not user_text:
                    continue

                self.messages.put(("log", ("Boss", user_text)))

                if user_text.lower().strip() in (
                    "goodbye riya", "exit", "quit", "stop riya"
                ):
                    answer = "Goodbye, Boss. Have a great day!"
                    self.messages.put(("log", ("RIYA", answer)))
                    self.assistant.speak(answer)
                    break

                try:
                    answer = self.assistant.ask(user_text)
                except Exception as exc:
                    answer = (
                        f"Sorry, Boss. I encountered an error: "
                        f"{type(exc).__name__}: {exc}"
                    )

                self.messages.put(("log", ("RIYA", answer)))
                self.assistant.speak(answer)

        except Exception as exc:
            self.messages.put(("log", ("Error", str(exc))))
        finally:
            self.messages.put(("finished", None))

    def process_messages(self):
        try:
            while True:
                kind, data = self.messages.get_nowait()

                if kind == "log":
                    self.add_message(data[0], data[1])
                elif kind == "status":
                    self.status.configure(text=f"● {data}")
                elif kind == "finished":
                    self.start_button.configure(state="normal")
                    self.stop_button.configure(state="disabled")
                    self.status.configure(text="● RIYA is ready")

        except queue.Empty:
            pass

        self.root.after(100, self.process_messages)

    def close_app(self):
        self.stop_event.set()
        self.root.destroy()


if __name__ == "__main__":
    root = ctk.CTk()
    app = RIYAApp(root)
    root.mainloop()
