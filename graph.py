from langgraph.graph import END, START, StateGraph
from langgraph.types import Send, interrupt, Command
from langgraph.checkpoint.memory import InMemorySaver
from typing import TypedDict
import subprocess
from openai import OpenAI
import textwrap
from langchain.chat_models import init_chat_model
from typing_extensions import Annotated
import operator
from google import genai
from google.genai import types
from pathlib import Path
import json

import base64
from PIL import Image
from io import BytesIO

# CONSTANTS
OPENAI_GPT5_NANO = "openai:gpt-5-nano"
OPENAI_WHISPER = "whisper-1"
# OPENAI_IMAGE="gpt-image-1-mini"
GOOGOLE_IMAGE_NANO_BANANA = "gemini-2.5-flash-image"
GOOGOLE_IMAGE_GEN = "imagen-4.0-fast-generate-001"
CHUNK_SIZE = 300


llm = init_chat_model(OPENAI_GPT5_NANO)


class State(TypedDict):
    video_file: str
    audio_file: str
    transcription: str
    summaries: Annotated[list[str], operator.add]
    thumbnail_prompts: Annotated[list[str], operator.add]
    thumbnail_sketches: Annotated[list[str], operator.add]
    final_summary: str
    user_feedback: str
    chosen_prompt: str
    chosen_num: int


def extract_audio(state: State) -> State:
    # ffmpeg
    # Extract filename from path and change extension
    input_path = Path(state["video_file"])
    output_filename = input_path.stem + ".mp3"
    output_file = f"./data/output/{output_filename}"

    command = [
        "ffmpeg",
        "-i",
        state["video_file"],
        "-filter:a",
        "atempo=2.0",
        "-y", # file overwriting
        output_file,
    ]
    subprocess.run(command)
    return {
        "audio_file": output_file,
    }


def transcribe_audio(state: State) -> State:
    # use audio file STT
    client = OpenAI()
    with open(state["audio_file"], "rb") as audio_file:
        transcription = client.audio.transcriptions.create(
            model=OPENAI_WHISPER,
            response_format="text",
            file=audio_file,
            language="en",
            # Hints to LLMs.
            # prompt="Netherlands, Rotterdam, Amsterdam, The Hage",
        )
        return {
            "transcription": transcription,
        }


# dispatch_function
def dispatch_summarizers(state: State) -> list[Send]:
    transcription = state["transcription"]
    chunks = []
    for i, chunk in enumerate(textwrap.wrap(transcription, CHUNK_SIZE)):
        chunks.append({"id": i + 1, "chunk": chunk})
    return [Send("summarize_chunk", chunk) for chunk in chunks]


def summarize_chunk(chunk):
    chunk_id = chunk["id"]
    chunk = chunk["chunk"]

    response = llm.invoke(
        f"""
        Please summarize the following text.

        Text: {chunk}
        """
    )
    summary = f"[Chunk {chunk_id}] {response.content}"
    return {
        "summaries": [summary],
    }


def mega_summary(state: State):

    all_summaries = "\n".join(state["summaries"])

    prompt = f"""
        You are given multiple summaries of different chunks from a video transcription.

        Please create a comprehensive final summary that combines all the key points.

        Individual summaries:

        {all_summaries}
    """

    response = llm.invoke(prompt)

    return {
        "final_summary": response.content,
    }


# dispatch_function
def dispatch_artists(state: State) -> list[Send]:
    return [
        Send(
            "generate_thumbnails",
            {
                "id": i,
                "summary": state["final_summary"],
            },
        )
        for i in [1, 2, 3]
    ]


