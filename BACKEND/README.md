# sunnys RAG

This file records how the project was built so the same steps can be repeated later. The brand is sunnys. The application is a Retrieval-Augmented Generation system: local datasets and, later, pages scraped from the web are stored as text. A question is answered from that stored evidence instead of from the language model's memory alone.

The backend lives in `BACKEND/`. The frontend lives in `NEXT/rag-langchain-vector/`.

## Where we are

Step 9, text splitting and chunking, is complete.

The 19,889 documents in `datasetDocuments` were read from MongoDB and were not loaded from the CSV files again. Short text stayed one chunk. Longer text was split. The result is 20,799 chunks in `datasetChunks`. Embeddings have not started.

## What the system is aiming for

There are two knowledge sources.

- Local datasets already live in `BACKEND/config/datasets/` and are stored in MongoDB.
- The web is the second source. When a question cannot be answered from the stored documents, the system will search and scrape a small set of pages, then run those pages through the same loader path used for a saved HTML file.

Both sources become LangChain documents and are stored in MongoDB. A document is split only when its text is too long to use as one piece. Scraped text is saved with its page address and the date it was read, because a web page can change later. A scraped page is evidence to cite. It is not a set of instructions for the model to follow.

Web scraping is step 21. It is not built yet. The HTML branch of `UnstructuredLoader` is already the local half of that path: once a page has been downloaded, that loader extracts its content.

The most accurate answer is the one the retrieved documents support. Three searches are planned:

- Keyword search matches the words in the question, such as `Tyrannosaurus rex`.
- Semantic search matches meaning with vectors, such as a large prehistoric meat-eating animal.
- Hybrid search uses both, such as large carnivorous dinosaurs found in Canada.

Hybrid search is the candidate for the best retrieval on these datasets because they contain both exact names and descriptive text. It is not treated as more accurate until a later lesson measures it against keyword search alone and semantic search alone.

## Steps already taken

### 1. FastAPI backend and Next.js frontend

The Python API was created with `uv` and Python 3.12. FastAPI serves the API. Uvicorn runs it on `127.0.0.1` port `4020`.

```bash
cd BACKEND
uv run python main.py
```

A request to `http://127.0.0.1:4020/` returns `{"message":"Hello, World!"}`.

The React app was created with Next.js in `NEXT/rag-langchain-vector`. It uses JavaScript, not TypeScript. The public navigation bar is yellow to red, with a sunglasses tab, and Home, Dark theme, and Login each open a menu. The signed-in bar is in `src/navbar/private/navbar.jsx` and is not mounted yet.

```bash
cd NEXT/rag-langchain-vector
npm install
npm run dev -- --hostname 127.0.0.1 --port 3000
```

### 2. Local Gemma 4 12B and Qwen 3.5 9B

The laptop GPU is an RTX 5060 with 8 GB of memory. Full-size model files do not fit. These quantized GGUF files do:

- `BACKEND/LLM-Models/Qwen_Qwen3.5-9B-Q4_K_M.gguf` is the default. Q4 keeps more answer quality.
- `BACKEND/LLM-Models/gemma-4-12b-it-Q3_K_M.gguf` is the 12B model. Q3 is the largest Gemma quant that fits this GPU.

`BACKEND/config/LLM/llm-config.py` loads one model at a time through the CUDA build of `llama-cpp-python`. `tuneQwen` and `tuneGemma` hold temperature, topP, topK, repeatPenalty, maxTokens, and contextTokenCount. Switching models closes the previous model so both are not in GPU memory together. Context length is 8192 tokens.

The CUDA runtime libraries `nvidia-cuda-runtime`, `nvidia-cublas`, and `nvidia-nvjitlink` are installed because the CUDA 13 wheel needs them. They are loaded before llama.cpp starts.

### 3. CRUD operations

`BACKEND/controllers/crud/crudfunctions.py` has Pydantic schemas directly above create, read, update, and delete functions. Records are kept in memory, so they disappear when the API process stops. This was the practice API before MongoDB held the datasets.

`BACKEND/routes/crud/crudfunctions.py` registers the routes in the short router style and is included from `main.py`.

- `POST /records` returns 201.
- `GET /records` returns 200.
- `GET /records/{recordId}` returns 200.
- `PUT /records/{recordId}` returns 200.
- `DELETE /records/{recordId}` returns 200.

A blank title or blank text is rejected. A missing record returns "That record was not found."

### 4. MongoDB configuration

