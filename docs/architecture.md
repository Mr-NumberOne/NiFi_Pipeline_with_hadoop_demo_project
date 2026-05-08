# System Architecture & Pipeline Flow

## 1. High-Level Infrastructure

This diagram shows how the local generator interacts with the Dockerized services.

```mermaid
graph TD
    subgraph Local_Machine [Local Machine]
        Gen[generator.py]
        SharedData[(shared_data/input)]
    end

    subgraph Docker_Network [Docker Infrastructure]
        NiFi[Apache NiFi]
        Postgres[(PostgreSQL)]
        HDFS_NN[Hadoop Namenode]
        HDFS_DN1[Hadoop Datanode 1]
        HDFS_DN2[Hadoop Datanode 2]
    end

    Gen -->|Writes Files| SharedData
    SharedData -.->|Volume Mount| NiFi
    NiFi -->|Insert Records| Postgres
    NiFi -->|Store Raw Files| HDFS_NN
    HDFS_NN --- HDFS_DN1
    HDFS_NN --- HDFS_DN2
```

---
**Visual Workflow Implementation:**
![NiFi Workflow Handling Messy Data](nifi%20workflow%20clean%20data.png)

---

## 2. NiFi Processor Flow Logic

This is the internal logic you should build inside the NiFi canvas.

```mermaid
graph LR
    A[GetFile] -->|Success| B[EvaluateJsonPath]
    B -->|Matched| C[PutSQL]
    C -->|Success| D[PutHDFS]
    D -->|Success| E[PutFile]
```

---

## 3. Component Details

| Component | Responsibility |
| :--- | :--- |
| **Generator** | Simulates real-time financial traffic; ensures specific naming conventions. |
| **Volume Mount** | Decouples the generator from Docker, allowing "Option A" connectivity. |
| **NiFi** | Acts as the "Traffic Controller," handling schema validation and routing. |
| **PostgreSQL** | Provides structured storage for fast querying and reporting. |
| **Hadoop** | Acts as the "Data Lake" for high-volume, long-term archival. |
