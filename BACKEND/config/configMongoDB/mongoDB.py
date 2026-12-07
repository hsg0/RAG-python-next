# FILE: mongoDB.py
# LOCATION: BACKEND/config/configMongoDB/mongoDB.py
# WHY: Connects this backend to MongoDB, keeps one shared pool inside the free-cluster limit, and reconnects if that connection drops.
# WHAT: Builds one MongoDB client from the environment and retries the connection with a longer wait after each failure.
# HOW: Uses pymongo and python-dotenv. Input is MONGO_URI from BACKEND/.env. Output is the shared client. A healthy client stays open. A failed client is replaced.
# WHEN: Import connectMongoClient() when the API starts. Import getMongoClient() when a controller needs the database.
# WHERE: Called by BACKEND/main.py and future controllers. It talks to the MongoDB Atlas deployment named in the environment file.

from pathlib import Path
import os
import time

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.server_api import ServerApi

# parents[2] is BACKEND/, because this file lives in BACKEND/config/configMongoDB/.
environmentFilePath = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(environmentFilePath)

# Atlas Free clusters allow 500 connections for the whole cluster.
# A free cluster has 3 replica-set members, and this driver keeps one pool per member.
# 50 connections stay free for Atlas itself and a database tool. 450 / 3 = 150 per pool.
freeClusterConnectionLimit = 500
replicaSetMemberCount = 3
reservedConnectionCount = 50
maximumPoolSize = (freeClusterConnectionLimit - reservedConnectionCount) // replicaSetMemberCount

# Each failed attempt waits longer, then the wait stays at 30 seconds.
initialRetryDelaySeconds = 2
maximumRetryDelaySeconds = 30

# One client for the whole process. Creating another client would open another set of pools.
sharedMongoClient = None


def createMongoClient() -> MongoClient:
    # The connection string stays in the environment file, including the password.
    mongoUri = os.getenv("MONGO_URI", "").strip()
    if len(mongoUri) == 0 or "<db_password>" in mongoUri:
        raise ValueError(
            "MONGO_URI is missing from BACKEND/.env. Add the MongoDB connection string there."
        )

    # serverSelectionTimeoutMS makes one attempt finish in 5 seconds.
    # The retry loop below then waits before the next attempt.
    return MongoClient(
        mongoUri,
        server_api=ServerApi("1"),
        maxPoolSize=maximumPoolSize,
        serverSelectionTimeoutMS=5000,
    )


def connectMongoClient() -> MongoClient:
    # Keep trying until the database answers. A missing connection string cannot succeed by waiting.
    global sharedMongoClient
    if sharedMongoClient is not None:
        return sharedMongoClient

    retryDelaySeconds = initialRetryDelaySeconds
    while True:
        mongoClient = None
        try:
            mongoClient = createMongoClient()
            mongoClient.admin.command("ping")
            sharedMongoClient = mongoClient
            print("Pinged your deployment. You successfully connected to MongoDB!")
            return sharedMongoClient
        except ValueError:
            if mongoClient is not None:
                mongoClient.close()
            raise
        except Exception:
            # Drop this failed client so the next attempt does not keep its sockets open.
            if mongoClient is not None:
                mongoClient.close()
            print(f"Could not connect to MongoDB. Trying again in {retryDelaySeconds} seconds.")
            time.sleep(retryDelaySeconds)
            retryDelaySeconds = min(retryDelaySeconds * 2, maximumRetryDelaySeconds)


def getMongoClient() -> MongoClient:
    # Reuse the open pool. If the connection has dropped, replace it and wait through the retry loop.
    global sharedMongoClient
    if sharedMongoClient is None:
        return connectMongoClient()

    try:
        sharedMongoClient.admin.command("ping")
        return sharedMongoClient
    except Exception:
        print("The MongoDB connection dropped. Trying to connect again.")
        failedMongoClient = sharedMongoClient
        sharedMongoClient = None
        failedMongoClient.close()
        return connectMongoClient()


def pingMongoDatabase() -> None:
    try:
        connectMongoClient()
    except ValueError as valueError:
        print(valueError)


if __name__ == "__main__":
    pingMongoDatabase()
