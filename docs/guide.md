# Step-by-Step Guide: Financial Transaction Pipeline

Welcome to the team, intern! This guide will take you from zero to a fully functioning data pipeline. Follow every detail carefully.

## Directory Map Overview
Before you start, familiarize yourself with the project structure:
- `/generator`: Local script to simulate transactions.
- `/shared_data/input`: Watch folder for NiFi.
- `/shared_data/processed`: Archive folder for NiFi.
- `/nifi/drivers`: Put your PostgreSQL JDBC jar here.
- `/nifi/extensions`: Put your Hadoop NAR files here.
- `/postgres`: Database initialization scripts.

---

## Prerequisites
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running.
- [Python 3.x](https://www.python.org/downloads/) installed on your local machine.

---

## Step 1: Prepare Drivers and Extensions

NiFi requires custom drivers and extensions to connect to PostgreSQL and Hadoop.

**1. PostgreSQL JDBC Driver**
1. Download the JDBC Driver (JAR file) from [here](https://jdbc.postgresql.org/download/).
2. Place the `.jar` file inside the `nifi/drivers/` folder in your project directory.

**2. Hadoop NAR Extensions**
NiFi 2.x does not come with Hadoop processors (`PutHDFS`) out of the box. 
If you are on Windows, open PowerShell in the project root and run:
```powershell
Invoke-WebRequest -Uri "https://repo1.maven.org/maven2/org/apache/nifi/nifi-hadoop-libraries-nar/2.9.0/nifi-hadoop-libraries-nar-2.9.0.nar" -OutFile ".\nifi\extensions\nifi-hadoop-libraries-nar-2.9.0.nar"

Invoke-WebRequest -Uri "https://repo1.maven.org/maven2/org/apache/nifi/nifi-hadoop-nar/2.9.0/nifi-hadoop-nar-2.9.0.nar" -OutFile ".\nifi\extensions\nifi-hadoop-nar-2.9.0.nar"
```
*Note: If you are not on Windows, manually download these two 2.9.0 NARs from Maven Central and place them in `nifi/extensions/`.*

---

## Step 2: Start the Docker Cluster

Open your terminal in the `nifi_project` folder and run:

```bash
docker-compose up -d
```

This will start:
- **NiFi**: `https://localhost:9443` (Username: `admin`, Password: `amaama_password123`)
- **Postgres**: On port `6432` (External) / `5432` (Internal)
- **Hadoop**: Namenode Web UI at `http://localhost:9870`

---

## Step 3: Extract Hadoop Configuration Files

NiFi needs to know the exact topology of your Hadoop cluster. We can extract `core-site.xml` and `hdfs-site.xml` directly from the running Namenode container.

Run these commands in your terminal:
```bash
# Copy core-site.xml from the namenode container into your local folder
docker cp namenode:/etc/hadoop/core-site.xml ./nifi/conf/hadoop/

# Copy hdfs-site.xml from the namenode container into your local folder
docker cp namenode:/etc/hadoop/hdfs-site.xml ./nifi/conf/hadoop/
```
Because of Docker volumes, NiFi will immediately see these files.

*(Note: If you don't see PutHDFS in NiFi yet, run `docker-compose down` and `docker-compose up -d` to reboot the container so it registers the NAR files).*

---

## Step 4: Run the Local Data Generator

Open a **new** terminal on your local machine and navigate to the `generator` folder:

```bash
python generator.py
```

You should see it generating `.json` files in the `shared_data/input` folder.

---

## Step 5: Configure the NiFi Flow

1. Access NiFi at `https://localhost:9443`.
2. Follow the exhaustive configuration guide found in **`docs/nifi_workflow_configuration.md`**.
   * You will build **two** separate flows:
     * **Primary**: `ListFile` -> `FetchFile` -> `EvaluateJsonPath` -> `RouteOnAttribute` -> `UpdateAttribute` (data cleaning) -> `PutSQL` -> `PutHDFS`
     * **Secondary**: `QueryDatabaseTable` -> `PutFile` (incremental extraction to satisfy requirement 7).

---

## Step 6: Verify the Data & Useful Commands

Once your flow is running, use these commands to verify data integrity:

### View NiFi Logs
```bash
docker-compose logs -f nifi
```

### Check PostgreSQL
Connect to your postgres container and query the table:
```bash
docker exec -it postgres_db psql -U postgres -d nifi_db -c "SELECT * FROM transactions;"
```

### Check Hadoop (HDFS)
List the files recursively inside the Hadoop container:
```bash
docker exec -it namenode hdfs dfs -ls -R /data/transactions
```
