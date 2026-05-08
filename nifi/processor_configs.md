# NiFi Processor Configuration Details

Use these exact values when setting up your processors on the NiFi canvas.

---

### 1. GetFile
- **Input Directory**: `/opt/nifi/nifi-current/shared_data/input`
- **File Filter**: `.*\.json`
- **Keep Source File**: `false`
- **Polling Interval**: `1 sec`

---

### 2. EvaluateJsonPath (Destination: flowfile-attribute)
- **id**: `$.id`
- **transaction_timestamp**: `$.transaction_timestamp`
- **sender**: `$.sender`
- **receiver**: `$.receiver`
- **amount**: `$.amount`
- **currency**: `$.currency`
- **status**: `$.status`

---

### 3. PutSQL
- **JDBC Connection Pool**: (Create new DBCPConnectionPool)
  - **URL**: `jdbc:postgresql://postgres:5432/nifi_db`
  - **Class**: `org.postgresql.Driver`
  - **Location**: `/opt/nifi/nifi-current/drivers/postgresql-42.7.2.jar`
  - **User**: `postgres`
  - **Password**: `root`
- **SQL Statement**: 
  `INSERT INTO transactions (id, transaction_timestamp, sender, receiver, amount, currency, status) VALUES ('${id}', '${transaction_timestamp}', '${sender}', '${receiver}', ${amount}, '${currency}', '${status}')`

---

### 4. PutHDFS
- **Hadoop Configuration Resources**: (Leave blank if using properties below)
- **HDFS Context Service**: (Optional)
- **Directory**: `/data/transactions/${now():format('yyyy/MM/dd')}`
- **HDFS Host**: `namenode`
- **HDFS Port**: `9000`
- **Remote Owner**: `root`
