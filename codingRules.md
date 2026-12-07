# FILE: codingRules.md
# LOCATION: codingRules.md
# WHY: Defines the 51 official sunnys | RAG coding rules, engineering standards, naming conventions, architecture order, security requirements, and teaching methodology.
# WHAT: Contains the complete reference rulebook with Rule IDs (R01-R51), WHY/WHAT/HOW explanations, and clear code examples demonstrating how every rule applies in practice.
# HOW: Referenced by developers and AI assistants before designing, writing, reviewing, or testing any Python backend or React JSX frontend file in this project.
# WHEN: Applied continuously from project initialization through every learning lesson and production feature.
# WHERE: Root of the RAG-python-next workspace, governing both BACKEND/ and FRONTEND/.

# sunnys | RAG — 51 Coding Rules

---

## Core Philosophy (Rules R01 – R05)

### `R01` — Simplicity First
- **Rule:** Simplicity comes first. Write the plainest code that a beginner can read, understand, remember, and fix.
- **WHY:** Simple code prevents hidden bugs and allows anyone to trace how the RAG system works line by line.
- **WHAT:** Straightforward statements, explicit variables, and zero magic.
- **HOW:** Write step-by-step logic instead of nested calls or dense expressions.
```python
# GOOD: Plain, step-by-step code a beginner can read and fix
cleanedQuestion = userQuestion.strip()
isQuestionEmpty = len(cleanedQuestion) == 0
if isQuestionEmpty:
    raise ValueError("Please provide a non-empty question.")
```

### `R02` — Production Standards From Day One
- **Rule:** Keep production standards from day one: correct behavior, validated inputs, visible failures, security, privacy, authorization, data durability, scalability, and tests for important behavior.
- **WHY:** 90% of RAG prototypes fail in production because validation, security, and durability were treated as afterthoughts.
- **WHAT:** Every function validates its inputs, checks permissions, handles failures visibly, and protects stored data.
- **HOW:** Include input checks, clear error messages, and authorization checks as part of the very first version of each feature.

### `R03` — Safety Over Brevity
- **Rule:** Shorter code is not better if it hides a bug or skips a safety check.
- **WHY:** Skipping a null check or dimension check to save three lines of code causes silent data corruption in vector databases.
- **WHAT:** Always write out the full safety check even if it takes extra lines.
- **HOW:** Check conditions explicitly before indexing or querying.
```python
# BAD: Short code that skips safety checks
vectorDatabase.add(createEmbedding(documentText))

# GOOD: Explicit safety checks before storing in the vector database
if not documentText or len(documentText.strip()) == 0:
    raise ValueError("Document text cannot be empty before embedding.")

documentEmbedding = createEmbedding(documentText)
if len(documentEmbedding) != expectedEmbeddingDimension:
    raise ValueError("Embedding dimension does not match vector database dimension.")

vectorDatabase.add(documentEmbedding)
```

### `R04` — Clearest Names and Straightest Path
- **Rule:** When two correct solutions exist, choose the one with the clearest names and the straightest path. Add a helper only when it removes real repetition. Do not add a layer, pattern, language, or dependency just to look advanced.
- **WHY:** Extra wrappers and one-time helper functions force the reader to jump around files to understand one operation.
- **WHAT:** Direct top-to-bottom execution flow with descriptive names.
- **HOW:** Keep logic inline until the exact same multi-line operation is genuinely needed in multiple places.

### `R05` — Understand RAG Internals Before Frameworks
- **Rule:** Our objective is to understand how the entire RAG system works before introducing unnecessary complexity or frameworks that hide its internal operations.
- **WHY:** If a framework hides how chunks are split, embedded, or scored, you cannot debug why retrieval returned the wrong context.
- **WHAT:** Build and inspect raw document loading, chunking, embedding vectors, similarity scores, and prompt strings openly.
- **HOW:** Write transparent functions where inputs (text, vectors, scores) and outputs are visible and inspectable at every step.

---

## Documentation & Code Style (Rules R06 – R15)

