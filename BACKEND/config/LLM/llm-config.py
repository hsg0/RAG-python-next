# FILE: llm-config.py
# LOCATION: BACKEND/config/LLM/llm-config.py
# WHY: Keeps both local language models inside this project and lets one file choose, tune, and load a single model onto the RTX 5060.
# WHAT: Stores separate Qwen and Gemma tuning values, checks the selected GGUF file, and creates one llama.cpp model on the GPU.
# HOW: Uses llama-cpp-python. Input is a model name and a prompt. Output is a Llama object or generated text. The other model is closed before a switch, and the loaded model is closed when this process exits.
# WHEN: Import this module when a controller needs to generate an answer or switch models.
# WHERE: Called by future chat controllers and by main.py during server shutdown. Reads GGUF files in BACKEND/LLM-Models. Does not download models and does not call a model provider.

import atexit
import ctypes
import sysconfig
from pathlib import Path

# Linux only searches LD_LIBRARY_PATH from process start. Load the CUDA 13
# libraries first so llama.cpp can place the model on the RTX 5060.
cudaLibraryDirectory = Path(sysconfig.get_paths()["purelib"]) / "nvidia" / "cu13" / "lib"
cudaLibraryFileNames = (
    "libnvJitLink.so.13",
    "libcudart.so.13",
    "libcublasLt.so.13",
    "libcublas.so.13",
)
for cudaLibraryFileName in cudaLibraryFileNames:
    cudaLibraryPath = cudaLibraryDirectory / cudaLibraryFileName
    if not cudaLibraryPath.is_file():
        raise RuntimeError(
            "The CUDA library needed by the RTX 5060 is missing: "
            f"{cudaLibraryPath}"
        )
    ctypes.CDLL(str(cudaLibraryPath), mode=ctypes.RTLD_GLOBAL)

import llama_cpp.llama_cpp as llamaCpp
from llama_cpp import Llama

# parents[2] is BACKEND/, because this file lives in BACKEND/config/LLM/.
modelDirectoryPath = Path(__file__).resolve().parents[2] / "LLM-Models"

# contextTokenCount is used when the model is loaded. The other values are used
# later, when generateText() asks the loaded model for an answer.
# Edit the dictionary for the model you want to change. The other model is left alone.
tuneQwen = {
    "temperature": 0.2,
    "topP": 0.9,
    "topK": 40,
    "repeatPenalty": 1.1,
    "maxTokens": 512,
    "contextTokenCount": 8192,
}

# Gemma 4 12B is the Q3_K_M file. 8192 tokens fits the 8 GB RTX 5060 Laptop.
# A much larger contextTokenCount can push this model out of GPU memory.
tuneGemma = {
    "temperature": 0.2,
    "topP": 0.9,
    "topK": 40,
    "repeatPenalty": 1.1,
    "maxTokens": 512,
    "contextTokenCount": 8192,
}

# File sizes are the exact byte counts from Hugging Face.
# A different size means the download was interrupted.
languageModelChoices = {
    "qwen35NineB": {
        "fileName": "Qwen_Qwen3.5-9B-Q4_K_M.gguf",
        "fileSizeInBytes": 6169341984,
        "tuning": tuneQwen,
    },
    "gemma4TwelveB": {
        "fileName": "gemma-4-12b-it-Q3_K_M.gguf",
        "fileSizeInBytes": 5693872960,
        "tuning": tuneGemma,
    },
}

# Change this name to switch the default model.
selectedLanguageModelName = "qwen35NineB"

# Only one Llama object is kept. The 8 GB GPU cannot hold both models.
loadedLanguageModel = None
loadedLanguageModelName = None


def requireRtx5060Offload() -> None:
    # The CUDA wheel reports GPU offload support and includes CUDA in its system info.
    # A CPU-only build would otherwise keep the model in system RAM.
    gpuOffloadIsAvailable = bool(llamaCpp.llama_supports_gpu_offload())
    systemInfo = llamaCpp.llama_print_system_info().decode("utf-8", errors="replace")
    if not gpuOffloadIsAvailable or "CUDA" not in systemInfo:
        raise RuntimeError(
            "The language model cannot be placed on the RTX 5060. "
            "The installed llama-cpp-python build does not provide CUDA offload."
        )


