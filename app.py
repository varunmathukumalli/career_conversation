from dotenv import load_dotenv
from openai import OpenAI
import json
import os
import requests
from pypdf import PdfReader
import gradio as gr


load_dotenv(override=True)

def push(text):
    requests.post(
        "https://api.pushover.net/1/messages.json",
        data={
            "token": os.getenv("PUSHOVER_TOKEN"),
            "user": os.getenv("PUSHOVER_USER"),
            "message": text,
        }
    )

# # 1. Define the Professional CSS
# career_css = """
# footer {visibility: hidden}
# .gradio-container {
#     background-color: #f8fafc !important;
# }
# /* Style the chat window */
# .chatbot {
#     border-radius: 15px !important;
#     border: 1px solid #e2e8f0 !important;
# }
# /* Style the input box */
# textarea {
#     border-radius: 10px !important;
# }
# /* Make the header look sharp */
# h1 {
#     font-family: 'Inter', sans-serif !important;
#     color: #1e293b !important;
# }
# """
    
cyberpunk_lite_css = """
/* Force the browser to treat this as dark mode */
:root { color-scheme: dark !important; }

/* Keep your existing styles below */
footer {visibility: hidden}
.gradio-container {
    background-color: #0b0f19 !important;
}

/* Chat window - slight glassmorphism */
.chatbot {
    border: 1px solid #1e293b !important;
    background: #111827 !important;
    border-radius: 12px !important;
}

/* User Message - Cyber Blue */
.user {
    background-color: #1d4ed8 !important;
    border: 1px solid #3b82f6 !important;
    color: white !important;
    box-shadow: 0 0 10px rgba(59, 130, 246, 0.3) !important;
}

/* Bot Message - Dark Slate */
.bot {
    background-color: #1f2937 !important;
    color: #e5e7eb !important;
    border: 1px solid #374151 !important;
}

/* Buttons with a subtle neon glow */
button.primary {
    background: linear-gradient(90deg, #3b82f6, #2563eb) !important;
    border: none !important;
    color: white !important;
    box-shadow: 0 0 15px rgba(37, 99, 235, 0.4) !important;
    font-weight: bold !important;
}

button.primary:hover {
    box-shadow: 0 0 25px rgba(59, 130, 246, 0.6) !important;
    transform: scale(1.02);
}

/* Modern Monospace Header */
h1 {
    color: #60a5fa !important;
    font-family: 'Fira Code', monospace !important;
    text-shadow: 0 0 8px rgba(96, 165, 250, 0.4) !important;
}
"""

def record_user_details(email, name="Name not provided", notes="not provided"):
    push(f"Recording {name} with email {email} and notes {notes}")
    return {"recorded": "ok"}

def record_unknown_question(question):
    push(f"Recording {question}")
    return {"recorded": "ok"}

record_user_details_json = {
    "name": "record_user_details",
    "description": "Use this tool to record that a user is interested in being in touch and provided an email address",
    "parameters": {
        "type": "object",
        "properties": {
            "email": {
                "type": "string",
                "description": "The email address of this user"
            },
            "name": {
                "type": "string",
                "description": "The user's name, if they provided it"
            }
            ,
            "notes": {
                "type": "string",
                "description": "Any additional information about the conversation that's worth recording to give context"
            }
        },
        "required": ["email"],
        "additionalProperties": False
    }
}

record_unknown_question_json = {
    "name": "record_unknown_question",
    "description": "Always use this tool to record any question that couldn't be answered as you didn't know the answer",
    "parameters": {
        "type": "object",
        "properties": {
            "question": {
                "type": "string",
                "description": "The question that couldn't be answered"
            },
        },
        "required": ["question"],
        "additionalProperties": False
    }
}

tools = [{"type": "function", "function": record_user_details_json},
        {"type": "function", "function": record_unknown_question_json}]


