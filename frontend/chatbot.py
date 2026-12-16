import streamlit as st

from frontend.api_client import (
    create_chatbot,
    get_my_chatbots,
    upload_document
)
from frontend.api_client import (
    create_chatbot,
    get_my_chatbots,
    upload_document,
    ask_chatbot
)



def render_chatbot_page():

    st.title("AI Chatbot Management")

    organization = st.session_state.get("organization")

    if not organization:
        st.warning("Please select an organization first.")
        return

    access_token = st.session_state["access_token"]
    organization_id = organization["id"]

    # Fetch existing chatbots
    try:
        response = get_my_chatbots(
            organization_id,
            access_token
        )

        if response.status_code != 200:
            st.error(f"Could not load chatbots: {response.text}")
            return

        chatbots = response.json().get("chatbots", [])

    except Exception as e:
        st.error(f"Connection error: {e}")
        return

    # Create a chatbot
    st.subheader("Create Your AI Chatbot")

    with st.form("chatbot_form"):

        name = st.text_input("Chatbot Name")

        description = st.text_area(
            "Chatbot Description",
            placeholder="Describe what your chatbot should do..."
        )

        submitted = st.form_submit_button("Create Chatbot")

    if submitted:

        if not name.strip():
            st.warning("Please enter a chatbot name.")

        else:
            try:
                response = create_chatbot(
                    organization_id,
                    name.strip(),
                    description.strip() or None,
                    access_token
                )

                if response.status_code == 200:
                    st.success("Chatbot created successfully!")
                    st.rerun()

                else:
                    st.error(
                        f"Chatbot creation failed: {response.text}"
                    )

            except Exception as e:
                st.error(f"Connection error: {e}")

    st.divider()

    # Display existing chatbots
    st.subheader("Your Existing Chatbots")

    if not chatbots:

        st.info("No chatbots found. Create your first chatbot above.")
        return

    chatbot_ids = [chatbot["id"] for chatbot in chatbots]

    selected_chatbot_id = st.selectbox(
        "Select Chatbot",
        chatbot_ids,
        format_func=lambda chatbot_id: next(
            chatbot["name"]
            for chatbot in chatbots
            if chatbot["id"] == chatbot_id
        ),
        key="selected_chatbot_id"
    )

    selected_chatbot = next(
        chatbot for chatbot in chatbots
        if chatbot["id"] == selected_chatbot_id
    )

    st.session_state["chatbot"] = selected_chatbot

    st.success("Chatbot selected successfully!")

    st.write("Chatbot Name:", selected_chatbot["name"])
    st.write(
        "Description:",
        selected_chatbot.get("description") or "Not provided"
    )
    st.write("Status:", selected_chatbot["status"])

    # PDF upload section
    st.divider()

    st.subheader("Upload Knowledge Documents")

    uploaded_file = st.file_uploader(
        "Upload a PDF document",
        type=["pdf"]
    )

    if st.button("Upload and Process PDF"):

        if uploaded_file is None:
            st.warning("Please select a PDF file.")

        else:
            try:
                with st.spinner(
                    "Uploading and processing your PDF..."
                ):

                    response = upload_document(
                        organization_id,
                        selected_chatbot["id"],
                        uploaded_file,
                        access_token
                    )

                if response.status_code == 200:

                    result = response.json()

                    st.success(
                        "PDF uploaded and processed successfully!"
                    )

                    st.write("Filename:", result["filename"])
                    st.write("Chunks created:", result["chunks_created"])
                    st.write("Status:", result["status"])
                else:
                    st.error(
                        f"Document upload failed: {response.text}"
                    )

            except Exception as e:
                st.error(f"Connection error: {e}")
    # AI Chat Interface
    st.divider()
    st.title("Chat with Your Documents")

    # Keep separate chat history for each chatbot
    if "chat_history" not in st.session_state:
        st.session_state["chat_history"] = {}

    chatbot_id = selected_chatbot["id"]

    history = st.session_state["chat_history"].setdefault(
        chatbot_id, []
    )

    # Display previous messages
    for message in history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

            if message.get("sources"):
                with st.expander("View document sources"):
                    for index, source in enumerate(
                        message["sources"], start=1
                    ):
                        st.write(f"Source {index}")
                        st.write(source["chunk_text"])

    # Accept a new question
    question = st.chat_input(
        "Ask a question about your uploaded PDF...",
        key=f"chat_input_{chatbot_id}"
    )

    if question:
        # Display and save user question
        history.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        # Send question to FastAPI
        with st.chat_message("assistant"):
            with st.spinner("Searching documents and generating answer..."):
                try:
                    response = ask_chatbot(
                        organization_id,
                        chatbot_id,
                        question,
                        access_token
                    )

                    if response.status_code == 200:
                        result = response.json()
                        answer = result.get(
                            "answer",
                            "No answer received."
                        )
                        sources = result.get("sources", [])

                        st.markdown(answer)

                        if sources:
                            with st.expander("View document sources"):
                                for index, source in enumerate(
                                    sources, start=1
                                ):
                                    st.write(f"Source {index}")
                                    st.write(source["chunk_text"])

                        history.append({
                            "role": "assistant",
                            "content": answer,
                            "sources": sources
                        })

                    else:
                        st.error(
                            f"Chat request failed: {response.text}"
                        )

                except Exception as error:
                    st.error(f"Connection error: {error}")
