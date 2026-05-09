import streamlit as st
import google.generativeai as genai
from agent import AssessmentAgent

st.set_page_config(page_title="SHL Assessment Recommender", page_icon="📝", layout="wide")

st.title("📝 SHL GenAI Assessment Recommender")

# Sidebar for API Key
st.sidebar.title("Configuration")
api_key = st.sidebar.text_input("Enter Gemini API Key", type="password")

if not api_key:
    st.warning("Please enter your Gemini API Key in the sidebar to continue.")
    st.stop()

# Fetch available models if API key is provided
available_models = ["gemini-1.5-flash", "gemini-1.5-pro", "gemini-1.0-pro"]
try:
    genai.configure(api_key=api_key)
    models = genai.list_models()
    fetched_models = [m.name.replace('models/', '') for m in models if 'generateContent' in m.supported_generation_methods and 'gemini' in m.name]
    if fetched_models:
        available_models = fetched_models
except Exception:
    pass

selected_model = st.sidebar.selectbox("Select Model", available_models, index=0)

# Initialize session state for the agent and chat history
if "current_api_key" not in st.session_state or "current_model" not in st.session_state or st.session_state.current_api_key != api_key or st.session_state.current_model != selected_model:
    st.session_state.current_api_key = api_key
    st.session_state.current_model = selected_model
    try:
        st.session_state.agent = AssessmentAgent(api_key=api_key, model_name=selected_model)
    except Exception as e:
        st.error(f"Failed to initialize agent. Is your API key valid? Error: {e}")
        st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Accept user input
if prompt := st.chat_input("Hi! I need help finding the right SHL assessment..."):
    # Display user message in chat message container
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Generate response
    with st.spinner("Thinking..."):
        try:
            response, docs = st.session_state.agent.generate_response(prompt)
            
            with st.chat_message("assistant"):
                st.markdown(response)
                
                # Expandable section for retrieved context
                with st.expander("View Retrieved Context (Metrics)"):
                    if docs:
                        for i, doc in enumerate(docs):
                            st.write(f"**{i+1}. {doc.get('name', 'Unknown')}**")
                            st.write(f"Type: {doc.get('test_type', 'N/A')}")
                            st.write(f"Duration: {doc.get('duration', 'N/A')}")
                            st.write("---")
                    else:
                        st.write("No relevant documents retrieved.")
                        
            st.session_state.messages.append({"role": "assistant", "content": response})
        except Exception as e:
            st.error(f"An error occurred while generating the response: {e}")