def validateTuning(tuning: dict) -> None:
    # Stop a mistyped tuning value before llama.cpp accepts it and behaves unexpectedly.
    requiredTuningKeys = (
        "temperature",
        "topP",
        "topK",
        "repeatPenalty",
        "maxTokens",
        "contextTokenCount",
    )
    for tuningKey in requiredTuningKeys:
        if tuningKey not in tuning:
            raise ValueError(f"The tuning dictionary is missing {tuningKey}.")

    if tuning["temperature"] < 0:
        raise ValueError("temperature cannot be negative.")
    if not 0 <= tuning["topP"] <= 1:
        raise ValueError("topP must be from 0 through 1.")
    if tuning["topK"] < 1:
        raise ValueError("topK must be at least 1.")
    if tuning["repeatPenalty"] <= 0:
        raise ValueError("repeatPenalty must be greater than 0.")
    if tuning["maxTokens"] < 1:
        raise ValueError("maxTokens must be at least 1.")
    if tuning["contextTokenCount"] < 1:
        raise ValueError("contextTokenCount must be at least 1.")


def releaseLanguageModel() -> None:
    # close() frees the GGUF weights and the context cache on the RTX 5060.
    # Calling this again is safe after the model has already been released.
    global loadedLanguageModel, loadedLanguageModelName
    if loadedLanguageModel is None:
        return

    loadedLanguageModel.close()
    loadedLanguageModel = None
    loadedLanguageModelName = None


def loadLanguageModel(
    languageModelName: str = selectedLanguageModelName,
    reloadModel: bool = False,
) -> Llama:
    global loadedLanguageModel, loadedLanguageModelName

    # The caller asks for one installed model by name. An unknown name stops here.
    if languageModelName not in languageModelChoices:
        availableNames = ", ".join(languageModelChoices.keys())
        raise ValueError(
            f"Unknown language model '{languageModelName}'. Available models: {availableNames}."
        )

    # The same loaded model can answer again. reloadModel=True reads the tuning again,
    # which is how an edited contextTokenCount takes effect without restarting Python.
    if (
        loadedLanguageModel is not None
        and loadedLanguageModelName == languageModelName
        and not reloadModel
    ):
        return loadedLanguageModel

    selectedLanguageModel = languageModelChoices[languageModelName]
    tuning = selectedLanguageModel["tuning"]
    validateTuning(tuning)
    requireRtx5060Offload()

    modelFilePath = modelDirectoryPath / selectedLanguageModel["fileName"]
    expectedModelFileSizeInBytes = selectedLanguageModel["fileSizeInBytes"]

    # Stop before llama.cpp tries to read a missing or half-written model file.
    if not modelFilePath.is_file():
        raise FileNotFoundError(f"The language model file is missing: {modelFilePath}")

    modelFileSizeInBytes = modelFilePath.stat().st_size
    if modelFileSizeInBytes != expectedModelFileSizeInBytes:
        raise ValueError(
            "The language model file is incomplete. "
            f"Expected {expectedModelFileSizeInBytes} bytes, found {modelFileSizeInBytes} bytes "
            f"at {modelFilePath}."
        )

    # Free the model that is already on the GPU before the new weights are loaded.
    releaseLanguageModel()

    # main_gpu=0 is the RTX 5060. This CUDA build does not use the AMD integrated GPU.
    # n_gpu_layers=-1 places every model layer on that NVIDIA GPU.
    loadedLanguageModel = Llama(
        model_path=str(modelFilePath),
        n_gpu_layers=-1,
        main_gpu=0,
        offload_kqv=True,
        n_ctx=tuning["contextTokenCount"],
        n_batch=512,
        verbose=False,
    )
    loadedLanguageModelName = languageModelName
    return loadedLanguageModel


def generateText(
    languageModel: Llama,
    promptText: str,
    languageModelName: str = selectedLanguageModelName,
) -> str:
    # Use the tuning block for the requested model, not the other model's values.
    if languageModelName not in languageModelChoices:
        availableNames = ", ".join(languageModelChoices.keys())
        raise ValueError(
            f"Unknown language model '{languageModelName}'. Available models: {availableNames}."
        )
    if loadedLanguageModelName is not None and languageModelName != loadedLanguageModelName:
        raise ValueError(
            f"The loaded model is {loadedLanguageModelName}, not {languageModelName}."
        )
    if not promptText or len(promptText.strip()) == 0:
        raise ValueError("The prompt text is empty.")

    tuning = languageModelChoices[languageModelName]["tuning"]
    validateTuning(tuning)
    completion = languageModel.create_completion(
        prompt=promptText,
        max_tokens=tuning["maxTokens"],
        temperature=tuning["temperature"],
        top_p=tuning["topP"],
        top_k=tuning["topK"],
        repeat_penalty=tuning["repeatPenalty"],
    )
    return completion["choices"][0]["text"]


# Process exit, including a normal server shutdown, releases the GPU weights.
atexit.register(releaseLanguageModel)
