
"""Streamlit interface for the Week 3 single-agent project."""

import streamlit as st
from dotenv import load_dotenv

from src.agent import AgentError, SingleAgent

load_dotenv()

st.set_page_config(
    page_title="Week 3 | Single Agent with Tools",
    page_icon="🤖",
    layout="centered",
)

st.title("🤖 Single Agent with Tools")
st.caption("Week 3 internship task · One Gemini agent with three callable tools")

with st.sidebar:
    st.subheader("Available tools")
    st.markdown("- **Calculator** — safe arithmetic")
    st.markdown("- **Current date & time** — local timestamp")
    st.markdown("- **Word counter** — whitespace-separated words")
    st.divider()
    st.caption("Configure GOOGLE_API_KEY in your local .env file.")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Ask something, e.g. Calculate (125 * 8) / 5")

if prompt:
    history = st.session_state.messages.copy()

    st.session_state.messages.append(
        {"role": "user", "content": prompt}
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking and using tools when needed..."):
            try:
                agent = SingleAgent()
                answer = agent.ask(prompt, history=history)
                st.markdown(answer)

            except (AgentError, ValueError) as exc:
                answer = f"**Error:** {exc}"
                st.error(answer)

            except Exception:
                answer = (
                    "**Unexpected error:** Please check your setup and try again."
                )
                st.error(answer)

    st.session_state.messages.append(
        {"role": "assistant", "content": answer}
    )

if st.session_state.messages:
    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.rerun()
