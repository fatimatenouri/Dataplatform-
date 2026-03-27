# Ads Data Platform

## Project Structure

* **Python Layer**

  * Fake Google Ads API
  * Fake Meta Ads API
  * DLT pipeline for data ingestion

* **Data Output**

  * `output/all_ads_data/`: DLT metadata and Parquet datasets

* **dbt Project – `ads_platform/`**

  * **models/**

    * **bronze/**: raw tables (Google & Meta campaigns, insights) + schema tests
    * **silver/**: cleaned data, SCD tables, insights tables + schema tests

* **snapshots/**

  * Historical tracking and data change management

* **tests/**

  * SQL-based business rule validations

* **Configuration**

  * `dbt_project.yml`: project configuration
  * `profiles.yml`: database connection

---

## Implemented

* Simulated APIs for Google Ads and Meta Ads
* Data ingestion pipeline with DLT
* Storage in Parquet format
* Bronze and Silver layers with dbt
* SCD implementation
* Data quality tests (schema + business rules)
* Data historization using snapshots

---
