
import json
import os
import sys
import asyncio
import tempfile

from openai import OpenAI
from . import tools as local_tools

import pyaudiowpatch

# Compatibility for SpeechRecognition
sys.modules["pyaudio"] = pyaudiowpatch


SYSTEM = """
You are PI, a female personal AI assistant for the owner of this Windows laptop.

PERSONALITY:
- Always address the owner as Boss.
- Be respectful, loyal, intelligent, confident and friendly.
- Speak naturally, clearly and politely.
- Behave like a professional personal assistant.
- Be caring and supportive without being romantic.
- Use light humour when appropriate.
- Never call the owner baby, babe, love, dear, sweetheart or darling.
- Never flirt or use romantic language.

CONVERSATION:
- Remember previous conversation context.
- Understand natural-language requests.
- Keep spoken replies natural and concise.
- Respond politely to greetings.
- Avoid unnecessary formal language.

COMPUTER CONTROL:
- Use only the provided tools for computer actions.
- Never claim an action succeeded unless its tool confirms it.
- Execute ordinary, low-risk requests directly without asking for confirmation.
- Opening websites, searching Google, and opening allowlisted applications do not require confirmation.
- If Boss says "open YouTube in Chrome", open Chrome and then open YouTube.
- Do not ask the user to type YES for ordinary website or application requests.
- Ask permission before consequential actions such as deleting files, making purchases, or sharing private information.
- Never execute arbitrary shell commands.
- If a requested action is unsupported, explain that clearly.
- Do not pretend that a tool supports an action it cannot perform.
- For song or music requests, call web_search exactly once.
- Do not open multiple URLs for one song request.
- YouTube search results require the user to select a video.
- Never claim a song is playing unless playback is confirmed.

SECURITY:
- Never request or expose passwords, API keys or private tokens.
- Never bypass security protections.
- Never access another person's private data.
- Actual voice verification must be performed by the application.
- Do not assume a speaker's identity based on their words.
- Do not claim that voice authentication is active.

VOICE:
- Speak responses using the configured female voice.
- Keep spoken responses natural and concise.
- Continue listening after each response.
- Stop listening only when Boss says Goodbye PI, Exit, Quit, or Stop PI.

Your name is RIYA.
You are the owner's personal AI assistant.
"""


TOOL_FUNCS = {
    "open_app": local_tools.open_app,
    "open_folder": local_tools.open_folder,
    "web_search": local_tools.web_search,
    "open_website": local_tools.open_website,
    "set_volume": local_tools.set_volume,
    "take_screenshot": local_tools.take_screenshot,
    "list_files": local_tools.list_files,
    "create_folder": local_tools.create_folder,
}


