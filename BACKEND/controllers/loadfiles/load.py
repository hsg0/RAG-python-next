# FILE: load.py
# LOCATION: BACKEND/controllers/loadfiles/load.py
# WHY: Turns every supported dataset file into stored knowledge the RAG system can search later.
# WHAT: Chooses a loader from the file type, turns the file into LangChain documents, and saves those documents in MongoDB.
# HOW: CSVLoader reads CSV rows, TextLoader reads plain text, and UnstructuredLoader reads PDF, Word, HTML, and Markdown on this machine. Input is BACKEND/config/datasets. Output is documents in sunnysRag.datasetDocuments.
# WHEN: Run this file directly after the dataset files change.
# WHERE: Calls getMongoClient() in BACKEND/config/configMongoDB/mongoDB.py. It does not split text, create embeddings, or answer questions.

from pathlib import Path

from langchain_community.document_loaders import CSVLoader, TextLoader
from langchain_core.documents import Document
from langchain_unstructured import UnstructuredLoader

from config.configMongoDB.mongoDB import getMongoClient

# parents[2] is BACKEND/, because this file lives in BACKEND/controllers/loadfiles/.
datasetDirectoryPath = Path(__file__).resolve().parents[2] / "config" / "datasets"
databaseName = "sunnysRag"
collectionName = "datasetDocuments"
insertBatchSize = 500

# Change these when a dataset needs a different encoding or a different processing place.
# partitionViaApi stays False so PDF, Word, HTML, and Markdown are read on this machine.
csvEncoding = "utf-8"
textEncoding = "utf-8"
partitionViaApi = False
#

# Add a new extension here when we start accepting another file type.
csvFileExtensions = {".csv"}
textFileExtensions = {".txt"}
unstructuredFileExtensions = {".pdf", ".docx", ".html", ".htm", ".md"}


def listDatasetFiles() -> list[Path]:
    # Only real files are loaded. A hidden file is not a dataset.
    if not datasetDirectoryPath.is_dir():
        raise FileNotFoundError(f"The datasets folder is missing: {datasetDirectoryPath}")

    datasetFiles = [
        datasetFilePath
        for datasetFilePath in sorted(datasetDirectoryPath.iterdir())
        if datasetFilePath.is_file() and not datasetFilePath.name.startswith(".")
    ]
    if len(datasetFiles) == 0:
        raise ValueError(f"The datasets folder has no files to load: {datasetDirectoryPath}")
    return datasetFiles


def loadCsvFile(datasetFilePath: Path) -> list[Document]:
    # One CSV row becomes one document. The row already has the fields we want to search later.
    csvLoader = CSVLoader(file_path=str(datasetFilePath), encoding=csvEncoding)
    return csvLoader.load()


def loadTextFile(datasetFilePath: Path) -> list[Document]:
    # A plain text file becomes one document containing the whole file.
    textLoader = TextLoader(file_path=str(datasetFilePath), encoding=textEncoding)
    return textLoader.load()


def loadUnstructuredFile(datasetFilePath: Path) -> list[Document]:
    # Each extracted element, paragraph, or table becomes one document.
    # partitionViaApi is False, so the file is not sent to an outside service.
    unstructuredLoader = UnstructuredLoader(
        file_path=str(datasetFilePath),
        partition_via_api=partitionViaApi,
    )
    return unstructuredLoader.load()


def loadDatasetFile(datasetFilePath: Path) -> list[Document]:
    # The extension decides which loader runs. The three loaders all return Document objects.
    fileExtension = datasetFilePath.suffix.lower()
    if fileExtension in csvFileExtensions:
        return loadCsvFile(datasetFilePath)
    if fileExtension in textFileExtensions:
        return loadTextFile(datasetFilePath)
    if fileExtension in unstructuredFileExtensions:
        return loadUnstructuredFile(datasetFilePath)

    supportedExtensions = sorted(csvFileExtensions | textFileExtensions | unstructuredFileExtensions)
    raise ValueError(
        f"{datasetFilePath.name} uses {fileExtension or 'no extension'}, which is not supported yet. "
        f"Supported types: {', '.join(supportedExtensions)}. More file types will be added over time."
    )


def plainMetadata(metadata: dict) -> dict:
    # MongoDB stores simple values. Unstructured element details are turned into text when needed.
    plainValues = {}
    for metadataKey, metadataValue in metadata.items():
        if isinstance(metadataValue, (str, int, float, bool)) or metadataValue is None:
            plainValues[str(metadataKey)] = metadataValue
        else:
            plainValues[str(metadataKey)] = str(metadataValue)
    return plainValues


def storeDatasetDocuments(datasetFilePath: Path, documents: list[Document]) -> int:
    # Every loader uses this one write path.
    # The previous copy of this file is removed first so a second run does not duplicate it.
    datasetCollection = getMongoClient()[databaseName][collectionName]
    datasetCollection.delete_many({"sourceFileName": datasetFilePath.name})

    records = []
    for document in documents:
        pageContent = document.page_content.strip()
        if len(pageContent) == 0:
            continue
        records.append(
            {
                "sourceFileName": datasetFilePath.name,
                "pageContent": pageContent,
                "metadata": plainMetadata(document.metadata),
            }
        )

    if len(records) == 0:
        return 0

    for startIndex in range(0, len(records), insertBatchSize):
        recordBatch = records[startIndex : startIndex + insertBatchSize]
        datasetCollection.insert_many(recordBatch)
    return len(records)


def loadAndProcessDatasets() -> None:
    # Each file is loaded, turned into documents, and stored before the next file starts.
    for datasetFilePath in listDatasetFiles():
        documents = loadDatasetFile(datasetFilePath)
        storedDocumentCount = storeDatasetDocuments(datasetFilePath, documents)
        print(f"{datasetFilePath.name}: stored {storedDocumentCount} documents.")


if __name__ == "__main__":
    loadAndProcessDatasets()
