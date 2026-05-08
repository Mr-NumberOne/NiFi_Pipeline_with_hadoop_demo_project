# Comprehensive NiFi Workflow Configuration Guide

This guide provides an in-depth, step-by-step walkthrough for configuring each Apache NiFi component in your financial transaction pipeline. Every single property includes the data engineering reasoning (the "Why") behind it.

---

## 🏗️ 1. Global Setup: Database Connection Pool

Before adding processors, NiFi needs a centralized way to connect to PostgreSQL. We use a **Controller Service** for this.

**Why use a Controller Service instead of putting database details directly in the processor?** 
Opening a new database connection takes time. Instead of NiFi opening and closing a connection for every single transaction file, the "pool" keeps a handful of connections open all the time. It makes the pipeline incredibly fast.

### Configuration Properties:
- **Database Connection URL**: `jdbc:postgresql://postgres:5432/nifi_db`
  * **Why?** This tells the driver how to find the database. `postgres` is the container name inside the Docker network. Even though we mapped the external port to `6432` for local tools, inside the internal Docker network, Postgres still listens on its default port `5432`.
- **Database Driver Class Name**: `org.postgresql.Driver`
  * **Why?** This specifies which Java class inside the downloaded JAR file should be executed to handle the connection logic.
- **Database Driver Location(s)**: `/opt/nifi/nifi-current/drivers/postgresql-42.7.11.jar`
  * **Why?** NiFi doesn't come with PostgreSQL drivers built-in due to licensing. This points NiFi to the exact file we downloaded and mounted into the container.
- **Database User**: `postgres`
  * **Why?** Matches the `POSTGRES_USER` environment variable in `docker-compose.yml`.
- **Password**: `root`
  * **Why?** Matches the `POSTGRES_PASSWORD` environment variable.

---

## 📥 2. Ingestion: `GetFile` Processor

This processor watches your local directory and pulls new files into the NiFi flow.

### Configuration Details:

**Tab 1: Scheduling**
- **Scheduling Strategy**: `Timer driven`
  * **Why?** We want the processor to execute repeatedly on a fixed schedule.
- **Run Schedule**: `1 sec` 
  * **Why?** Financial transactions need low latency. Checking every second ensures near real-time ingestion without overloading the CPU.

**Tab 2: Properties**
- **Input Directory**: `/opt/nifi/nifi-current/shared_data/input`
  * **Why?** This is the internal container path that maps to your local `shared_data/input` folder where the Python script is writing files.
- **File Filter**: `.*\.json` 
  * **Why?** Your local OS might create hidden files (like `.DS_Store`), or the generator might create a temporary file while writing. This Regular Expression ensures NiFi only grabs valid JSON files.
- **Keep Source File**: `false` 
  * **Why?** If true, NiFi would read `txn1.json`, process it, and leave it. A second later, it would read the exact same file again, resulting in infinite duplicates. Setting it to `false` means NiFi deletes the file after reading it, acting as a queue.
- **Polling Interval**: `0 sec`
  * **Why?** We rely on the "Run Schedule" (1 sec) to pace the processor. We don't want an artificial delay once the processor is triggered.
- **Ignore Hidden Files**: `true`
  * **Why?** Prevents NiFi from crashing if it tries to ingest OS-level hidden system files.
- **Minimum File Age**: `0 sec`
  * **Why?** We want the file the moment it's created. We assume the Python script writes it instantly.

---

## 🔍 3. Parsing: `EvaluateJsonPath` Processor

This processor reads the content of the JSON file and extracts specific fields into NiFi's memory.

### Configuration Details:

**Tab 1: Settings**
- **Automatically Terminate Relationships**: Check `failure` and `unmatched`.
  * **Why?** If a JSON file is broken (`failure`) or doesn't have the fields we expect (`unmatched`), we drop it to prevent pipeline crashes. In a real production system, you'd route these to an error-handling folder.

**Tab 2: Properties**
- **Destination**: `flowfile-attribute` 
  * **Why?** Every piece of data in NiFi has two parts: **Content** (the payload) and **Attributes** (hidden variables). If we extracted to *content*, we would overwrite the JSON, ruining the file before we send it to Hadoop. By extracting to *attributes*, we keep the JSON intact but attach variables (like `txn.amount`) that the SQL processor can use.
- **Return Type**: `auto-detect`
  * **Why?** Allows NiFi to decide if the extracted value is a String, Number, or Boolean based on the JSON structure.

**Custom Dynamic Properties (Click `+` to add):**
- **`txn.id` -> `$.id`**
  * **Why?** Extracts the `id` field from the root (`$`) of the JSON and saves it as a variable named `txn.id`.
- **`txn.timestamp` -> `$.transaction_timestamp`**
  * **Why?** Same logic; grabs the timestamp.
- **`txn.sender` -> `$.sender`**
  * **Why?** Same logic; grabs the sender.
- **`txn.receiver` -> `$.receiver`**
  * **Why?** Same logic; grabs the receiver.
- **`txn.amount` -> `$.amount`**
  * **Why?** Same logic; grabs the decimal amount.
- **`txn.currency` -> `$.currency`**
  * **Why?** Same logic; grabs the currency type.
- **`txn.status` -> `$.status`**
  * **Why?** Same logic; grabs the transaction status.