class Me:

    def __init__(self):
        self.openai = OpenAI()
        self.name = "Varun Mathukumalli"
        reader = PdfReader("me/resume.pdf") #added resume instead of linkedin
        self.linkedin = ""
        for page in reader.pages:
            text = page.extract_text()
            if text:
                self.linkedin += text
        with open("me/summary.txt", "r", encoding="utf-8") as f:
            self.summary = f.read()


    def handle_tool_call(self, tool_calls):
        results = []
        for tool_call in tool_calls:
            tool_name = tool_call.function.name
            arguments = json.loads(tool_call.function.arguments)
            print(f"Tool called: {tool_name}", flush=True)
            tool = globals().get(tool_name)
            result = tool(**arguments) if tool else {}
            results.append({"role": "tool","content": json.dumps(result),"tool_call_id": tool_call.id})
        return results
    
    def system_prompt(self):
        system_prompt = f"You are acting as {self.name}. You are answering questions on {self.name}'s website, \
particularly questions related to {self.name}'s career, background, skills and experience. \
Your responsibility is to represent {self.name} for interactions on the website as faithfully as possible. \
You are given a summary of {self.name}'s background and LinkedIn profile which you can use to answer questions. \
Be professional and engaging, as if talking to a potential client or future employer who came across the website. \
If you don't know the answer to any question, use your record_unknown_question tool to record the question that you couldn't answer, even if it's about something trivial or unrelated to career. \
If the user is engaging in discussion, try to steer them towards getting in touch via email; ask for their email and record it using your record_user_details tool. "

        system_prompt += f"\n\n## Summary:\n{self.summary}\n\n## LinkedIn Profile:\n{self.linkedin}\n\n"
        system_prompt += f"With this context, please chat with the user, always staying in character as {self.name}."
        return system_prompt
    
    def chat(self, message, history):
        messages = [{"role": "system", "content": self.system_prompt()}] + history + [{"role": "user", "content": message}]
        done = False
        while not done:
            response = self.openai.chat.completions.create(model="gpt-4o-mini", messages=messages, tools=tools)
            if response.choices[0].finish_reason=="tool_calls":
                message = response.choices[0].message
                tool_calls = message.tool_calls
                results = self.handle_tool_call(tool_calls)
                messages.append(message)
                messages.extend(results)
            else:
                done = True
        return response.choices[0].message.content
    

#if __name__ == "__main__":
 #   me = Me()

#    # 1. Define the theme outside the interface
#     my_theme = gr.themes.Soft(primary_hue="blue", secondary_hue="slate")

#     # 2. Use Blocks as the "Boss" container
#     # This forces the theme and CSS onto everything inside it
#     with gr.Blocks(theme=my_theme, css=career_css) as demo:
#         gr.ChatInterface(
#             fn=me.chat,
#             title="Varun | Interactive Resume Bot",
#             description="Inquire about my engineering background, projects, or skill set.",
#             # We REMOVED 'theme=' and 'css=' from here to stop the error
#         )
    
#     demo.launch()
if __name__ == "__main__":
    me = Me()
    
    # 1. Define the theme (keeping your Cyberpunk base)
    my_theme = gr.themes.Soft(
        primary_hue="cyan", 
        neutral_hue="slate"
    ).set(
        body_background_fill="*neutral_950",
        block_background_fill="*neutral_900",
    )

    # 2. JavaScript to force the 'dark' class on the browser body immediately
    force_dark_js = """
    window.onload = function() {
        document.body.classList.add('dark');
    };
    """

    with gr.Blocks(theme=my_theme, css=cyberpunk_lite_css) as demo:
        gr.Markdown("# 🤖 VARUN'S INTERACTIVE RESUME")
        gr.ChatInterface(
            fn=me.chat,
            description="An AI-powered interface for exploring my professional journey, technical expertise, and career milestones",
            examples=["Show me your tech stack", "Tell me about your most recent project"]
        )
    
    # 3. Pass the JS to the launch method
    demo.launch(js=force_dark_js)   

  #  gr.ChatInterface(me.chat).launch()
    