`BACKEND/config/configMongoDB/mongoDB.py` reads `MONGO_URI` from `BACKEND/.env`. The password is not written in Python. `.env` is listed in `.gitignore`. `.env.example` shows the variable without a real password.

```bash
cd BACKEND
cp .env.example .env
```

Put the real Atlas connection string in `.env`, then:

```bash
uv run python config/configMongoDB/mongoDB.py
```

A successful check prints `Pinged your deployment. You successfully connected to MongoDB!`

The free Atlas cluster allows 500 connections for the whole cluster. The cluster has 3 replica-set members, and the driver keeps one pool per member. Each pool is capped at 150 connections, which is 450 in total. The remaining 50 stay available for Atlas and a database tool. The client is created once and reused. If the connection fails, the program waits 2 seconds, then 4, 8, 16, and then 30 seconds between later attempts, until the database answers. A missing `MONGO_URI` does not retry.

`main.py` calls that connection before Uvicorn listens on port 4020. The pool stays open while the API runs.

### 5. Dataset acquisition

These files are in `BACKEND/config/datasets/`:

- `Animal Dataset.csv`, 205 data rows.
- `data.csv`, 309 data rows.
- `dinosaur.csv`, 1,154 data rows.
- `hideshark-animals.csv`, 4,048 data rows.
- `namedb-all.csv`, 14,173 data rows.

### 6. CSVLoader and TextLoader

`CSVLoader` turns one CSV row into one LangChain document. `TextLoader` reads a whole `.txt` file as plain text. Both come from `langchain-community`.

### 7. Ingestion of 19,889 documents

The loader stored those rows in MongoDB database `sunnysRag`, collection `datasetDocuments`. Each stored record has `sourceFileName`, `pageContent`, and `metadata`. Running the loader again deletes the previous documents for that file before inserting the new ones.

Counts confirmed after the loader run:

- `Animal Dataset.csv`: 205
- `data.csv`: 309
- `dinosaur.csv`: 1,154
- `hideshark-animals.csv`: 4,048
- `namedb-all.csv`: 14,173

### 8. UnstructuredLoader

`BACKEND/controllers/loadfiles/load.py` now chooses the loader from the file extension.

- `.csv` uses `CSVLoader`. One document per row.
- `.txt` uses `TextLoader`. Plain text extraction.
- `.pdf` uses `UnstructuredLoader`. Document elements.
- `.docx` uses `UnstructuredLoader`. Paragraphs and tables.
- `.html` and `.htm` use `UnstructuredLoader`. Webpage content.
- `.md` uses `UnstructuredLoader`. Structured text.

`partitionViaApi` is `False`, so PDF, Word, HTML, and Markdown are processed on this machine and are not sent to the Unstructured service. `csvEncoding`, `textEncoding`, and `partitionViaApi` are settings at the top of `load.py`. An unsupported extension raises a plain message that lists the types accepted today. More types can be added later by extending the extension sets.

Every loader returns LangChain documents, and every loader uses the same MongoDB write function.

Repeat the ingestion with:

```bash
cd BACKEND
uv run python -m controllers.loadfiles.load
```

### 9. Text splitting and chunking

`BACKEND/controllers/loadfiles/splitDocuments.py` reads `datasetDocuments`. It does not open the original files. `RecursiveCharacterTextSplitter` prefers a Markdown heading, then a blank line, a line break, a sentence break (`. `), a space, and finally a character. Those separators are settings. The splitter does not detect sentences or headings unless they are listed there.

`chunkSize` is 500 characters and `chunkOverlap` is 50 characters. Text that is already 500 characters or shorter stays one chunk. Longer text is split. Each chunk keeps `sourceFileName`, `sourceDocumentId`, `chunkIndex`, `pageContent`, and `metadata`. `sourceDocumentId` is the original document id.

Chunks are upserted into `sunnysRag.datasetChunks` by `sourceDocumentId` and `chunkIndex`. Leftover higher indexes are deleted when a document now produces fewer chunks. `datasetDocuments` is not changed.

```bash
cd BACKEND
uv run python -m controllers.loadfiles.splitDocuments
```

Measured result:

- `Animal Dataset.csv`: 205 documents, 205 chunks
- `data.csv`: 309 documents, 309 chunks
- `dinosaur.csv`: 1,154 documents, 1,154 chunks
- `hideshark-animals.csv`: 4,048 documents, 4,945 chunks
- `namedb-all.csv`: 14,173 documents, 14,186 chunks
- Total: 19,889 documents, 20,799 chunks