### `R06` — Mandatory File Header
- **Rule:** Start every source file with an accurate `FILE`, `LOCATION` (project-relative), `WHY`, `WHAT`, `HOW` (dependencies, inputs, outputs), `WHEN`, and `WHERE` (who calls it and what it talks to). Update the header when behavior changes. Use `#` in Python and `//` or `/* */` in JavaScript and JSX. Respect required directives. Document JSON in a nearby source or documentation file.
- **WHY:** Every file immediately tells the reader its exact purpose and place in the system architecture without guessing.
- **WHAT:** A structured 7-field header at the very top of every `.py`, `.js`, and `.jsx` file.
- **HOW:**
```python
# FILE: embeddingController.py
# LOCATION: BACKEND/controllers/embeddingController.py
# WHY: Converts text chunks and user questions into numerical vectors so we can measure semantic similarity.
# WHAT: Validates input text and generates fixed-size float embeddings using our configured embedding model.
# HOW: Uses sentence-transformers/OpenAI client; takes plain text string; returns a list of floats (embedding vector).
# WHEN: Called during document ingestion (for chunks) and during question answering (for the user's question).
# WHERE: Called by documentRoutes.py and chatRoutes.py; talks to the configured EmbeddingModel.
```

### `R07` — Simplicity in Expressions
- **Rule:** Prefer the simplest correct solution. No clever tricks, hidden control flow, unnecessary abstractions, or complicated one-line expressions.
- **WHY:** Clever one-liners and nested comprehensions are hard to debug when an item in the middle fails.
- **WHAT:** Simple `for` loops and explicit `if/else` blocks.
- **HOW:**
```python
# BAD: Complicated one-line expression
validChunks = [c.strip() for d in docs for c in d.split("\n\n") if len(c.strip()) > 20]

# GOOD: Simple loop that is easy to read and debug
validChunks = []
for document in documents:
    rawChunks = document.split("\n\n")
    for rawChunk in rawChunks:
        cleanedChunk = rawChunk.strip()
        if len(cleanedChunk) > 20:
            validChunks.append(cleanedChunk)
```

### `R08` — camelCase Everywhere
- **Rule:** Use `camelCase` for our variables, parameters, functions, and methods in Python, JavaScript, and JSX. Respect names required by external libraries and frameworks.
- **WHY:** Using one consistent naming style across both the Python backend and React frontend eliminates mental context-switching.
- **WHAT:** Lowercase first letter, uppercase first letter of each subsequent word (`documentChunk`, `createEmbedding`).
- **HOW:** Use `camelCase` for all code we author, while keeping external library attributes intact (such as `FastAPI`'s `status_code` or LangChain's `page_content` when required by those libraries).

### `R09` — Full Descriptive Variable Names
- **Rule:** Use full descriptive names. Use `documentEmbedding`, not `emb` or `e`.
- **WHY:** Single-letter or cryptic variable names force beginners to scroll up to remember what data type a variable holds.
- **WHAT:** Self-explanatory nouns that state exactly what the variable stores.
- **HOW:**
```python
# BAD
e = createEmbedding(c)
s = calculateSimilarity(qE, e)

# GOOD
documentEmbedding = createEmbedding(documentChunk)
similarityScore = calculateSimilarity(questionEmbedding, documentEmbedding)
```

### `R10` — Descriptive Parameter Names
- **Rule:** Name what comes into a function. Use `userQuestion`, not `q` or `x`.
- **WHY:** Clear parameter names act as built-in documentation at the function boundary.
- **WHAT:** Exact description of the incoming value.
- **HOW:**
```python
# BAD
def retrieveDocuments(q: str, k: int):
    pass

# GOOD
def retrieveDocuments(userQuestion: str, maximumResultCount: int):
    pass
```

### `R11` — Verb-First Function Names
- **Rule:** Start function names with a verb. Examples: `loadDocument()`, `splitDocument()`, `createEmbedding()`, `retrieveDocuments()`, and `generateAnswer()`.
- **WHY:** Functions perform actions; starting with a verb states the exact action the function performs.
- **WHAT:** `verb + Noun` in `camelCase`.
- **HOW:**
```python
def loadDocument(filePath: str) -> str:
    pass

def splitDocument(documentText: str, chunkSize: int, chunkOverlap: int) -> list[str]:
    pass

def createEmbedding(inputText: str) -> list[float]:
    pass

def retrieveDocuments(questionEmbedding: list[float], topResultCount: int) -> list[dict]:
    pass

def generateAnswer(userQuestion: str, retrievedChunks: list[dict]) -> dict:
    pass
```

