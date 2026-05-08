# Financial Transaction Data Pipeline

## 📖 Project Overview
This project is a comprehensive data engineering pipeline built to simulate, ingest, transform, and store high-volume financial transactions. It demonstrates the integration of a custom Python data generator with enterprise-grade data tools running inside a Dockerized environment.

The pipeline captures raw JSON financial transactions, parses the data on the fly using **Apache NiFi**, routes the structured fields into a **PostgreSQL** relational database for fast querying, and simultaneously archives the raw files into a multi-node **Hadoop (HDFS)** cluster for long-term storage.

## 🏗️ Architecture Stack
- **Data Generation**: Python 3 (Local Simulator)
- **Data Orchestration**: Apache NiFi 2.x
- **Relational Storage**: PostgreSQL 13
- **Data Lake / Big Data**: Apache Hadoop (1 Namenode, 2 Datanodes)
- **Infrastructure**: Docker & Docker Compose

## 🗂️ Repository Structure
```text
nifi_project/
├── .gitignore               # Git ignore rules for data and binaries
├── docker-compose.yml       # Orchestrates NiFi, Postgres, and Hadoop
├── .env                     # Global environment variables
├── hadoop.env               # Hadoop-specific configuration
├── generator/
│   └── generator.py         # Python script simulating real-time transactions
├── nifi/
│   ├── conf/hadoop/         # HDFS connection configuration files
│   ├── drivers/             # JDBC drivers for PostgreSQL
│   └── extensions/          # Custom NiFi NAR files (Hadoop processors)
├── postgres/
│   └── init.sql             # SQL script to initialize the database schema
├── project_requirements/    # Original assignment instructions
├── samples/                 # Examples of raw and transformed data
├── shared_data/
│   ├── input/               # Shared volume where Python writes and NiFi reads
│   └── processed/           # Archive volume for successfully processed files
└── docs/                    # Detailed documentation and guides
    ├── architecture.md      # System diagrams and flow logic
    ├── design_decisions.md  # Explanations of engineering choices
    ├── guide.md             # Master step-by-step setup guide
    └── nifi_workflow_configuration.md # Deep dive into NiFi processor settings
```

## 🚀 Getting Started

### 1. Prerequisites
- **Docker** and **Docker Compose** installed.
- **Python 3.x** installed locally.
- Download the [PostgreSQL JDBC Driver](https://jdbc.postgresql.org/download/) and place it in `./nifi/drivers/`.

### 2. Start the Infrastructure
Launch the entire stack using Docker Compose:
```bash
docker-compose up -d
```
*Note: The PostgreSQL database will automatically initialize with the required tables via the `init.sql` script on the first run.*

### 3. Start the Data Generator
In a separate terminal, run the Python simulator to start generating financial transactions:
```bash
python generator/generator.py
```
This script writes `<timestamp>.json` files into the `shared_data/input` directory.

### 4. Configure Apache NiFi
1. Access the NiFi Web UI at **`https://localhost:9443/nifi`** (Credentials: `admin` / `amaama_password123`).
2. Build the data flow using the comprehensive instructions found in `docs/nifi_workflow_configuration.md`.
3. Start your processors and watch the data flow in real-time!

## 📊 Verification
- **To check PostgreSQL**: Connect to `localhost:6432` using any SQL client (like DBeaver or pgAdmin) and query the `transactions` table.
- **To check Hadoop**: Access the Namenode UI at `http://localhost:9870` and browse the HDFS file system to see your archived JSON files.

## 📚 Documentation
For deeper insights into how to configure and run this project, please refer to the files in the `docs/` folder.

#copyrights
