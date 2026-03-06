# WhatsApp Patient Phone Sync — System Design Proposal

## 1. Overview

This document describes the production-ready platform used to run a **nightly synchronization job** that updates patient phone numbers stored in a **Google Sheets data source** into a **FHIR Patient API**.

The synchronization process ensures that patient phone numbers used for WhatsApp communication remain consistent and up to date across systems.

### Key Requirements

- The job runs **every day at 23:00 Asia/Jakarta**
- It must process **≥ 20,000 rows**
- Total runtime must be **≤ 30 minutes**
- The system must be **fault tolerant, observable, and scalable**
- Patient data must be handled **securely and compliantly**

The platform is designed using a **serverless architecture** to minimize operational overhead while maintaining high reliability.

---

# 2. Component Architecture

The system consists of several independent services that work together to perform the nightly synchronization job.

### Core Components

| Component | Responsibility |
|--------|--------|
| Cloud Scheduler | Triggers the sync job every night at 23:00 |
| Job Orchestrator | Coordinates execution of the data processing pipeline |
| Data Ingestion Worker | Reads and processes rows from Google Sheets |
| Phone Normalization Module | Cleans and converts phone numbers to international format |
| FHIR Integration Layer | Handles communication with the FHIR API |
| FHIR Patient API | External healthcare system storing patient data |
| Monitoring Stack | Observability, metrics, logs, and alerts |
| Secrets Manager | Secure storage of credentials and API keys |

---

## Component Diagram
                +----------------------+
                |   Cloud Scheduler    |
                |  (23:00 Asia/Jakarta)|
                +----------+-----------+
                           |
                           v
                +----------------------+
                |   Job Orchestrator   |
                |     Cloud Run Job    |
                +----------+-----------+
                           |
                           v
          +----------------------------------+
          |      Data Ingestion Worker       |
          |----------------------------------|
          | - Read Google Sheets API         |
          | - Normalize phone numbers        |
          | - Match patient by NIK           |
          +---------------+------------------+
                          |
                          v
            +-------------------------------+
            |   FHIR Integration Layer      |
            |-------------------------------|
            | - Build FHIR Patient payload  |
            | - Send update request         |
            | - Handle retries & failures   |
            +---------------+---------------+
                            |
                            v
                 +-----------------------+
                 |   FHIR Patient API    |
                 |  (External Service)   |
                 +-----------------------+

---

# 3. Data Flow Sequence

This section describes how a single row from Google Sheets flows through the system until it updates the patient record.

---

## Step 1 — Scheduler Trigger

The process begins when **Cloud Scheduler** triggers the job at:

The scheduler sends a request to start the **Cloud Run Job**.

---

## Step 2 — Job Initialization

The orchestrator performs the following actions:

- Loads system configuration
- Retrieves credentials from **Secret Manager**
- Initializes worker processes
- Checks if another job instance is currently running

If another job instance is active, the new job **will not start** to prevent overlapping runs.

---

## Step 3 — Data Ingestion

Workers fetch patient data from **Google Sheets API**.

Example dataset:

| NIK | Phone Number |
|----|----|
| 123456789 | 08123456789 |

Each row contains:

- Patient **NIK (National Identity Number)**
- Patient **phone number**

---

## Step 4 — Phone Number Normalization

Phone numbers are standardized into **E.164 international format**.

Example conversions:

| Input | Normalized |
|------|------|
| 08123456789 | +628123456789 |
| +62 812 3456 789 | +628123456789 |
| 628123456789 | +628123456789 |

Normalization steps:

1. Remove spaces
2. Remove special characters
3. Detect Indonesian prefix
4. Convert to **+62 international format**

---

## Step 5 — Patient Matching

Each patient is identified using their **NIK**.

Assumption:

To optimize performance, the system uses an **in-memory dictionary (HashMap)** for fast lookup.

Time complexity:

---

## Step 6 — FHIR Update

After matching the patient, the system sends an update request to the **FHIR Patient API**.

Example FHIR payload:

```json
{
  "resourceType": "Patient",
  "telecom": [
    {
      "system": "phone",
      "value": "+628123456789",
      "use": "mobile"
    }
  ]
}
```
---

## Step 7 — Logging

All update attempts generate **structured logs** containing important metadata for debugging and auditing.

Each log entry includes:

- **NIK**
- **Phone number**
- **Update status**
- **Retry attempts**

These logs are stored in **Cloud Logging** and allow operators to:

- trace individual update operations
- detect failures
- audit synchronization events

Logging is critical for maintaining **observability and operational reliability**.

---

## Step 8 — Retry Logic

If the **FHIR API temporarily fails**, the system automatically retries the request.

### Retry Configuration

| Attempt | Delay |
|------|------|
| Retry 1 | 1 second |
| Retry 2 | 5 seconds |
| Retry 3 | 15 seconds |

If all retries fail:

- The record is marked as **failed**
- The error is recorded in **Cloud Logging**
- The record can be **replayed later**

This mechanism improves system reliability when external APIs experience temporary failures.

---

# 4. Operations Architecture

The system runs on **managed cloud infrastructure** to minimize operational overhead while maintaining reliability.

