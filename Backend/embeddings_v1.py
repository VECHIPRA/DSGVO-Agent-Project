from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
import os

# Path to your text files
data_path = r"D:\Aruna\TU Clausthal\Summer Semester 2026\9_From Transformers to LLMs - Foundations of Generative AI\Project - Agent based DSGVO Assistance\DataSource"
persist_path = r"D:\Aruna\TU Clausthal\Summer Semester 2026\9_From Transformers to LLMs - Foundations of Generative AI\Project - Agent based DSGVO Assistance\ChromaDB"

# Load all text files
docs = []
for file in os.listdir(data_path):
    if file.endswith(".txt"):
        loader = TextLoader(os.path.join(data_path, file))
        docs.extend(loader.load())

print(f"Loaded {len(docs)} documents")

# Split into chunks
splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
chunks = splitter.split_documents(docs)
print(f"Created {len(chunks)} chunks")

# Create embeddings (no Ollama required)
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

# Store in ChromaDB
vectorstore = Chroma.from_documents(
    chunks,
    embeddings,
    persist_directory=persist_path,
    collection_name="langchain"
)

print("✓ Embeddings stored successfully in ChromaDB")