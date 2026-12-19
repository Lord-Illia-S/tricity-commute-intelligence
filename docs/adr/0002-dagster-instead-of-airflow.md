# ADR 0002: Use Dagster instead of Airflow

- Status: Accepted
- Date: 2026-12-01

## Context
We have a few small jobs for both cities: the hourly upload to R2, the daily heartbeat, the weekly static GTFS download and the dbt build. They run on one small VM. Airflow needs a scheduler, a webserver and a metadata database, which is heavy for one VM and about four jobs.

## Decision
We use Dagster for orchestration, because its asset model maps one-to-one to our dbt models (through `dagster-dbt`) and it runs as a single lightweight process on our VM.

## Consequences
**Good:**
- dbt models show up as Dagster assets, with lineage and per-model status in the UI.
- It's light enough for our small VM.
- Jobs can be run and tested locally with the same code.

**Bad:**
- Airflow appears more often in job ads, so it's less common experience to show.
- Today cron runs our jobs, so they have to be migrated to Dagster (separate Dagster card).