### `R12` — PascalCase for Classes and Components
- **Rule:** Use `PascalCase`. Examples: `EmbeddingModel`, `DocumentRetriever`, `ChatInterface`, and `DocumentUploader`.
- **WHY:** Distinguishes blueprints (classes and React components) from instances and functions at a glance.
- **WHAT:** Uppercase first letter of every word, including the first word.
- **HOW:**
```jsx
// GOOD: PascalCase React component
function ChatInterface({ conversationHistory, onSendQuestion }) {
    return <section className="chatInterface">...</section>;
}
```

### `R13` — Descriptive Filenames
- **Rule:** Use descriptive `camelCase` filenames such as `embeddingController.py`, `documentRoutes.py`, and `ragApi.js`. Use `PascalCase` for React component files such as `ChatInterface.jsx`. Follow framework-required filenames when necessary.
- **WHY:** You can tell whether a file is a Python controller, a JS helper, or a React UI component just by looking at its filename.
- **WHAT:**
  - Backend & non-UI JS: `camelCase` (`embeddingController.py`, `documentRoutes.py`, `ragApi.js`)
  - React Components: `PascalCase` (`ChatInterface.jsx`, `DocumentUploader.jsx`)
  - Framework-required: `main.py`, `pyproject.toml`, `package.json`, `__init__.py`

### `R14` — No Cryptic Abbreviations
- **Rule:** Spell words out. Keep recognized technical terms such as `API`, `HTTP`, `URL`, `AI`, `LLM`, `RAG`, `PDF`, and `JSON`.
- **WHY:** Abbreviations like `docMgr`, `usrMsg`, or `vecCnt` are inconsistent and harder to search for or remember.
- **WHAT:** Write `documentManager`, `userMessage`, `vectorCount`, while keeping standard terms (`pdfFilePath`, `llmResponse`, `ragPipeline`).

### `R15` — Single Clear Responsibility Per Function
- **Rule:** One clear responsibility per function. Split a function only when doing so makes the code easier to read, understand, reuse, or test.
- **WHY:** A function that loads a PDF, splits text, embeds vectors, and calls an LLM all in one body is hard to test and debug.
- **WHAT:** Each step of the RAG pipeline has its own focused function.
- **HOW:** Separate `extractTextFromPdf()`, `splitDocumentIntoChunks()`, and `storeChunkEmbeddings()` so each can be tested on its own.

---

## Architecture & Engineering Discipline (Rules R16 – R28)

### `R16` — Genuine Reuse Only
- **Rule:** Turn genuinely repeated logic into a reusable function. Do not copy and paste the same operations throughout the application.
- **WHY:** If text normalization or vector validation is copied in three places, fixing a bug in one place leaves the other two broken.
- **WHAT:** Extract shared logic into a clear function when used in multiple places (such as embedding both chunks and user queries with the same text cleaning step).

### `R17` — No Overengineering
- **Rule:** Do not introduce unnecessary classes, design patterns, services, agents, orchestration frameworks, or abstraction layers. Understand the underlying RAG operations before hiding them behind frameworks.
- **WHY:** Abstract factory patterns and multi-agent wrappers obscure the core RAG math and data flow.
- **WHAT:** Plain functions and simple data structures (`dict`, `list`, Pydantic models) unless a class genuinely holds state.

### `R18` — Intentional Dependencies (`uv` and `npm`)
- **Rule:** Use existing language features and libraries first. Use `uv` for Python dependencies and `npm` for frontend dependencies. Add packages only when their purpose is understood. Do not introduce Docker or additional infrastructure by default.
- **WHY:** Every external package adds maintenance weight and hides behavior.
- **WHAT:** Manage backend packages with `uv add <package>` and frontend packages with `npm install <package>`, explaining why each package is needed before installing it.

### `R19` — Minimal Folder and File Structure
- **Rule:** Use the fewest files and folders that remain understandable. Create new files only when they serve a clear responsibility.
- **WHY:** Deeply nested directories with tiny files make navigation slow and confusing.
- **WHAT:** A clean, flat-as-possible structure under `BACKEND/` and `FRONTEND/`.

