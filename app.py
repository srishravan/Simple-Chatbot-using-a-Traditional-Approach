"""
Simple Traditional Chatbot - University of the Cumberlands
"""

from aiohttp import web
from botbuilder.core import (
    BotFrameworkAdapterSettings,
    BotFrameworkAdapter,
    TurnContext,
    ActivityHandler,
    MessageFactory,
)
from botbuilder.schema import Activity

# ====================== BOT CONFIGURATION ======================

SETTINGS = BotFrameworkAdapterSettings("", "")
ADAPTER = BotFrameworkAdapter(SETTINGS)

# ====================== MAIN CHATBOT LOGIC ======================

class SimpleChatbot(ActivityHandler):

    async def on_message_activity(self, turn_context: TurnContext):

        text = (
            turn_context.activity.text.lower().strip()
            if turn_context.activity.text
            else ""
        )

        if text in ["hi", "hello", "hey"]:
            response = "Hello! Welcome to SHRAVAN's Traditional Chatbot 👋"

        elif any(
            word in text
            for word in [
                "capability",
                "can you",
                "help",
                "features",
                "what can you do",
            ]
        ):

            response = """I can do the following:
• Greet you
• Show my capabilities
• Tell jokes
• Perform simple math (e.g. 12 * 5)
• Talk about weather
• Say goodbye

Try typing: capabilities, joke, or 25+8"""

        elif "how are you" in text:
            response = "I'm doing great, thank you! How about you?"

        elif "joke" in text:
            response = (
                "Why do programmers prefer dark mode? "
                "Because light attracts bugs! 😂"
            )

        elif "weather" in text:
            response = (
                "I don't have real-time weather data yet, "
                "but I hope the weather is nice where you are!"
            )

        elif any(op in text for op in ["+", "-", "*", "/"]) and any(
            c.isdigit() for c in text
        ):

            try:
                result = eval(text)
                response = f"The answer is: {result}"

            except:
                response = "I can do simple math! Example: 15*4"

        elif text in ["bye", "goodbye", "exit", "see you"]:
            response = "Goodbye! It was nice chatting with you 😊"

        else:
            response = (
                f"You said: '{turn_context.activity.text}'\n"
                "I'm a rule-based chatbot. Try typing 'capabilities'!"
            )

        await turn_context.send_activity(
            MessageFactory.text(response)
        )

    async def on_members_added_activity(
        self, members_added, turn_context: TurnContext
    ):

        for member in members_added:
            if member.id != turn_context.activity.recipient.id:
                await turn_context.send_activity(
                    "Hello! I'm a simple traditional chatbot.\n"
                    "Type 'capabilities' to see what I can do."
                )

# ====================== BOT INSTANCE ======================

BOT = SimpleChatbot()

# ====================== MESSAGE HANDLER ======================

async def messages(req: web.Request):

    if "application/json" not in req.headers.get("Content-Type", ""):
        return web.Response(status=415)

    body = await req.json()

    activity = Activity().deserialize(body)

    auth_header = req.headers.get("Authorization", "")

    response = await ADAPTER.process_activity(
        activity,
        auth_header,
        BOT.on_turn,
    )

    if response:
        return web.json_response(
            data=response.body,
            status=response.status,
        )

    return web.Response(status=201)

# ====================== START APPLICATION ======================

APP = web.Application()
APP.router.add_post("/api/messages", messages)

if __name__ == "__main__":

    print("🚀 Chatbot is running at http://localhost:3978")
    print("Connect Emulator to → http://localhost:3978/api/messages")

    web.run_app(APP, host="localhost", port=3978)
