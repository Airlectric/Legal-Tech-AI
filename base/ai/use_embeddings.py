from langchain_openai import ChatOpenAI
from langchain.memory import ConversationBufferMemory
from langchain_pinecone import PineconeVectorStore
from langchain.chains import ConversationalRetrievalChain
from langchain.docstore.document import Document
from langchain_openai import OpenAIEmbeddings
from pinecone import Pinecone
import os
from dotenv import load_dotenv, find_dotenv
from langchain.chains import RetrievalQAWithSourcesChain

from pinecone import Pinecone


def ask_question(user_question) -> dict[str, any]:
    """
    Asks a question and retrieves the answer using the conversation chain.

    Args:
        user_question (str): The question to ask.

    Returns:
        dict[str, Any]
    """
    load_dotenv(find_dotenv())
    OPENAI_API_KEY: str = os.environ.get("OPENAI_API_KEY")
    PINECONE_API_KEY: str = os.environ.get("PINECONE_API_KEY")
    PINECONE_INDEX_NAME: str = os.environ.get("PINECONE_INDEX_NAME")

    pinecone = Pinecone(api_key=PINECONE_API_KEY)
    vectorstore = PineconeVectorStore.from_existing_index(index_name=PINECONE_INDEX_NAME, embedding=OpenAIEmbeddings())
    conversation = get_conversation_chain(vectorstore)

    res = conversation.invoke({'question': user_question})
    return res


def get_llm() -> ChatOpenAI:
    """
    Returns an instance of the ChatOpenAI class for language model (LLM) with the specified configuration.

    Returns:
        ChatOpenAI: An instance of the ChatOpenAI class.
    """
    load_dotenv(find_dotenv())
    OPENAI_API_KEY: str = os.environ.get("OPENAI_API_KEY")

    llm = ChatOpenAI(
        openai_api_key=OPENAI_API_KEY,
        model_name='gpt-3.5-turbo',
        temperature=0.0
    )
    return llm


def get_memory() -> ConversationBufferMemory:
    """
    Returns an instance of the ConversationBufferMemory class.

    Returns:
        ConversationBufferMemory: An instance of the ConversationBufferMemory class.
    """
    memory = ConversationBufferMemory(
        output_key="answer",
        memory_key='chat_history', return_messages=True)
    return memory


def get_conversation_chain(vectorstore: PineconeVectorStore) -> ConversationalRetrievalChain:
    """
    Returns an instance of the ConversationalRetrievalChain class.

    Args:
        vectorstore (PineconeVectorStore): The Pinecone vector store.

    Returns:
        ConversationalRetrievalChain: An instance of the ConversationalRetrievalChain class.
    """
    llm = get_llm()
    memory = get_memory()
    conversation_chain = ConversationalRetrievalChain.from_llm(
        llm=llm,
        retriever=vectorstore.as_retriever(),
        memory=memory,
        return_source_documents=True,
        verbose=True,
    )
    return conversation_chain
