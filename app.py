import os
import streamlit as st
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent


great_learning_key = os.getenv("CODEX_LEARNER_KEY")
openai_key = os.getenv("OPENAI_API_KEY")

if great_learning_key:
    # Great Learning learner keys must use the Great Learning proxy.
    api_key = great_learning_key
    api_base = "https://aibe.mygreatlearning.com/openai/v1"
else:
    api_key = openai_key
    api_base = os.getenv("OPENAI_API_BASE") or "https://api.openai.com/v1"

if not api_key:
    raise RuntimeError(
        "Set CODEX_LEARNER_KEY (Great Learning) or OPENAI_API_KEY before starting the app."
    )

llm = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
    api_key=api_key,
    base_url=api_base,
)
st.set_page_config(page_title="Kartify Customer Support")
st.title("Kartify Customer Support")
st.write("The Streamlit app is running.")


user_input = st.text_input(" Step1 - Enter your Customer ID")
if user_input:
    st.write("You entered:", user_input)

@tool
def get_word_length(word: str) -> int:
    """Returns the length of a word."""
    return len(word)

st.title("Local LangGraph Agent")

# Initialize the model and agent
agent = create_react_agent(llm, tools=[get_word_length])


# Manage chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

if prompt := st.chat_input("Ask your agent something..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)

    # Invoke the LangGraph agent
    response = agent.invoke({"messages": [("user", prompt)]})
    reply = response["messages"][-1].content

    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.chat_message("assistant").write(reply)