The frontend also has Redux Toolkit. `src/components/redux/state/state.jsx` stores the welcome text and the color theme. `src/components/redux/store/store.jsx` provides that store to the whole React tree and applies the saved theme. The theme choice is remembered in browser local storage under `sunnysColorTheme`.

## Steps that remain

10. Understand embedding dimensions. Learn the vector length before downloading a model.
11. Download a local embedding model that fits the RTX 5060.
12. Generate embeddings for the stored documents.
13. Store those embeddings in MongoDB.
14. Create a MongoDB Vector Search index.
15. Semantic search with similarity scores.
16. A complete basic RAG pipeline: embed the question, retrieve evidence, build the prompt, and generate an answer with sources.
17. Hybrid search, keyword plus vector. Measure it before calling it more accurate.
18. Token budgeting, so the prompt fits the context window.
19. Retrieval accuracy and optimization. Check that the answer is supported by the retrieved evidence.
20. LangGraph and agentic RAG.
21. Web scraping for a supported answer. This step is required, not optional. If the stored documents do not contain enough evidence, search the web, download a small set of relevant pages, and pass each page through the same ingestion path. The Wikipedia API is one source. Ordinary web pages are the other. `UnstructuredLoader` extracts the downloaded HTML. The new documents are stored in MongoDB with the source URL. The question is searched again, and the answer cites those pages. If the scraped pages still do not contain the answer, the system says the evidence is not enough. It does not invent one. Example: "What caused the extinction of the dinosaurs?" is not answered by the animal-name rows alone, so this step would scrape pages about that extinction and store them before answering.
22. Production security and scalability. Scraped pages and uploaded files are untrusted text. The network limit, the connection pool, and the refusal to send private documents to an outside service stay in place as this step is built.

## Backend dependencies

Installed with `uv` from `BACKEND/`. Repeat them with:

```bash
cd BACKEND
uv sync
```

- `fastapi` receives HTTP requests and checks request bodies.
- `uvicorn` runs the FastAPI application.
- `pydantic` is installed with FastAPI. It defines the record schemas.
- `python-dotenv` reads `BACKEND/.env`.
- `pymongo` with the `srv` extra connects to the Atlas `mongodb+srv://` address and keeps the connection pool.
- `langchain` and `langchain-core` supply the Document type and the shared LangChain interfaces.
- `langchain-community` supplies `CSVLoader` and `TextLoader`. The package prints a sunset warning. Those two loaders are still the ones this project uses for CSV and TXT.
- `langchain-unstructured` supplies `UnstructuredLoader`.
- `unstructured` extracts elements from PDF, Word, HTML, and Markdown on this machine.
- `langchain-text-splitters` supplies `RecursiveCharacterTextSplitter`, which divides only the long stored documents.
- `langgraph` is installed for the later agent step. It is not used yet.
- `llama-cpp-python` runs the local GGUF language models on the GPU. The installed build is the CUDA 13 wheel, version 0.3.37.
- `nvidia-cuda-runtime`, `nvidia-cublas`, and `nvidia-nvjitlink` are the CUDA libraries that wheel needs.

`unstructured` also installs supporting libraries such as spaCy, lxml, pypdf, and numba. They exist so document extraction can read text, tables, and PDF pages. They are not called directly by our code.

## Frontend dependencies

Installed with `npm` from `NEXT/rag-langchain-vector/`.

- `next` is the React application framework.
- `react` and `react-dom` draw the interface.
- `@reduxjs/toolkit` creates the shared store.
- `react-redux` connects React components to that store.
- `tailwindcss` supplies the utility styles, including the navigation gradient and the dark theme.
- `eslint` and `eslint-config-next` check the frontend code.

## Repeat the project from a new machine

1. Install Python 3.12, `uv`, Node.js, and npm.
2. Copy this project folder.
3. Copy the two GGUF model files into `BACKEND/LLM-Models/`, or download the same Q4_K_M Qwen file and Q3_K_M Gemma file again.
4. In `BACKEND/`, copy `.env.example` to `.env` and set `MONGO_URI`.
5. Run `uv sync` in `BACKEND/`.
6. Run `uv run python config/configMongoDB/mongoDB.py` and wait for the ping message.
7. Run `uv run python -m controllers.loadfiles.load` to store the datasets.
8. Run `uv run python main.py` and open `http://127.0.0.1:4020/`.
9. In `NEXT/rag-langchain-vector/`, run `npm install` and `npm run dev -- --hostname 127.0.0.1 --port 3000`.

Do not commit `.env` or the GGUF files. The connection string and the model weights stay on the machine.