def generate_thumbnails(args):
    concept_id = args["id"]
    summary = args["summary"]

    prompt = f"""
    Based on this video summary, create a detailed visual prompt for a YouTube thumbnail. keep under 480 tokens.

    Create a detailed prompt for generating a thumbnail image that would attract viewers. Include:
        - Main visual elements
        - Color scheme
        - Text overlay suggestions
        - Overall composition
    
    Summary: {summary}
    """

    response = llm.invoke(prompt)

    thumbnail_prompt = response.content

    # # Image Generation - OPENAI
    # client = OpenAI()
    # result = client.images.generate(
    #     model=OPENAI_IMAGE,
    #     prompt=thumbnail_prompt,
    #     quality="low",
    #     moderation="low",
    #     size="auto",
    # )
    # # GPT의 이미지는 base64로 로드된다.
    # image_bytes = base64.b64decode(result.data[0].b64_json)

    # filename = f"thumbnail_{concept_id}.png"

    # with open(filename, "wb") as file:
    #     file.write(image_bytes)

    filename = f"thumbnail_{concept_id}.png"

    client = genai.Client()

    prompt = thumbnail_prompt

    response = client.models.generate_images(
        model=GOOGOLE_IMAGE_GEN,
        prompt=prompt,
        config=types.GenerateImagesConfig(
            number_of_images=1,
            aspect_ratio="16:9",
        ),
    )

    for generated_image in response.generated_images:
        generated_image.image.save(f"./data/output/{filename}")

    return {
        "thumbnail_prompts": [thumbnail_prompt],
        "thumbnail_sketches": [filename],
    }


def human_feedback(state: State):

    chosen_prompt = interrupt("Which thumbnail do you like the most?")
    user_feedback = interrupt(
        "Provide any feedback or changes you'd like for the final thumbnail."
    )

    answer = {"chosen_prompt": chosen_prompt, "user_feedback": user_feedback}

    print(f"answer = {answer}")

    return {
        "user_feedback": answer["user_feedback"],
        "chosen_prompt": state["thumbnail_prompts"][answer["chosen_prompt"] - 1],
        "chosen_num": answer["chosen_prompt"],
    }


# Using Google Image GEN
def generate_hd_thumbnail(state: State):

    chosen_prompt = state["chosen_prompt"]
    user_feedback = state["user_feedback"]
    chosen_num = state["chosen_num"]

    prompt = f"""
    You are a professional YouTube thumbnail designer. Take this original thumbnail prompt and create an enhanced version that incorporates the user's specific feedback.
    Keep it under 480 tokens.

    ORIGINAL PROMPT:
    {chosen_prompt}

    USER FEEDBACK TO INCORPORATE:
    {user_feedback}

    Create an enhanced prompt that:
        1. Maintains the core concept from the original prompt
        2. Specifically addresses and implements the user's feedback requests
        3. Adds professional YouTube thumbnail specifications:
            - High contrast and bold visual elements
            - Clear focal points that draw the eye
            - Professional lighting and composition
            - Optimal text placement and readability with generous padding from edges
            - Colors that pop and grab attention
            - Elements that work well at small thumbnail sizes
            - IMPORTANT: Always ensure adequate white space/padding between any text and the image borders
    """

    response = llm.invoke(prompt)

    final_thumbnail_prompt = response.content

    # Read image from data/output
    image = Image.open(f"./data/output/thumbnail_{chosen_num}.png")

    # IMAGE GENERATION
    client = genai.Client()

    response = client.models.generate_content(
        model=GOOGOLE_IMAGE_NANO_BANANA,
        contents=[final_thumbnail_prompt, image],
    )

    for part in response.parts:
        if part.text is not None:
            print(part.text)
        elif part.inline_data is not None:
            image = part.as_image()
            image.save("./data/output/thumbnail_final.png")


graph_builder = StateGraph(State)

graph_builder.add_node("extract_audio", extract_audio)
graph_builder.add_node("transcribe_audio", transcribe_audio)
graph_builder.add_node("summarize_chunk", summarize_chunk)
graph_builder.add_node("mega_summary", mega_summary)
graph_builder.add_node("dispatch_artists", dispatch_artists)
graph_builder.add_node("generate_thumbnails", generate_thumbnails)
graph_builder.add_node("human_feedback", human_feedback)
graph_builder.add_node("generate_hd_thumbnail", generate_hd_thumbnail)

graph_builder.add_edge(START, "extract_audio")
graph_builder.add_edge("extract_audio", "transcribe_audio")
graph_builder.add_conditional_edges(
    "transcribe_audio", dispatch_summarizers, ["summarize_chunk"]
)
graph_builder.add_edge("summarize_chunk", "mega_summary")
graph_builder.add_conditional_edges(
    "mega_summary", dispatch_artists, ["generate_thumbnails"]
)
graph_builder.add_edge("generate_thumbnails", "human_feedback")
graph_builder.add_edge("human_feedback", "generate_hd_thumbnail")
graph_builder.add_edge("generate_hd_thumbnail", END)

graph = graph_builder.compile(name="mr_thumbs")