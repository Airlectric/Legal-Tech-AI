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


import os
from dotenv import load_dotenv, find_dotenv
from pinecone import Pinecone
from pinecone.vectorstore import PineconeVectorStore
from openai_chatbot import OpenAIEmbeddings, ChatOpenAI, ConversationBufferMemory, ConversationalRetrievalChain

class UseEmbedding:
    """
    UseEmbedding class provides functionality to interact with embeddings and perform conversational retrieval.

    Attributes:
        OPENAI_API_KEY (str): The OpenAI API key.
        PINECONE_API_KEY (str): The Pinecone API key.
        PINECONE_INDEX_NAME (str): The name of the Pinecone index.

    Methods:
        __init__(): Initializes the UseEmbedding class.
        ask_question(user_question): Asks a question and retrieves the answer.
        get_llm(): Returns an instance of the ChatOpenAI class for language model (LLM).
        get_memory(): Returns an instance of the ConversationBufferMemory class.
        get_conversation_chain(vectorstore): Returns an instance of the ConversationalRetrievalChain class.
    """

    load_dotenv(find_dotenv())
    OPENAI_API_KEY: str = os.environ.get("OPENAI_API_KEY")
    PINECONE_API_KEY: str = os.environ.get("PINECONE_API_KEY")
    PINECONE_INDEX_NAME: str = os.environ.get("PINECONE_INDEX_NAME")

    def __init__(self) -> None:
        """
        Initializes the UseEmbedding class by setting up the Pinecone vector store and conversation chain.
        """
        self.pinecone:Pinecone = Pinecone(api_key=self.PINECONE_API_KEY)
        self.vectorstore:PineconeVectorStore = PineconeVectorStore.from_existing_index(
            index_name=self.PINECONE_INDEX_NAME, embedding=OpenAIEmbeddings())
        self.conversation: ConversationalRetrievalChain = self.get_conversation_chain(self.vectorstore)

    def ask_question(self, user_question)->dict[str, any]:
        """
        Asks a question and retrieves the answer using the conversation chain.

        Args:
            user_question (str): The question to ask.

        Returns:
            dict[str, Any]
        """
        res = self.conversation.invoke({'question': user_question})
        # print(f"question: {res['question']}")
        # print(f"answer: {res['answer']}")
        # source_documents: list[Document] = res['source_documents']
        # sources = [doc.metadata['source'] for doc in source_documents]
        # src = " ".join(sources)

        # print(f"sources: {src}")
        return res

    def get_llm(self) -> ChatOpenAI:
        """
        Returns an instance of the ChatOpenAI class for language model (LLM) with the specified configuration.

        Returns:
            ChatOpenAI: An instance of the ChatOpenAI class.
        """
        llm:ChatOpenAI = ChatOpenAI(
            openai_api_key=self.OPENAI_API_KEY,
            model_name='gpt-3.5-turbo',
            temperature=0.0
        )
        return llm

    def get_memory(self)->ConversationBufferMemory:
        """
        Returns an instance of the ConversationBufferMemory class.

        Returns:
            ConversationBufferMemory: An instance of the ConversationBufferMemory class.
        """
        memory:ConversationBufferMemory = ConversationBufferMemory(
            output_key="answer",
            memory_key='chat_history', return_messages=True)
        return memory

    def get_conversation_chain(self, vectorstore:PineconeVectorStore)->ConversationalRetrievalChain:
        """
        Returns an instance of the ConversationalRetrievalChain class.

        Args:
            vectorstore (PineconeVectorStore): The Pinecone vector store.

        Returns:
            ConversationalRetrievalChain: An instance of the ConversationalRetrievalChain class.
        """
        llm = self.get_llm()
        memory = self.get_memory()
        conversation_chain = ConversationalRetrievalChain.from_llm(
            llm=llm,
            retriever=vectorstore.as_retriever(),
            memory=memory,
            return_source_documents=True,
            verbose=True,
        )
        return conversation_chain
        