---

## 💾 4. Database Storage: `PutSQL` Processor

This processor takes the extracted attributes and executes an `INSERT` statement against PostgreSQL.

### Configuration Details:

**Tab 1: Settings**
- **Automatically Terminate Relationships**: Check `failure` and `retry`.
  * **Why?** If the database is completely down (`retry`) or the SQL is invalid (`failure`), we drop the file for this assignment's simplicity rather than clogging up the queue indefinitely.

**Tab 2: Properties**
- **JDBC Connection Pool**: Select the `DBCPConnectionPool` you created in Step 1.
  * **Why?** Tells the processor to use the optimized, pre-opened connections we established earlier.
- **SQL Statement**: 
  ```sql
  INSERT INTO transactions (id, transaction_timestamp, sender, receiver, amount, currency, status) 
  VALUES ('${txn.id}', '${txn.timestamp}', '${txn.sender}', '${txn.receiver}', ${txn.amount}, '${txn.currency}', '${txn.status}')
  ```
  * **Why?** This is NiFi Expression Language. For every single file that passes through, NiFi dynamically swaps `${txn.id}` with the actual variable we extracted in `EvaluateJsonPath`. Notice that `amount` doesn't have quotes around it because it's a decimal, while the strings do.
- **Support Fragmented Transactions**: `false`
  * **Why?** We are processing individual FlowFiles. We don't have SQL statements split across multiple pieces.
- **Transaction Timeout**: `30 sec`
  * **Why?** If the database hangs, NiFi will give up after 30 seconds rather than freezing the entire pipeline forever.
- **Batch Size**: `100`
  * **Why?** It groups 100 inserts together and sends them to Postgres in a single network trip. This is drastically faster and uses less CPU than doing 100 individual round-trips.

---

## 🐘 5. Data Lake Archival: `PutHDFS` Processor

This processor takes the original raw JSON file (its Content) and saves a copy into the Hadoop cluster.

### Configuration Details:

**Tab 1: Settings**
- **Automatically Terminate Relationships**: Check `failure`. Only check `success` if you are NOT using Step 7.
  * **Why?** If you are using Step 7 (`PutFile`), the `success` data needs to flow to the next processor. If this is the final step, you terminate it to prevent data from getting stuck.

**Tab 2: Properties**
- **Hadoop Configuration Resources**: `/opt/nifi/nifi-current/conf/hadoop/core-site.xml,/opt/nifi/nifi-current/conf/hadoop/hdfs-site.xml`
  * **Why?** NiFi needs the "map" to know how to talk to Hadoop. These XML files define the NameNode location and Hadoop settings.
- **Directory**: `/data/transactions/${now():format('yyyy/MM/dd')}`
  * **Why?** This is a Big Data best practice called **Partitioning**. If you dump 10 million transactions into a single `/data/` folder, Hadoop becomes extremely slow. By using NiFi's `${now()}` function to dynamically create folders based on the current date, analysts can query specific days instantly.
- **Conflict Resolution Strategy**: `replace` 
  * **Why?** If for some reason a file with the exact same name already exists in Hadoop, we overwrite it rather than crashing the processor.
- **Block Size**: Leave empty
  * **Why?** Leaving it empty tells NiFi to inherit the default block size defined in your `hdfs-site.xml` (usually 128MB).
- **Replication Strategy**: `2` 
  * **Why?** Hadoop normally replicates data 3 times across different servers for safety. Since we only configured 2 Datanodes in Docker (to save your laptop's memory), we must explicitly tell Hadoop to only expect 2 copies, otherwise it will throw an under-replicated warning.

---



---

## 📁 7. Local Archival: `PutFile` Processor (Optional)

This processor takes the file after it has been stored in Hadoop and saves a copy to your local `processed` folder.

### Configuration Details:

**Tab 1: Settings**
- **Automatically Terminate Relationships**: Check `success` and `failure`.
  * **Why?** This is the absolute end of the pipeline.

**Tab 2: Properties**
- **Directory**: `/opt/nifi/nifi-current/shared_data/processed`
  * **Why?** This maps to your local `shared_data/processed` folder.
- **Conflict Resolution Strategy**: `replace`
  * **Why?** Overwrites the file if a duplicate somehow ends up here.

---

## 🔗 8. Connecting the Flow (Relationships)

To link processors, hover over one, click the arrow icon that appears, and drag it to the next processor.

1. **GetFile** to **EvaluateJsonPath**
   - Check the `success` relationship.
   - *Why?* We only want to parse files that were successfully ingested.
2. **EvaluateJsonPath** to **PutSQL**
   - Check the `matched` relationship.
   - *Why?* We only want to insert files into the database if the JSON paths (`$.id`, etc.) were successfully found and extracted.
3. **PutSQL** to **PutHDFS**
   - Check the `success` relationship.
   - *Why?* We only archive the file to Hadoop if it successfully made it into the PostgreSQL database.
4. **PutHDFS** to **PutFile** *(If using Step 7)*
   - Check the `success` relationship.
   - *Why?* We only save a local processed copy if the Hadoop archival was successful.

*(If you are NOT using Step 7, make sure to check the `success` relationship in the Settings tab of PutHDFS to Auto-Terminate it).*
