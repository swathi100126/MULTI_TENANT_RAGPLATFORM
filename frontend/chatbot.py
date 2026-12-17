import streamlit as st

from frontend.api_client import (
    create_chatbot,
    get_my_chatbots,
    upload_document,
    ask_chatbot,
    get_my_documents,
    delete_document
)


def render_chatbot_page():

    st.title("AI Chatbot Management")

    organization = st.session_state.get("organization")

    if not organization:
        st.warning("Please select an organization first.")
        return

    access_token = st.session_state["access_token"]
    organization_id = organization["id"]

    # ==========================================
    # 1. FETCH EXISTING CHATBOTS
    # ==========================================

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

    # ==========================================
    # 2. CREATE A CHATBOT
    # ==========================================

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

    # ==========================================
    # 3. DISPLAY EXISTING CHATBOTS
    # ==========================================

    st.divider()
    st.subheader("Your Existing Chatbots")

    if not chatbots:
        st.info("No chatbots found. Create your first chatbot above.")
        return

    chatbot_ids = [
        chatbot["id"] for chatbot in chatbots
    ]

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

    chatbot_id = selected_chatbot["id"]

    st.success("Chatbot selected successfully!")

    st.write("Chatbot Name:", selected_chatbot["name"])

    st.write(
        "Description:",
        selected_chatbot.get("description") or "Not provided"
    )

    st.write("Status:", selected_chatbot["status"])

    # ==========================================
    # 4. UPLOAD PDF DOCUMENT
    # ==========================================

    st.divider()
    st.subheader("Upload Knowledge Documents")

    uploaded_file = st.file_uploader(
        "Upload a PDF document",
        type=["pdf"],
        key=f"pdf_uploader_{chatbot_id}"
    )

    if st.button(
        "Upload and Process PDF",
        key=f"upload_button_{chatbot_id}"
    ):

        if uploaded_file is None:
            st.warning("Please select a PDF file.")

        else:
            try:
                with st.spinner(
                    "Uploading and processing your PDF..."
                ):
                        response = upload_document(
                        organization_id,
                        chatbot_id,
                        uploaded_file,
                        access_token
                    )

                if response.status_code == 200:

                    result = response.json()

                    st.success(
                        "PDF uploaded and processed successfully!"
                    )

                    st.write("Filename:", result["filename"])

                    st.write(
                        "Chunks created:",
                        result["chunks_created"]
                    )

                    st.write("Status:", result["status"])

                    st.rerun()

                else:
                    st.error(
                        f"Document upload failed: {response.text}"
                    )

            except Exception as e:
                st.error(f"Connection error: {e}")

    # ==========================================
    # 5. DISPLAY AND DELETE UPLOADED DOCUMENTS
    # ==========================================

    st.divider()
    st.subheader("Your Uploaded Documents")

    # Show deletion success notification
    if st.session_state.get("document_delete_notice"):

        st.success(
            st.session_state["document_delete_notice"]
        )

        st.session_state["document_delete_notice"] = None

    try:
        document_response = get_my_documents(
            organization_id,
            chatbot_id,
            access_token
        )

        if document_response.status_code == 200:

            documents = document_response.json().get(
                "documents", []
            )

            if documents:

                st.success(
                    f"Total uploaded documents: {len(documents)}"
                )

                for index, document in enumerate(
                    documents,
                    start=1
                ):

                    document_id = document["id"]

                    pending_delete = (
                        st.session_state.get(
                            "pending_document_delete"
                        ) == document_id
                    )

                    with st.expander(
                        f"{index}. {document['filename']}",
                        expanded=pending_delete
                    ):

                        st.write(
                            "Document ID:",
                            document_id
                        )

                        st.write(
                            "Status:",
                            document["status"]
                        )

                        st.write(
                            "Uploaded at:",
                            document.get("created_at")
                            or "Not available"
                        )

                        # Request deletion
                        if not pending_delete:

                            if st.button(
                                "Delete Document",
                                key=f"delete_{document_id}",
                                type="secondary"
                            ):

                                st.session_state[
                                    "pending_document_delete"
                                ] = document_id

                                st.rerun()

                        # Confirmation before permanent deletion
                        if pending_delete:

                            st.warning(
                                f"Are you sure you want to permanently "
                                f"delete {document['filename']}? "
                                "This action cannot be undone."
                            )

                            confirm_col, cancel_col = st.columns(2)

                            with confirm_col:
                                if st.button(
                                    "Yes, Delete",
                                    key=f"confirm_delete_{document_id}",
                                    type="primary"
                                ):

                                    try:
                                        with st.spinner(
                                            "Deleting document..."
                                        ):

                                            delete_response = delete_document(
                                                document_id,
                                                organization_id,
                                                chatbot_id,
                                                access_token
                                            )

                                        if delete_response.status_code == 200:

                                            st.session_state[
                                                "pending_document_delete"
                                            ] = None

                                            st.session_state[
                                                "document_delete_notice"
                                            ] = (
                                                f"{document['filename']} "
                                                "was deleted successfully."
                                            )

                                            st.rerun()

                                        else:
                                            st.error(
                                                "Deletion failed: "
                                                f"{delete_response.text}"
                                            )

                                    except Exception as error:
                                        st.error(
                                            f"Connection error: {error}"
                                        )

                            with cancel_col:

                                if st.button(
                                    "Cancel",
                                    key=f"cancel_delete_{document_id}"
                                ):

                                    st.session_state[
                                        "pending_document_delete"
                                    ] = None

                                    st.rerun()

            else:
                st.info(
                    "No documents uploaded to this chatbot yet."
                )

        else:
            st.error(
                f"Could not load documents: "
                f"{document_response.text}"
            )

    except Exception as e:
        st.error(f"Connection error: {e}")

    # ==========================================
    # 6. AI CHAT INTERFACE
    # ==========================================

    st.divider()
    st.title("Chat with Your Documents")

    if "chat_history" not in st.session_state:
        st.session_state["chat_history"] = {}

    history = st.session_state["chat_history"].setdefault(
        chatbot_id,
        []
    )

    # DISPLAY PREVIOUS MESSAGES

    for message in history:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

            if message.get("sources"):

                with st.expander("View document sources"):

                    for index, source in enumerate(
                        message["sources"],
                        start=1
                    ):

                        st.write(f"Source {index}")
                        st.write(source["chunk_text"])

    # ACCEPT A NEW QUESTION

    question = st.chat_input(
        "Ask a question about your uploaded PDFs...",
        key=f"chat_input_{chatbot_id}"
    )

    if question:

        history.append({
            "role": "user",
            "content": question
        })
        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner(
                "Searching documents and generating answer..."
            ):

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

                            with st.expander(
                                "View document sources"
                            ):

                                for index, source in enumerate(
                                    sources,
                                    start=1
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
