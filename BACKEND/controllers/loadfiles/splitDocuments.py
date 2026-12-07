# FILE: splitDocuments.py
# LOCATION: BACKEND/controllers/loadfiles/splitDocuments.py
# WHY: Prepare stored documents for embedding and retrieval.
# WHAT: Splits long documents into smaller searchable chunks.
# HOW: Reads MongoDB documents, uses RecursiveCharacterTextSplitter, and stores the resulting chunks in datasetChunks.
# WHEN: Runs after documents have been ingested or updated.
# WHERE: Uses config/configMongoDB/mongoDB.py. The embedding controller will use the stored chunks later.

from langchain_text_splitters import RecursiveCharacterTextSplitter
from pymongo import ReplaceOne

from config.configMongoDB.mongoDB import getMongoClient


# Database settings.
databaseName = "sunnysRag"
documentCollectionName = "datasetDocuments"
chunkCollectionName = "datasetChunks"
batchSize = 500

# Adjustable chunking settings.
chunkSize = 500
chunkOverlap = 50


# RecursiveCharacterTextSplitter prefers these boundaries in order.
# It does not detect sentences or Markdown headings unless they are listed here.
textSplitter = RecursiveCharacterTextSplitter(
    chunk_size=chunkSize,
    chunk_overlap=chunkOverlap,
    length_function=len,
    separators=[
        "\n#",
        "\n\n",
        "\n",
        ". ",
        " ",
        "",
    ],
)


def splitDocument(pageContent: str) -> list[str]:
    # Reject empty documents.
    if not isinstance(pageContent, str) or not pageContent.strip():
        raise ValueError("Document contains no valid text.")

    # Keep short documents whole.
    if len(pageContent) <= chunkSize:
        return [pageContent]

    # Split longer documents.
    return textSplitter.split_text(pageContent)


def storeDocumentChunks(chunkCollection, document: dict) -> int:
    # Preserve the original document identity.
    sourceDocumentId = document["_id"]

    # Divide the document only when necessary.
    chunks = splitDocument(document["pageContent"])

    operations = []

    # Prepare one MongoDB record per chunk.
    for chunkIndex, chunkText in enumerate(chunks):
        chunkRecord = {
            "sourceFileName": document["sourceFileName"],
            "sourceDocumentId": sourceDocumentId,
            "chunkIndex": chunkIndex,
            "pageContent": chunkText,
            "metadata": document["metadata"],
        }

        # Update an existing chunk or insert a new one.
        operations.append(
            ReplaceOne(
                {
                    "sourceDocumentId": sourceDocumentId,
                    "chunkIndex": chunkIndex,
                },
                chunkRecord,
                upsert=True,
            )
        )

    # Store the replacement chunks before removing outdated ones.
    for startIndex in range(0, len(operations), batchSize):
        operationBatch = operations[startIndex : startIndex + batchSize]
        chunkCollection.bulk_write(operationBatch)

    # Remove leftover chunks if the document now produces fewer chunks.
    chunkCollection.delete_many(
        {
            "sourceDocumentId": sourceDocumentId,
            "chunkIndex": {"$gte": len(chunks)},
        }
    )

    return len(chunks)


def splitAndStoreDocuments() -> None:
    # Connect to our existing database.
    database = getMongoClient()[databaseName]

    documentCollection = database[documentCollectionName]
    chunkCollection = database[chunkCollectionName]

    # Prevent duplicate chunk identities.
    chunkCollection.create_index(
        [
            ("sourceDocumentId", 1),
            ("chunkIndex", 1),
        ],
        unique=True,
    )

    # Discover the stored source files.
    sourceFileNames = documentCollection.distinct("sourceFileName")

    totalDocuments = 0
    totalChunks = 0

    # Process one source file at a time.
    for sourceFileName in sourceFileNames:
        documentCount = 0
        chunkCount = 0

        # Read documents gradually instead of loading everything into RAM.
        documents = documentCollection.find(
            {
                "sourceFileName": sourceFileName,
            }
        ).batch_size(batchSize)

        # Split and store each document.
        for document in documents:
            storedChunks = storeDocumentChunks(chunkCollection, document)
            documentCount += 1
            chunkCount += storedChunks

        totalDocuments += documentCount
        totalChunks += chunkCount

        print(f"{sourceFileName}: {documentCount} documents -> {chunkCount} chunks")

    print(f"Total documents: {totalDocuments}")
    print(f"Total chunks: {totalChunks}")


if __name__ == "__main__":
    splitAndStoreDocuments()