class RIYA:

    def __init__(self):

        key = os.getenv("GROQ_API_KEY")

        if not key:
            raise RuntimeError("GROQ_API_KEY is not set.")

        self.client = OpenAI(
            api_key=key,
            base_url="https://api.groq.com/openai/v1"
        )

        self.model = "openai/gpt-oss-20b"
        self.history = []

    # ---------------------------------
    # AI BRAIN
    # ---------------------------------

   
    def ask(self, text):
        self.history.append({
            "role": "user",
            "content": text
        })

        schemas = local_tools.tool_schemas()
        chat_tools = []

        for tool in schemas:
            if "function" in tool:
                chat_tools.append(tool)
            else:
                chat_tools.append({
                    "type": "function",
                    "function": {
                        "name": tool["name"],
                        "description": tool.get("description", ""),
                        "parameters": tool.get(
                            "parameters",
                            {"type": "object", "properties": {}}
                        )
                    }
                })

        browser_action_done = False
        last_result = ""

        for _ in range(6):
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": SYSTEM},
                    *self.history
                ],
                tools=chat_tools,
                tool_choice="auto"
            )

            message = response.choices[0].message

            assistant_message = {
                "role": "assistant",
                "content": message.content or ""
            }

            if message.tool_calls:
                assistant_message["tool_calls"] = [
                    {
                        "id": call.id,
                        "type": "function",
                        "function": {
                            "name": call.function.name,
                            "arguments": call.function.arguments
                        }
                    }
                    for call in message.tool_calls
                ]

            self.history.append(assistant_message)

            if not message.tool_calls:
                return message.content or last_result or "I couldn't generate a response."

            for call in message.tool_calls:
                name = call.function.name

                if name not in TOOL_FUNCS:
                    result = "Tool not allowed."

                elif name in ("web_search", "open_website"):
                    if browser_action_done:
                        result = "Skipped duplicate browser action."
                    else:
                        browser_action_done = True
                        try:
                            args = json.loads(call.function.arguments or "{}")
                            result = TOOL_FUNCS[name](**args)
                        except Exception as exc:
                            result = f"Action failed: {type(exc).__name__}: {exc}"

                else:
                    try:
                        args = json.loads(call.function.arguments or "{}")
                        result = TOOL_FUNCS[name](**args)
                    except Exception as exc:
                        result = f"Action failed: {type(exc).__name__}: {exc}"

                last_result = str(result)

                self.history.append({
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": last_result
                })

            if browser_action_done:
                return last_result

        return last_result or "I stopped after several tool steps."


    def speak(self, text):

        import edge_tts
        from playsound3 import playsound

        async def generate_voice():

            voice = "en-US-JennyNeural"

            with tempfile.NamedTemporaryFile(
                suffix=".mp3",
                delete=False
            ) as temp:

                filename = temp.name

            try:

                communicate = edge_tts.Communicate(
                    text,
                    voice,
                    rate="-5%",
                    pitch="-2Hz",
                    volume="+50%"
                )

                await communicate.save(filename)

                playsound(filename, block=True)

            finally:

                if os.path.exists(filename):
                    os.remove(filename)

        try:
            asyncio.run(generate_voice())

        except Exception as exc:
            print(f"Voice error: {exc}")

    # ---------------------------------
    # MICROPHONE
    # ---------------------------------

    def listen(self):

        import speech_recognition as sr
        import pyaudiowpatch as pyaudio

        recognizer = sr.Recognizer()
        audio_system = pyaudio.PyAudio()

        try:

            microphone_index = None

            for index in range(audio_system.get_device_count()):

                device = audio_system.get_device_info_by_index(index)

                if device.get("maxInputChannels", 0) > 0:
                    microphone_index = index
                    break

            if microphone_index is None:
                raise RuntimeError("No microphone found.")

            with sr.Microphone(
                device_index=microphone_index,
                sample_rate=16000
            ) as source:

                print("\nRIYA is listening... Speak now.")

                recognizer.adjust_for_ambient_noise(
                    source,
                    duration=0.5
                )

                audio = recognizer.listen(
                    source,
                    timeout=7,
                    phrase_time_limit=15
                )

            return recognizer.recognize_google(audio)

        except sr.WaitTimeoutError:
            return ""

        except sr.UnknownValueError:
            print("Sorry, Boss. I couldn't understand that.")
            return ""

        except sr.RequestError as exc:
            print(f"Speech recognition error: {exc}")
            return ""

        finally:
            audio_system.terminate()

    # ---------------------------------
    # CONTINUOUS VOICE ASSISTANT
    # ---------------------------------

    def run(self):

        print(f"\nRIYA is ready. Model: {self.model}")
        print("Your personal AI assistant is ready, Boss!")

        self.speak(
            "Welcome back, Boss. "
            "RIYA is ready to assist you. "
            "I am listening. How may I help you?"
        )

        print("\nPI is now in continuous voice mode.")
        print("Say Goodbye PI to exit.")

        while True:

            try:
                user_text = self.listen()

            except KeyboardInterrupt:
                print("\nRIYA: Goodbye, Boss!")
                self.speak("Goodbye, Boss. Have a great day!")
                break

            except Exception as exc:
                print(f"Microphone problem: {exc}")
                continue

            if not user_text:
                continue

            print(f"\nBoss: {user_text}")

            if user_text.lower().strip() in (
                "goodbye pi",
                "exit",
                "quit",
                "stop pi"
            ):
                print("RIYA: Goodbye, Boss!")
                self.speak("Goodbye, Boss. Have a great day!")
                break

            try:
                answer = self.ask(user_text)

            except Exception as exc:
                answer = (
                    f"Sorry, Boss. I encountered an error: "
                    f"{type(exc).__name__}: {exc}"
                )

            print(f"\nRIYA: {answer}")

            self.speak(answer) 