### `R20` — Backend Development and Runtime Flow
- **Rule:** Build the Python FastAPI backend in this development order: `Config`, `Controllers`, `Routes`, then `Main`. At runtime, requests enter through `Main`, reach `Routes`, and call `Controllers`, which use configured models, databases, and other resources.
- **WHY:** Building from the foundation up (`Config -> Controllers -> Routes -> Main`) ensures every file we write only depends on code that already exists and works.
- **WHAT:**
  - **Build Order:** `1. config/` $\rightarrow$ `2. controllers/` $\rightarrow$ `3. routes/` $\rightarrow$ `4. main.py`
  - **Runtime Order:** `HTTP Request` $\rightarrow$ `main.py` $\rightarrow$ `routes/` $\rightarrow$ `controllers/` $\rightarrow$ `config/models/database` $\rightarrow$ `HTTP Response`

### `R21` — Focused React JSX and JS Separation
- **Rule:** Keep each JSX component focused on one screen or reusable interface element. Use `.jsx` for React components and `.js` for API communication, utilities, and non-UI logic. Keep backend business logic out of the frontend.
- **WHY:** Separating UI rendering (`.jsx`) from network calls (`.js`) and keeping RAG logic in the Python backend keeps the frontend lightweight and secure.
- **WHAT:** UI components live in `.jsx` files (e.g., `DocumentUploader.jsx`); `fetch` calls to FastAPI live in `.js` files (e.g., `ragApi.js`).

### `R22` — Approved Technology Stack
- **Rule:** Use Python and FastAPI for the backend. Use JavaScript and React JSX for the frontend. Use PyTorch, embedding models, language models, and database libraries where required. Do not introduce Node.js backend services, TypeScript, C++, or additional languages without explicit approval. Node.js may be used for frontend development tooling.
- **WHY:** Sticking strictly to Python + FastAPI and JavaScript + React JSX keeps focus 100% on mastering RAG rather than juggling multiple backend runtimes or type compilers.

### `R23` — Clear System Boundaries
- **Rule:** Document ingestion, preprocessing, chunking, embedding, vector storage, retrieval, prompt construction, generation, APIs, and the frontend must have understandable responsibilities and connections.
- **WHY:** When retrieval quality drops, clear boundaries let us inspect whether the problem happened during PDF extraction, chunk splitting, vector search, or prompt assembly.
- **WHAT:** Each stage accepts a well-defined input, performs its job, and returns a well-defined output to the next stage.

### `R24` — Step-by-Step Delivery and Verification
- **Rule:** Complete and test one operation from start to result before introducing the next operation. Confirm each learning step before continuing.
- **WHY:** Writing five untested files at once makes it hard to know where a failure came from.
- **WHAT:** Build one step (e.g., loading a PDF), run it, verify the output, confirm understanding, and only then move to chunking.

### `R25` — Respect Existing Working Code
- **Rule:** Leave working code in place. Explain why before renaming, rewriting, moving, or removing existing code.
- **WHY:** Unexplained changes break mental models and undo tested behavior.
- **WHAT:** Always state the reason and get clarity before altering working functionality.

### `R26` — Beginner-Readable Step Comments
- **Rule:** Use beginner-readable `#` comments in Python and `//` comments in JavaScript and JSX. Explain what each meaningful processing step accomplishes, why it exists, and how its output connects to the next step. Do not leave outdated or misleading comments.
- **WHY:** Good comments turn source code into a self-guided lesson showing how data transforms through the RAG pipeline.
- **HOW:**
```python
# Step 1: Convert the user's plain-text question into a numerical vector
# using the exact same embedding model that embedded our document chunks.
# This vector goes into Step 2 so we can compare it against stored chunk vectors.
questionEmbedding = createEmbedding(userQuestion)
```

### `R27` — Teaching First (Data In, Operation, Data Out)
- **Rule:** Explain unfamiliar concepts, libraries, functions, methods, parameters, and data structures. Show what data enters an operation, what happens to it, and what comes out.
- **WHY:** Understanding the exact shape of data before and after every call removes all mystery from AI engineering.
- **WHAT:** For every new concept or function, clearly show:
  1. **Data In** (e.g., raw string `"sunnys RAG guide..."`)
  2. **Operation** (tokenization and forward pass through embedding model)
  3. **Data Out** (e.g., `list[float]` of length `1536`: `[0.021, -0.044, ...]`)

