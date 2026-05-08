# Design Decisions Documentation

This document explains why specific technologies and patterns were chosen for this assignment.

## 1. File Ingestion (Option A: Volume Mounting)
**Decision**: Use local directory mounting instead of HTTP/TCP.
**Rationale**: 
- **Simplicity**: For an intern project, it allows you to see the files being created and moved in your local explorer.
- **Reliability**: It doesn't depend on network ports being open/mapped between the host and container during the early development phase.
- **Auditability**: You can manually drop a "bad" file into the folder to test NiFi's error handling.

## 2. Hadoop Cluster (Multi-Node)
**Decision**: 1 Namenode + 2 Datanodes.
**Rationale**: 
- **Replication**: This is the minimum required to demonstrate HDFS replication (factor of 2).
- **Scalability**: It shows the difference between a master node (Namenode) and worker nodes (Datanodes).

## 3. Data Format (JSON)
**Decision**: Use JSON for the generator output.
**Rationale**: 
- **Flexibility**: Financial transactions often have nested fields (though we kept it flat for simplicity).
- **NiFi Integration**: NiFi has native "Record-based" readers for JSON that make it extremely efficient to convert to SQL or CSV.

## 4. PostgreSQL for Structured Data
**Decision**: Use Postgres as the primary relational sink.
**Rationale**: 
- **ACID Compliance**: Essential for financial data (transactions shouldn't be lost).
- **Indexing**: Allows for fast lookups on `sender`, `receiver`, and `timestamp`.

## 5. File Naming Strategy
**Decision**: `<timestamp>.json`
**Rationale**: 
- **Uniqueness**: Prevents file collisions in the `input/` folder.
- **Sortability**: Using a `YYYYMMDD_HHMMSS` format ensures files appear in chronological order in the filesystem.
