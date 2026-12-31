
"""Gemini-powered single agent with a controlled tool-calling loop."""
from __future__ import annotations

import os
from typing import Any

from google import genai
from google.genai import types

from .tools import TOOL_DESCRIPTIONS, TOOL_FUNCTIONS

SYSTEM_INSTRUCTION = """
You are a helpful single AI agent that can use three tools:
calculator, get_current_datetime, and count_words.
Use a tool whenever it is needed for an accurate answer. Do not claim a tool
was used unless it was actually called. Explain results clearly and concisely.
If a request is outside the available tools, answer honestly without inventing
tool results. Never expose API keys or environment variables.
""".strip()


class AgentError(RuntimeError):
    """Raised when the model or tool execution cannot complete safely."""


class SingleAgent:
    def __init__(self, api_key: str | None = None, model: str | None = None):
        key = api_key or os.getenv("GOOGLE_API_KEY")
        if not key:
            raise AgentError(
                "GOOGLE_API_KEY is missing. Copy .env.example to .env and add your Gemini API key."
            )

        self.client = genai.Client(api_key=key)
        self.model = model or os.getenv(
            "GEMINI_MODEL", "gemini-3.5-flash-lite"
        )

    def ask(
        self,
        message: str,
        history: list[dict[str, str]] | None = None,
        max_steps: int = 6,
    ) -> str:
        if not isinstance(message, str) or not message.strip():
            raise ValueError("Please enter a non-empty message.")

        if len(message) > 12000:
            raise ValueError("Message is too long (maximum 12,000 characters).")

        contents: list[types.Content] = []

        if history:
            for item in history[-20:]:
                role = item.get("role")
                content = item.get("content", "")

                if role in ("user", "assistant") and content:
                    contents.append(
                        types.Content(
                            role="model" if role == "assistant" else "user",
                            parts=[types.Part.from_text(text=content)],
                        )
                    )

        contents.append(
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=message)],
            )
        )

        tools = [
            types.Tool(
                function_declarations=[
                    types.FunctionDeclaration(
                        name=item["name"],
                        description=item["description"],
                        parameters=item["parameters"],
                    )
                    for item in TOOL_DESCRIPTIONS
                ]
            )
        ]

        for _ in range(max_steps):
            try:
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_INSTRUCTION,
                        tools=tools,
                        temperature=0.2,
                    ),
                )
            except Exception as exc:
                raise AgentError(
                    "Gemini request failed. Please check your API key, "
                    "model name, and internet connection."
                ) from exc

            candidate = response.candidates[0] if response.candidates else None

            if candidate is None or candidate.content is None:
                raise AgentError("The model returned an empty response.")

            contents.append(candidate.content)

            function_calls = [
                part.function_call
                for part in (candidate.content.parts or [])
                if part.function_call is not None
            ]

            if not function_calls:
                answer = (response.text or "").strip()
                return answer or (
                    "I couldn't produce a text response. Please try again."
                )

            function_responses = []

            for call in function_calls:
                name = call.name or ""
                args: dict[str, Any] = dict(call.args or {})
                function = TOOL_FUNCTIONS.get(name)

                if function is None:
                    result = f"Error: unknown tool '{name}'."
                else:
                    try:
                        result = function(**args)
                    except TypeError:
                        result = f"Error: invalid arguments for {name}."
                    except Exception:
                        result = f"Error: {name} failed."

                function_responses.append(
                    types.Part.from_function_response(
                        name=name,
                        response={"result": str(result)},
                    )
                )

            contents.append(
                types.Content(role="user", parts=function_responses)
            )

        raise AgentError(
            f"The agent reached its {max_steps}-step tool limit. "
            "Please simplify the request."
        )