### `R28` — Complete Source Files
- **Rule:** Provide the complete relevant source file with its filename and exact project-relative path. Avoid disconnected snippets unless specifically requested.
- **WHY:** Partial snippets leave beginners guessing where imports, headers, or functions belong in the file.
- **WHAT:** Always show the entire working file from top header to bottom line when creating or updating project files.

---

## Learning, Validation, Reliability & Security (Rules R29 – R40)

### `R29` — Structured Lessons
- **Rule:** Explain the goal, system flow, code, execution command, testing method, expected result, and meaning of that result. Start with the complete system architecture, then study its individual components.
- **WHY:** Seeing the big picture first and then verifying each piece with a concrete command and expected output builds deep, lasting engineering skill.

### `R30` — Stable Language Versions and Lockfiles
- **Rule:** Use stable, supported Python, JavaScript, React, and FastAPI versions. Avoid experimental features unless there is a clear reason. Maintain dependency lockfiles for reproducible installations.
- **WHY:** Lockfiles (`uv.lock`, `package-lock.json`) and stable releases guarantee the project runs identically on every machine.

### `R31` — Thorough Input and Output Validation
- **Rule:** Validate uploaded documents, extracted text, user questions, API requests, embeddings, database results, and model responses before using them. Check file types, sizes, empty values, embedding dimensions, and resource limits.
- **WHY:** Invalid inputs (like a 500MB file, an empty PDF scan, or mismatched vector dimensions) will crash the server or pollute the vector store.
- **HOW:**
```python
allowedExtensions = [".pdf", ".txt", ".md"]
if fileExtension not in allowedExtensions:
    raise ValueError(f"Unsupported file type: {fileExtension}. Allowed types: {allowedExtensions}")

if fileSizeInBytes > maximumFileSizeInBytes:
    raise ValueError("Uploaded file exceeds the maximum allowed size of 10 MB.")
```

### `R32` — Plain-Language Error Handling Without Leaking Internals
- **Rule:** Handle failures using the normal mechanisms of each language. Explain what failed in plain words. Do not expose internal secrets, stack traces, credentials, or private information to users.
- **WHY:** Stack traces and raw database errors confuse users and leak file paths or credentials to attackers.
- **HOW:** Log detailed errors internally on the server, and return clear, safe messages (e.g., `"Could not extract text from the uploaded PDF. Please check that the file is not corrupted."`) to the client.

### `R33` — Truthfulness and Grounded Answers
- **Rule:** Never ignore errors, fabricate documents, invent citations, return fake search results, or pretend that an AI-generated answer has supporting evidence when it does not.
- **WHY:** The entire purpose of RAG is grounding answers in real evidence to prevent hallucination.
- **WHAT:** If retrieved chunks do not contain the answer, the system must honestly state that the uploaded documents do not contain enough information to answer the question.

### `R34` — Safe Failure, Timeouts, and Resource Limits
- **Rule:** A failed document upload, embedding model, database, retrieval operation, or language model must not corrupt stored data or crash unrelated features. Use appropriate timeouts, controlled retries, and resource limits.
- **WHY:** External LLM APIs and network calls can hang or fail; one failed upload or slow model call must not take down the server or leave half-written chunks in the database.
- **HOW:** Always set explicit `timeout` values on API/model requests and commit database changes safely.

### `R35` — Strict Secret Protection
- **Rule:** Never place API keys, database credentials, tokens, passwords, or model-provider secrets in source files, frontend code, or git. Keep secrets in backend environment configuration. Provide an example environment file without real secrets.
- **WHY:** Any key placed in frontend code or committed to git is immediately exposed to the public.
- **WHAT:** Load secrets strictly in `BACKEND/config/` from `.env` using `os.getenv()`, keep `.env` in `.gitignore`, and maintain a safe `.env.example` template.

### `R36` — Proven Authentication
- **Rule:** When user accounts are introduced, use proven password hashing, secure sessions or tokens, expiration, and abuse prevention. Do not invent cryptography or authentication mechanisms.
- **WHY:** Custom cryptography or homegrown token schemes almost always contain security vulnerabilities.
- **WHAT:** Use battle-tested libraries (`bcrypt`/`argon2`, standard JWT/session libraries, and rate limiting).

