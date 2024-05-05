from PyPDF2 import PdfReader
from langchain.text_splitter import RecursiveCharacterTextSplitter
import tiktoken
from langchain_pinecone import PineconeVectorStore
from pinecone import Pinecone, ServerlessSpec
from langchain_openai import OpenAIEmbeddings
import os
from dotenv import load_dotenv, find_dotenv
from tqdm.auto import tqdm
from uuid import uuid4
from constitutionOfGhana import articles

class CreateEmbedding:
    """A class for creating embeddings using OpenAI and Pinecone.

    This class provides methods to create embeddings for text data using OpenAI's text-embedding model and store them in a Pinecone index.

    Attributes:
        OPENAI_API_KEY (str): The API key for accessing the OpenAI service.
        PINECONE_API_KEY (str): The API key for accessing the Pinecone service.
        PINECONE_INDEX_NAME (str): The name of the Pinecone index to store the embeddings.
        pinecone (Pinecone): An instance of the Pinecone client.
        tokenizer (Encoding): The tokenizer for encoding text into tokens.

    Methods:
        get_pdf_text(pdf_docs): Retrieves the text content from PDF documents.
        get_text_chunks_recursive(raw_text): Splits the raw text into smaller chunks.
        tiktoken_len(text): Calculates the length of a text in tokens.
        create_embeddings(): Creates embeddings for text chunks using OpenAI's text-embedding model.
        get_vectorstore(text_chunks, embeddings): Creates a Pinecone vector store from text chunks and embeddings.
        create_embeddings_with_meta(text_splitter, embed, index): Creates embeddings with metadata and stores them in the Pinecone index.
    """

    load_dotenv(find_dotenv())
    model_being_trained_for:str = 'gpt-3.5-turbo'
    token_encoding_name:str = 'cl100k_base'
    embedding_model_name:str = 'text-embedding-ada-002'
    OPENAI_API_KEY:str = os.environ.get("OPENAI_API_KEY")
    PINECONE_API_KEY:str = os.environ.get("PINECONE_API_KEY")
    PINECONE_INDEX_NAME:str = os.environ.get("PINECONE_INDEX_NAME")
    
    def __init__(self):
        """Initializes the CreateEmbedding class.

        This constructor sets up the necessary environment variables, initializes the Pinecone client, and loads the tokenizer.
        """
        self.pinecone = Pinecone(api_key=self.PINECONE_API_KEY)
        tiktoken.encoding_for_model(self.model_being_trained_for)
        self.tokenizer = tiktoken.get_encoding(self.token_encoding_name)
        if self.PINECONE_INDEX_NAME not in self.pinecone.list_indexes().names():
            self.pinecone.create_index(
                name=self.PINECONE_INDEX_NAME,
                dimension=1536,
                metric='dotproduct',
                spec=ServerlessSpec(
                    cloud='aws',
                    region='us-east-1'
                )
            )
            
        index = self.pinecone.Index(self.PINECONE_INDEX_NAME)
        
        text_splitter_recursive = RecursiveCharacterTextSplitter(
        chunk_size=400,
        chunk_overlap=20,
        length_function=self.tiktoken_len,
        separators=["\n\n", "\n", " ", ""]
    )
        embeddings = self.create_embeddings()
        self.create_embeddings_with_meta(text_splitter_recursive, embeddings, index)
        print("Got embeddings")
        
        
        
    def get_pdf_text(self, pdf_docs):
        """Retrieves the text content from PDF documents.

        Args:
            pdf_docs (list): A list of paths to PDF documents.

        Returns:
            str: The concatenated text content from all the PDF documents.
        """
        text = ""
        for pdf in pdf_docs:
            pdf_reader = PdfReader(pdf)
            for page in pdf_reader.pages:
                text += page.extract_text()
        return text

    def get_text_chunks_recursive(self, raw_text):
        """Splits the raw text into smaller chunks.

        Args:
            raw_text (str): The raw text to be split.

        Returns:
            list: A list of smaller text chunks.
        """
        text_splitter_recursive = RecursiveCharacterTextSplitter(
        chunk_size=400,
        chunk_overlap=20,
        length_function=self.tiktoken_len,
        separators=["\n\n", "\n", " ", ""]
    )
        chunks = text_splitter_recursive.split_text(raw_text)
        return chunks

    def tiktoken_len(self, text):
        """Calculates the length of a text in tokens.

        Args:
            text (str): The text to calculate the length of.

        Returns:
            int: The length of the text in tokens.
        """
        tokens = self.tokenizer.encode(
            text,
            disallowed_special=()
        )
        return len(tokens)

    def create_embeddings(self):
        """Creates embeddings for text chunks using OpenAI's text-embedding model.

        Returns:
            OpenAIEmbeddings: An instance of the OpenAIEmbeddings class.
        """
        embeddings = OpenAIEmbeddings(
            openai_api_key= self.OPENAI_API_KEY, 
            # deployment= "constitution-embeddings"
        )
        # constitution_embedding = embeddings.embed_documents(text_chunks)
        # open('constitution_embedding.pkl', 'wb').write(constitution_embedding)
        return embeddings

    def get_vectorstore(self, text_chunks, embeddings):
        """Creates a Pinecone vector store from text chunks and embeddings.

        Args:
            text_chunks (list): A list of text chunks.
            embeddings (OpenAIEmbeddings): An instance of the OpenAIEmbeddings class.

        Returns:
            PineconeVectorStore: An instance of the PineconeVectorStore class.
        """
        if self.PINECONE_INDEX_NAME not in self.pinecone.list_indexes().names():
            self.pinecone.create_index(
                name=self.PINECONE_INDEX_NAME,
                dimension=1536,
                metric='dotproduct',
                spec=ServerlessSpec(
                    cloud='aws',
                    region='us-east-1'
                )
            )
            
        docsearch = PineconeVectorStore.from_texts(text_chunks, embeddings, index_name=self.PINECONE_INDEX_NAME)
        return docsearch

    def create_embeddings_with_meta(self, text_splitter, embed, index):
        """Creates embeddings with metadata and stores them in the Pinecone index.

        Args:
            text_splitter (RecursiveCharacterTextSplitter): An instance of the RecursiveCharacterTextSplitter class.
            embed (OpenAIEmbeddings): An instance of the OpenAIEmbeddings class.
            index (PineconeVectorStore): An instance of the PineconeVectorStore class.
        """
        batch_limit = 100

        texts = []
        metadatas = []
        for articleNum, articleInfo in articles.items():
            for clauseNum, clause in articleInfo['clause'].items():
                for i in range(len(clause['paragraphs'])):
                    _text = f"{clause['pretext']} {clause['paragraphs'][i]} {clause['posttext']}"
                    metadata = {
                        'source': f"Article {articleNum} clause {clauseNum} {chr(97+i)}",
                        'title': articleInfo['title'],
                        'chapter': articleInfo['chapter'],
                        # 'text': _text
                    }
                    record_texts = text_splitter.split_text(_text)
                    record_metadatas = [{
                        "article": articleNum, "clause": clauseNum, "text": text, **metadata
                    } for j, text in enumerate(record_texts)]
                    texts.extend(record_texts)
                    metadatas.extend(record_metadatas)
                    if len(texts) >= batch_limit:
                        ids = [str(uuid4()) for _ in range(len(texts))]
                        embeds = embed.embed_documents(texts)
                        index.upsert(vectors=zip(ids, embeds, metadatas))
                        texts = []
                        metadatas = []
                print(f"Article {articleNum} Clause {clauseNum} done!")
        if len(texts) > 0:
            ids = [str(uuid4()) for _ in range(len(texts))]
            embeds = embed.embed_documents(texts)
            index.upsert(vectors=zip(ids, embeds, metadatas))
            texts = []
            metadatas = []

