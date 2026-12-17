from chainlit.input_widget import Select
import chainlit as cl 
import ollama

THINKING_MODELS = {"qwen3.5:2b", "deepseek-r1:1.5b"}
MODELS = ["llama3.2:latest", "qwen3.5:2b", "deepseek-r1:1.5b"]
DEFAULT = MODELS.index("deepseek-r1:1.5b")
VISION_MODEL = "qwen3.5:2b"

@cl.on_settings_update
async def modelselecter(settings):
    cl.user_session.set("model", settings["model"])
@cl.on_chat_start
async def start():
    await cl.ChatSettings([Select(label="Model", id = "model", values= MODELS, initial_index = DEFAULT)]).send()
    cl.user_session.set("model", MODELS[DEFAULT])
    cl.user_session.set("history", [{"role": "system", "content":"you are helpfull assistant. answer in short"}])

@cl.on_message
async def main(message: cl.Message ):
    model = cl.user_session.get("model")
    history = cl.user_session.get("history")
    images=[el.path for el in message.elements if el.mime and el.mime.startswith("image")]
    status = None
    if images and model != VISION_MODEL:
        model = VISION_MODEL
        status = cl.Message(content=f"⏳ Using {model} to read the image. This can take a while...")
        await status.send()

    user_msg = {"role": "user", "content": message.content}
    if images:
        user_msg["images"] = images
    history.append(user_msg)
    try:
        client = ollama.AsyncClient() 
        msg = cl.Message(content="")
        full_reply=""
        response = await client.chat(model = model, messages= history, stream = True, think = model in THINKING_MODELS)
        thinking_step = None
        async for chunk in response:
            thought = chunk.message.thinking
            piece = chunk.message.content
            if status and (thought or piece):
                await status.remove()
                status = None
            if thought:
                if thinking_step is None:
                    thinking_step = cl.Step(name = "thinking")
                    await thinking_step.send()
                await thinking_step.stream_token(thought)
            if piece:
                full_reply+= piece
                await msg.stream_token(piece)
        if thinking_step:
            await thinking_step.update()
        await msg.send() 
        history.append({"role": "assistant", "content" : full_reply})
        user_msg.pop("images", None)

    except Exception as e:
        history.pop()
        await cl.Message(content=f"Sorry, something went wrong. Error: {e}" ).send()
