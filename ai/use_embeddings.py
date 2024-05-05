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

def get_llm()-> ChatOpenAI:
    """
    Returns an instance of the ChatOpenAI class for language model (LLM) with the specified configuration.
    
    :return: An instance of the ChatOpenAI class.
    """
    llm = ChatOpenAI(
        openai_api_key=OPENAI_API_KEY,
        model_name='gpt-3.5-turbo',
        temperature=0.0
    )
    return llm
        
# def get_retrieval_with_sources_chain(vectorstore):
#     llm = get_llm()
    
#     qa_with_sources = RetrievalQAWithSourcesChain.from_chain_type(
#         llm=llm,
#         chain_type="stuff",
#         retriever=vectorstore.as_retriever(),
        
#     )
#     return qa_with_sources
    
    
    
def get_memory():
    memory = ConversationBufferMemory(
        output_key="answer",
        memory_key='chat_history', return_messages=True)
    return memory

def get_conversation_chain(vectorstore):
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
    

def main():
    vectorstore:PineconeVectorStore = PineconeVectorStore.from_existing_index(index_name=PINECONE_INDEX_NAME, embedding = OpenAIEmbeddings())
    conversation:ConversationalRetrievalChain = get_conversation_chain(vectorstore)
    while True: 
        user_question = input("How can we be of service:")
        if user_question != 'c':
            res = conversation.invoke({'question': user_question})
            print(f"question: {res['question']}")
            print(f"answer: {res['answer']}")
            source_documents:list[Document] = res['source_documents']
            sources = [doc.metadata['source'] for doc in source_documents]
            src = " ".join(sources)
            
            print(f"sources: {src}")
    
        else:
            return


if __name__ == '__main__':
    load_dotenv(find_dotenv())
    OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
    PINECONE_API_KEY = os.environ.get("PINECONE_API_KEY")
    PINECONE_INDEX_NAME = os.environ.get("PINECONE_INDEX_NAME")
    pinecone = Pinecone(api_key=PINECONE_API_KEY)
    main()
