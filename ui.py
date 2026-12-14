
import streamlit as st

from auth import require_authentication, logout

from database import (
    initialize_database,
    save_chat_message,
    get_chat_history,
    clear_chat_history
)

from document_manager import (
    upload_pdf,
    list_documents,
    get_document,
    remove_document
)


# Initialize database
initialize_database()


# Page configuration
st.set_page_config(
    page_title="AI Document Assistant",
    page_icon="🤖",
    layout="wide"
)


# Authentication
require_authentication()


# Current user
user_id = st.session_state.user_id
username = st.session_state.username


# Sidebar
st.sidebar.title("🤖 AI Assistant")
st.sidebar.success(f"Welcome, {username}")

page = st.sidebar.radio(
    "Navigation",
    ["PDF Upload", "Chatbot"]
)

st.sidebar.markdown("---")

if st.sidebar.button("Logout", use_container_width=True):
    logout()


# ==================================
# PDF UPLOAD PAGE
# ==================================

if page == "PDF Upload":

    st.title("📄 My Documents")

    st.write("Upload and manage your PDF documents.")

    with st.form("upload_form"):

        uploaded_file = st.file_uploader(
            "Choose a PDF",
            type=["pdf"]
        )

        submitted = st.form_submit_button(
            "Upload PDF",
            use_container_width=True
        )

        if submitted:

            if uploaded_file is None:

                st.warning("Please select a PDF.")

            else:

                try:

                    document_id = upload_pdf(
                        uploaded_file,
                        user_id
                    )

                    st.success("PDF uploaded successfully!")

                except Exception as e:

                    st.error(str(e))

    st.divider()

    st.subheader("Your uploaded documents")

    documents = list_documents(user_id)

    if not documents:

        st.info("You haven't uploaded any documents yet.")

    else:

        for doc in documents:

            with st.container(border=True):

                col1, col2 = st.columns([4, 1])

                with col1:

                    st.write(f"📄 **{doc['filename']}**")

                    st.caption(
                        f"Uploaded: {doc['created_at']}"
                    )

                with col2:

                    if st.button(
                        "Delete",
                        key=f"delete_{doc['id']}"
                    ):

                        try:

                            if remove_document(
                                doc["id"],
                                user_id
                            ):

                                st.success("Document deleted.")
                                st.rerun()

                        except Exception as e:

                            st.error(str(e))


# ==================================
# CHATBOT PAGE
# ==================================

elif page == "Chatbot":

    st.title("💬 AI Chatbot")

    st.write(
        f"Welcome to your private workspace, {username}."
    )

    # Get current user's documents
    documents = list_documents(user_id)

    selected_document_id = None

    if documents:

        document_options = {
            doc["id"]: doc["filename"]
            for doc in documents
        }

        selected_document_id = st.selectbox(
            "Select a document to chat about",
            options=list(document_options.keys()),
            format_func=lambda doc_id: document_options[doc_id]
        )

    else:

        st.warning(
            "Upload a PDF before chatting with your documents."
        )

    # Clear chat history
    if st.button("Clear chat history"):

        clear_chat_history(user_id)

        st.rerun()

    st.divider()

    # Display saved chat history
    history = get_chat_history(user_id)

    for msg in history:

        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    # Chat input
    prompt = st.chat_input(
        "Ask something about your document...",
        disabled=selected_document_id is None
    )

    if prompt and selected_document_id:

        # Save user message
        save_chat_message(
            user_id,
            "user",
            prompt
        )

        # Retrieve selected user's document
        document = get_document(
            selected_document_id,
            user_id
        )

        if document:

            # Placeholder until LLM integration
            response = (
                "Your question was received: "
                + prompt
                + "\n\n"
                + "Selected document: "
                + document["filename"]
                + "\n\n"
                + "LLM integration is the next step."
            )

            save_chat_message(
                user_id,
                "assistant",
                response
            )

        else:

            st.error("Document not found.")

        st.rerun()