## Deployment Stack

| Service | Purpose |
|------|------|
| Cloud Run Jobs | Executes the nightly batch job |
| Cloud Scheduler | Triggers scheduled jobs |
| Secret Manager | Stores API credentials securely |
| Cloud Logging | Centralized logging |
| Cloud Monitoring | Metrics and alerts |

---

## Runtime Architecture

---

## Scaling Strategy

To meet the performance requirement, the system uses **parallel workers**.

Example configuration:

Estimated runtime:

5 – 15 minutes

This ensures the job completes within the **30-minute requirement**.

---

# 5. Job Scheduling Strategy

The synchronization job runs **every day** at:

23:00 Asia/Jakarta



## Trigger Mechanism

---

## Preventing Overlapping Runs

To prevent duplicate executions:

- The job checks whether another run is currently active
- If a job is already running, the new run is skipped

A potential improvement is implementing a **distributed lock mechanism**.

---

# 6. Performance Strategy

The system must process:

To achieve this, several optimization strategies are used.

---

## Parallel Processing

Multiple workers process rows **concurrently**, significantly reducing processing time.

---

## Efficient Lookup

The system uses a **HashMap / dictionary lookup** for fast patient matching.

This ensures quick access when matching patients by **NIK**.

---

## API Optimization

Possible improvements for API performance include:

- **Batch API requests**
- **Asynchronous HTTP calls**
- **Persistent connections**

---

## In-Memory Processing

Phone number normalization is performed **in memory** to reduce disk I/O overhead.

---

# 7. Idempotency and Retry Strategy

Idempotency ensures that **multiple runs produce the same final result**.

---

## Idempotent Design

The system only updates:
Re-running the job simply **replaces the existing phone number** with the same value.

This ensures:

- No duplicate records
- Safe re-execution of the job

---

## Retry Configuration

Example:

| Attempt | Delay |
|------|------|
| Retry 1 | 1s |
| Retry 2 | 5s |
| Retry 3 | 15s |

If retries fail, records are stored for **later replay**.

---

# 8. Security Considerations

Patient data is **sensitive healthcare information**, so strict security controls are implemented.

---

## Sensitive Data

The system handles the following sensitive data:

- **Patient identifiers (NIK)**
- **Phone numbers**

---

## Security Controls

| Control | Description |
|------|------|
| HTTPS | Encrypt API communication |
| Secret Manager | Secure credential storage |
| IAM Roles | Least-privilege access control |
| Encryption | Data encrypted in transit |
| Service Accounts | Controlled API access |

Only **authorized services** can access the healthcare APIs.

---

# 9. Monitoring and Alerting

Observability ensures the system operates reliably and failures are detected quickly.

---

## Collected Metrics

| Metric | Purpose |
|------|------|
| Job runtime | Detect slow executions |
| Records processed | Validate dataset size |
| API failure rate | Detect integration issues |
| Retry count | Detect instability |

---

## Monitoring Tools

The system uses:

- **Cloud Monitoring**
- **Cloud Logging**
- **Alert Manager**

---

## Alert Conditions

Alerts are triggered if:

- The job **fails**
- Runtime exceeds **30 minutes**
- API failure rate exceeds **5%**

Alerts notify the **operations team** for investigation.

---

# 10. Disaster Recovery Strategy

Failures may occur during processing.

Recovery options include:

1. **Manual job rerun**
2. **Replay failed records**
3. **Rerun job for a specific date**

---

## Data Reconciliation

System consistency can be verified by comparing:

This ensures synchronization was applied successfully.

---

# 11. Assumptions

This system design assumes:

- Google Sheets contains **valid NIK identifiers**
- Each patient has a **unique NIK**
- The **FHIR API supports update operations**
- Google Sheets API is available during the scheduled run
- Network latency to the FHIR API is acceptable

---

# 12. Future Improvements

Possible enhancements include:

### Incremental Sync

Process **only changed rows** instead of the entire dataset.

### Dead Letter Queue

Store failed updates for **automatic retry**.

### Event-Driven Pipeline

Move from batch processing to **real-time synchronization**.

### Compliance Audit Logs

Track **every patient data modification**.

### Data Validation Service

Validate phone numbers before updating the **FHIR API**.

---

# 13. Trade-offs

Architectural decisions made in this design:

| Decision | Reason |
|------|------|
| Cloud Run | Serverless and easy to maintain |
| Batch processing | Efficient for large datasets |
| Google Sheets API | Direct integration with source |

---

## Alternative Architectures

Possible alternatives include:

- **Kafka streaming pipeline**
- **Event-driven microservices**
- **Pub/Sub messaging architecture**

These architectures offer higher scalability but introduce **additional complexity**.

---

# 14. Summary

This architecture provides a **reliable, scalable, and secure system** for synchronizing patient phone numbers.

Key advantages:

- Automated **nightly synchronization**
- Scalable processing for **large datasets**
- Secure handling of **sensitive patient data**
- Comprehensive **monitoring and alerting**

The system is capable of processing **20,000+ records within the required 30-minute window** while maintaining operational reliability and maintainability.