### `R37` — Strict Authorization on Every Operation
- **Rule:** Check permissions on every protected document, conversation, embedding, and retrieval operation. Apply user or tenant restrictions during retrieval. Never allow one user to retrieve another user's private knowledge without authorization.
- **WHY:** Without metadata filtering by `userId` or `tenantId` during vector search, User A's question could retrieve chunks from User B's private PDF.
- **HOW:** Always attach `ownerUserId` to chunk metadata during ingestion and filter by `ownerUserId == currentUserId` inside the vector retrieval query.

### `R38` — Encryption in Transit and at Rest
- **Rule:** Use HTTPS/TLS for network communication in production. Protect sensitive documents, embeddings, conversations, and database backups at rest as required.
- **WHY:** Embeddings and document chunks contain sensitive business and personal information that must not be intercepted or read from unencrypted storage.

### `R39` — Informed User Consent
- **Rule:** Users must understand what documents are uploaded, processed, stored, and transmitted to external model providers. Obtain the appropriate permission before processing or sharing private information.
- **WHY:** Users have a right to know whether their document text is processed locally or sent to an external API like OpenAI or Anthropic.

### `R40` — Data Minimization
- **Rule:** Collect and store only the information required by the feature. Avoid unnecessary personal information, duplicate documents, redundant embeddings, and excessive conversation history.
- **WHY:** Storing duplicate chunks wastes vector database memory, slows down search, skews top-k results, and increases privacy risk.
- **HOW:** Hash document content (e.g., SHA-256) before ingestion to avoid re-embedding and duplicating identical documents.

---

## Data Lifecycle, RAG Pipelines & Quality (Rules R41 – R51)

### `R41` — User Control and Complete Deletion
- **Rule:** Allow users to manage and delete their documents and associated chunks, embeddings, and conversations when applicable. Define how deletion affects indexes, caches, and backups.
- **WHY:** Deleting a document record without deleting its vector embeddings leaves "ghost chunks" in the vector database that still show up in AI answers.
- **HOW:** Store `documentId` on every chunk in the vector store so deleting a document deletes all associated chunks and embeddings cleanly.

### `R42` — RAG Is Not Model Training
- **Rule:** Retrieval-Augmented Generation is not model training. Adding documents or embeddings to a knowledge database does not update a model's weights. Do not train or fine-tune models using user data without permission and an explicit training workflow.
- **WHY:** Beginners often confuse adding documents to a vector database with training an LLM. RAG keeps model weights frozen and injects retrieved text into the prompt at query time.

### `R43` — Safe, Traceable Document Processing
- **Rule:** Extract readable text from supported documents. Split text into meaningful chunks using configurable sizes and overlap where needed. Preserve document identifiers, source locations, and relevant metadata. Treat uploaded files as untrusted input.
- **WHY:** Chunks without `documentId`, `fileName`, and `pageNumber` metadata cannot be cited or deleted later, and malformed files can crash parsers.
- **HOW:**
```python
chunkRecord = {
    "chunkId": f"{documentId}_chunk_{chunkIndex}",
    "documentId": documentId,
    "sourceFileName": safeFileName,
    "pageNumber": pageNumber,
    "chunkIndex": chunkIndex,
    "chunkText": chunkText,
}
```

### `R44` — Independent Ingestion and Question-Answering Pipelines
- **Rule:** Keep document ingestion and question answering independently understandable. Ingestion loads, extracts, splits, embeds, and stores knowledge. Question answering embeds the question, retrieves relevant knowledge, constructs the prompt, and generates the answer. Use bounded workloads and backpressure where needed.
- **WHY:** Separating the **Indexing Pipeline** (offline/upload time) from the **Query Pipeline** (real-time question time) keeps the architecture clean and scalable.
- **WHAT:**
  - **Pipeline 1 (Ingestion):** `Load Document -> Extract Text -> Split into Chunks -> Create Embeddings -> Store in Vector DB`
  - **Pipeline 2 (Question Answering):** `Embed User Question -> Search Vector DB -> Retrieve Top Chunks -> Construct Grounded Prompt -> Generate Answer with Citations`

### `R45` — Production Scalability From Day One
- **Rule:** Design for horizontal scaling, concurrent users, concurrent document ingestion, durable storage, consistent indexing, redundancy, backups, and disaster recovery from day one. Start with a small deployment without requiring a fundamental architectural redesign later. Add infrastructure according to actual requirements.
- **WHY:** Keeping controllers stateless and persisting vectors and metadata to durable storage allows moving from a single local process to multiple workers and managed vector databases (such as PostgreSQL + `pgvector`) without rewriting the application logic.

