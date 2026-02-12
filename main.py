import os
import streamlit as st
from dotenv import load_dotenv
from PyPDF2 import PdfReader
from langchain.text_splitter import CharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain.chains import RetrievalQA

# Cache the PDF processing to avoid reloading and reprocessing
@st.cache_data
def get_pdf_text(pdfset):
    text = ""
    for pdf in pdfset:
        pdf_reader = PdfReader(pdf)
        for page in pdf_reader.pages:
            text += page.extract_text()
    return text

# Cache the text splitting to avoid reprocessing
@st.cache_data
def get_text_chunks(raw_text):
    text_splitter = CharacterTextSplitter(
        separator="\n\n",
        chunk_size=800,
        chunk_overlap=200,
        length_function=len
    )
    chunks = text_splitter.split_text(raw_text)
    st.write(f"Number of text chunks: {len(chunks)}")  # Add this line for debugging
    return chunks

# Cache the vector store as a resource (since it's not serializable)
@st.cache_resource
def get_vector_embeddings(text_chunks):
    if not text_chunks:
        st.error("No text chunks to process.")
        return None
    embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")

    vectors = Chroma.from_texts(text_chunks, embedding=embeddings, persist_directory="db1")
    return vectors


def conversation_chain(vectors):
    retriever = vectors.as_retriever(search_kwargs={"k": 4})
    model = ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0.2)

    qa_chain = RetrievalQA.from_chain_type(
        llm=model,
        retriever=retriever,
        return_source_documents=True
    )
    return qa_chain

def main():
    # Load environment variables from .env file
    load_dotenv()

    # Streamlit page configuration
    st.set_page_config(page_title="Chat with PDF", page_icon="📚")
    st.header("Chat with PDF 📚")

    # Initialize conversation history
    if "conversation_history" not in st.session_state:
        st.session_state.conversation_history = []

    # Initialize vectorstore if not already done
    if "vectors" not in st.session_state:
        st.session_state.vectors = None

    # Text input for questions
    question = st.text_input("Question")

    with st.sidebar:
        st.subheader("Your Documents")
        pdf_file = st.file_uploader("Upload your PDF document", accept_multiple_files=True)

        if pdf_file:
            with st.spinner("Processing"):
                # Get PDF text and cache it
                raw_text = get_pdf_text(pdf_file)
                
                # Split text into chunks and cache it
                text_chunks = get_text_chunks(raw_text)
                
                # Get vector embeddings and store them in session state
                st.session_state.vectors = get_vector_embeddings(text_chunks)
                
    # If vectors exist, initialize the conversation chain
    if st.session_state.vectors:
        qa_chain = conversation_chain(st.session_state.vectors)

        if question:
            try:
                result = qa_chain.invoke({"query": question})
                response = result["result"]
                st.session_state.conversation_history.append((question, response))
            except Exception as e:
                st.error(f"Error: {str(e)}")

    # Display the conversation history in a chat-like manner
    if st.session_state.conversation_history:
        for i, (user_question, bot_response) in enumerate(st.session_state.conversation_history):
            st.write(f"**You:** {user_question}")
            st.write(f"**Bot:** {bot_response}")
            st.write("---")  # Separator between exchanges

if __name__ == "__main__":
    main()
