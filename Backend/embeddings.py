from langchain_chroma import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.documents import Document
import os
import re
from pathlib import Path

# --------------------------------------------------
# PATHS
# --------------------------------------------------

#data_path = r"D:\Aruna\TU Clausthal\Summer Semester 2026\9_From Transformers to LLMs - Foundations of Generative AI\Project - Agent based DSGVO Assistance\DataSource"

#persist_path = r"D:\Aruna\TU Clausthal\Summer Semester 2026\9_From Transformers to LLMs - Foundations of Generative AI\Project - Agent based DSGVO Assistance\ChromaDB"
base_dir = Path(__file__).parent  # This is the 'Backend' folder
data_path = str(base_dir / ".." / "DataSource")       # Goes up one folder, then into 'DataSource'
persist_path = str(base_dir / ".." / "ChromaDB")      # Goes up one folder, then into 'ChromaDB'
# --------------------------------------------------
# LOAD DOCUMENTS
# --------------------------------------------------

documents = []

for file in os.listdir(data_path):

    if not file.endswith(".txt"):
        continue

    filepath = os.path.join(data_path, file)

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    # Split by GDPR articles
    pattern = r"(Article\s+\d+[\s\S]*?)(?=Article\s+\d+|$)"

    matches = re.findall(
        pattern,
        content,
        re.IGNORECASE
    )

    if matches:

        for article_text in matches:

            article_match = re.search(
                r"Article\s+(\d+)",
                article_text,
                re.IGNORECASE
            )

            article_number = (
                article_match.group(1)
                if article_match
                else "unknown"
            )

            documents.append(
                Document(
                    page_content=article_text,
                    metadata={
                        "source": file,
                        "article": article_number
                    }
                )
            )

    else:

        documents.append(
            Document(
                page_content=content,
                metadata={
                    "source": file,
                    "article": "unknown"
                }
            )
        )

print(f"Loaded {len(documents)} article chunks")

# --------------------------------------------------
# EMBEDDINGS
# --------------------------------------------------

embeddings = HuggingFaceEmbeddings(
    model_name="all-MiniLM-L6-v2"
)

vectorstore = Chroma.from_documents(
    documents=documents,
    embedding=embeddings,
    persist_directory=persist_path,
    collection_name="langchain"
)

print("ChromaDB created successfully")