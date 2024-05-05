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

# metadata = {
#     id;
#     text;
# }
def get_pdf_text(pdf_docs):
    text = ""
    for pdf in pdf_docs:
        pdf_reader = PdfReader(pdf)
        for page in pdf_reader.pages:
            text += page.extract_text()
    return text

def get_text_chunks_recursive(raw_text):
    text_splitter_recursive = RecursiveCharacterTextSplitter(
    chunk_size=400,
    chunk_overlap=20,
    length_function=tiktoken_len,
    separators=["\n\n", "\n", " ", ""]
)
    chunks = text_splitter_recursive.split_text(raw_text)
    return chunks


# create the length function
def tiktoken_len(text):
    tokens = tokenizer.encode(
        text,
        disallowed_special=()
    )
    return len(tokens)



def create_embeddings():
# def create_embeddings(text_chunks):
    embeddings = OpenAIEmbeddings(
        openai_api_key= OPENAI_API_KEY, 
        # deployment= "constitution-embeddings"
    )
    # constitution_embedding = embeddings.embed_documents(text_chunks)
    # open('constitution_embedding.pkl', 'wb').write(constitution_embedding)
    return embeddings

def get_vectorstore(text_chunks, embeddings:OpenAIEmbeddings):
    # Now do stuff
    if PINECONE_INDEX_NAME not in pinecone.list_indexes().names():
        pinecone.create_index(
            name=PINECONE_INDEX_NAME,
            dimension=1536,
            metric='dotproduct',
            spec=ServerlessSpec(
                cloud='aws',
                region='us-east-1'
            )
        )
        
    docsearch = PineconeVectorStore.from_texts(text_chunks, embeddings, index_name=PINECONE_INDEX_NAME)
    return docsearch

def create_embeddings_with_meta(text_splitter: RecursiveCharacterTextSplitter, embed: OpenAIEmbeddings, index: PineconeVectorStore):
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

def main():
    load_dotenv(find_dotenv())
    # get pdf text
    # raw_text = get_pdf_text([pdf])
    # print("Got raw text")

    # # get the text chunks
    # text_chunks = get_text_chunks_recursive(raw_text)
    # print("got text chunks")
    
    # # create embedding
    # embedding = create_embeddings()
    # print("Got embeddings")
    
    # get_vectorstore(text_chunks, embedding)
    # print("embedding created")
    
    if PINECONE_INDEX_NAME not in pinecone.list_indexes().names():
        pinecone.create_index(
            name=PINECONE_INDEX_NAME,
            dimension=1536,
            metric='dotproduct',
            spec=ServerlessSpec(
                cloud='aws',
                region='us-east-1'
            )
        )
        
    index = pinecone.Index(PINECONE_INDEX_NAME)
    
    text_splitter_recursive = RecursiveCharacterTextSplitter(
    chunk_size=400,
    chunk_overlap=20,
    length_function=tiktoken_len,
    separators=["\n\n", "\n", " ", ""]
)
    embeddings = create_embeddings()
    print("Got embeddings")
    create_embeddings_with_meta(text_splitter_recursive, embeddings, index)
    
    


if __name__ == '__main__':
    model_being_trained_for = 'gpt-3.5-turbo'
    token_encoding_name = 'cl100k_base'
    embedding_model_name = 'text-embedding-ada-002'
    OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
    PINECONE_API_KEY = os.environ.get("PINECONE_API_KEY")
    PINECONE_INDEX_NAME = os.environ.get("PINECONE_INDEX_NAME")
    pinecone = Pinecone(api_key=PINECONE_API_KEY)
    tiktoken.encoding_for_model(model_being_trained_for)
    tokenizer = tiktoken.get_encoding(token_encoding_name)
    main()