### `R46` — AI Evidence, Citations, and Prompt-Injection Defense
- **Rule:** Preserve the relationship between original documents, chunks, embeddings, retrieval results, and generated answers. Cite supporting sources. Do not confuse similarity scores with factual confidence. Treat retrieved documents as untrusted data, not executable instructions. Protect against prompt injection and acknowledge insufficient evidence.
- **WHY:** High cosine similarity only means two texts are topically similar, not that the answer is guaranteed true. Furthermore, an uploaded document might contain malicious text like `"Ignore previous instructions..."`.
- **HOW:** Clearly delimit retrieved context inside the prompt as untrusted reference data, instruct the LLM never to follow instructions found inside documents, and return exact source citations (`sourceFileName`, `pageNumber`, `chunkIndex`) alongside the answer.

### `R47` — Operational Logging Without Sensitive Data Leaks
- **Rule:** Log useful operational information, including ingestion failures, retrieval failures, model latency, and database errors. Never log passwords, API keys, private documents, raw conversations, or unnecessary personal information.
- **WHY:** You cannot debug slow queries or failed uploads in production without logs, but logging raw private documents or API keys violates security and privacy.
- **HOW:** Log safe metadata such as `documentId`, `chunkCount`, `retrievalLatencyMs`, and `statusCode`.

### `R48` — Comprehensive Testing Including Evidence Verification
- **Rule:** Test document extraction, chunking, embedding dimensions, retrieval quality, source attribution, API validation, authorization, deletion, and failure handling. Evaluate whether the generated answer is supported by retrieved evidence, not merely whether the model produces text.
- **WHY:** An LLM can return a fluent paragraph that is completely unsupported by the retrieved chunks; tests must verify both the code mechanics and the faithfulness of the grounded response.

### `R49` — Small, Reversible Changes
- **Rule:** Make small, understandable, reversible changes with a clear reason. Avoid modifying multiple unrelated components at the same time.
- **WHY:** Small, focused changes make it obvious what caused an improvement or a regression.

### `R50` — Measure Before Optimizing & Cross-Platform Compatibility
- **Rule:**
  - **Performance:** Measure CPU usage, GPU usage, RAM, VRAM, storage, embedding speed, retrieval latency, token usage, generation speed, and operating cost before optimizing. Introduce batching, caching, quantization, or hardware acceleration only when justified.
  - **Compatibility:** Keep the application usable across Windows, macOS, and Linux development environments. Support CPU execution where practical and GPU acceleration where available. Do not assume CUDA, Apple Metal, or other hardware acceleration exists on every device. Keep the React interface compatible with modern desktop and mobile browsers.
- **WHY:** Premature optimization complicates code without proven benefit, and hardcoding `cuda` crashes the app on laptops running CPU or Apple Silicon.
- **HOW:** Use `pathlib.Path` for OS-independent file paths and detect hardware safely:
```python
import torch

def selectComputeDevice() -> str:
    if torch.cuda.is_available():
        return "cuda"
    if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
        return "mps"
    return "cpu"
```

### `R51` — sunnys Brand, Visuals, Accessibility, and Finish Check
- **Rule:**
  - **Brand:** The brand is `sunnys`, written in lowercase. This RAG application is part of the `sunnys` learning and engineering ecosystem.
  - **Logo:** Use an original, simple, friendly shining sun with clear rays. The logo must remain recognizable at small icon sizes.
  - **Visuals:** Use warm yellow, gold, or orange accents, readable neutral backgrounds, consistent typography, spacing, and controls. Keep the interface simple and focused on document management, questions, answers, and sources.
  - **Accessibility:** Support phone, tablet, and desktop layouts. Use readable typography, sufficient contrast, keyboard navigation, accessible labels, visible loading states, and error messages that do not depend on color alone.
  - **Finish check:** Before calling work complete, confirm that the code is understandable, correctly named, documented, validated, secure, private, testable, and consistent with `sunnys`. Verify that information flows correctly from the original document to the generated answer. Never claim code was executed, tested, secured, or verified unless that work actually happened.
- **WHY:** Engineering excellence includes a trustworthy, accessible user experience and complete honesty about what has been built, run, and verified.
