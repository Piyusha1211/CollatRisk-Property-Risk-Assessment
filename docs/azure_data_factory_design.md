# Azure Data Factory Integration Design (Proposed)

## Status

Design documentation only. No Azure subscription, Data Factory instance, linked service, trigger, or deployed pipeline is included in this repository.

## Target architecture

1. **Source:** property CSV files stored in Azure Blob Storage or Azure Data Lake Storage Gen2.
2. **Orchestration:** Azure Data Factory pipeline triggers the ingestion workflow.
3. **Processing:** Azure Databricks runs the PySpark transformation in `src/spark_pipeline.py` (adapted as a Databricks notebook or job).
4. **Curated storage:** validated Parquet output is written to a curated ADLS Gen2 location.
5. **Consumption:** SQL analytics / downstream reporting reads curated property data.
6. **Monitoring:** ADF activity status, retry policy, failure notifications and pipeline run history are used for operational monitoring.

## Suggested ADF activities

- `Get Metadata`: verify that the source file exists.
- `Copy Data`: land the source file in the raw storage zone.
- `Databricks Notebook` or `Databricks Job`: execute the PySpark transformation.
- `If Condition`: branch based on job success/failure.
- `Fail` / notification activity: surface processing failures.
- Schedule or event trigger: initiate the pipeline.

## Data quality controls

The current local ETL validates required columns, required values, numeric ranges, Boolean values and duplicate property IDs. A cloud implementation should also record rejected rows in a quarantine location and publish accepted/rejected counts to monitoring.

## What remains to implement in Azure

- Provision storage and Data Factory resources.
- Configure managed identity and least-privilege access.
- Create linked services and datasets.
- Publish the ADF pipeline and configure a trigger.
- Connect a Databricks workspace and deploy the Spark job.
- Run an end-to-end cloud test and capture monitoring evidence.

Do not describe this design as a completed Azure implementation until those steps have been performed and verified.
