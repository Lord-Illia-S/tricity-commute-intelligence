# ADR 0001: Use Cloudflare R2 instead of AWS S3

- Status: Accepted
- Date: 2026-12-01

## Context
Every hour we upload Parquet files with live vehicle positions, trip updates and delays for Gdańsk and Gdynia. dbt and the Streamlit dashboard will read this data often. The project has no budget. AWS S3 charges for every GB downloaded (egress), so frequent reads would cost money once the free tier ends.

## Decision
We store our data in Cloudflare R2 and access it through its S3-compatible API with boto3.

## Consequences
**Good:**
- Zero egress fees, so dbt and the dashboard can read as often as they need.
- The free tier covers our storage and request volume.
- boto3 works by only setting `endpoint_url`, so the code stays S3-portable. Moving to AWS later would mean changing the endpoint and keys, not the code.

**Bad:**
- No AWS ecosystem (Athena, Glue, IAM roles), so querying is done with DuckDB or dbt instead.
- Access keys live in `.env` on the VM and must be kept out of git and the Docker image.
