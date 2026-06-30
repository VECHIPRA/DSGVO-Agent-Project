# Delete the existing venv (do this even if it's half-created)
rm -r -force venv

# 1. Install the virtualenv tool globally on your system
python -m pip install --user virtualenv

# 2. Create the environment using virtualenv
python -m virtualenv venv

# Activate
.\venv\Scripts\activate

# Install all required packages
pip install fastapi uvicorn chromadb langchain langchain-community langchain-chroma langchain-text-splitters sentence-transformers pypdf streamlit python-multipart langchain-groq

Terminal 1: Start the Backend (FastAPI)
# 1. Activate your virtual environment
.\venv\Scripts\activate

# 2. Go into the Backend folder
cd Backend

# 3. Start the server
uvicorn main:app --reload

Terminal 2: Start the Frontend (Streamlit UI)
# 1. Activate your virtual environment
.\venv\Scripts\activate

# 2. Go into the Frontend folder
cd Frontend

# 3. Start the UI
streamlit run dashboard.py

Groq installation:
Step 1: Groq installation we have odne at the beginning otherwise use
pip install langchain-groq

Step 2: Get your Free API Key
1. Go to console.groq.com.
2. Sign up (it's free) and go to the API Keys section.
3. Click "Create API Key" and copy the key (it looks like gsk_...).

Step 3: Update Backend\main.py

rebuilt chroma db
delete the cromadb completely
python embeddings.py




# Delete the existing venv (do this even if it's half-created)
rm -r -force venv

# 1. Install the virtualenv tool globally on your system
python -m pip install --user virtualenv

# 2. Create the environment using virtualenv
python -m virtualenv venv

# Activate
.\venv\Scripts\activate

# Install all required packages
pip install fastapi uvicorn chromadb langchain langchain-community langchain-chroma langchain-text-splitters sentence-transformers pypdf streamlit python-multipart langchain-groq

Terminal 1: Start the Backend (FastAPI)
# 1. Activate your virtual environment
.\venv\Scripts\activate

# 2. Go into the Backend folder
cd Backend

# 3. Start the server
uvicorn main:app --reload

Terminal 2: Start the Frontend (Streamlit UI)
# 1. Activate your virtual environment
.\venv\Scripts\activate

# 2. Go into the Frontend folder
cd Frontend

# 3. Start the UI
streamlit run dashboard.py

Groq installation:
Step 1: Groq installation we have odne at the beginning otherwise use
pip install langchain-groq

Step 2: Get your Free API Key
1. Go to console.groq.com.
2. Sign up (it's free) and go to the API Keys section.
3. Click "Create API Key" and copy the key (it looks like gsk_...).

Step 3: Update Backend\main.py

rebuilt chroma db
delete the cromadb completely
python embeddings.py