# ETL and ELT Workflows and Tools
ETL stands for Extract, Transform, Load. Data is extracted from source systems, transformed (cleaned, joined, aggregated) in a separate processing layer, and then loaded into the target data warehouse.
ELT stands for Extract, Load, Transform. Raw data is loaded into the warehouse first and transformed inside it, using the warehouse's own compute. ELT became popular with scalable cloud warehouses such as Snowflake, BigQuery and Amazon Redshift.
ETL suits strict data-quality rules, sensitive data that must be masked before loading, and on-premise systems. ELT suits large volumes, fast loading, and keeping the raw data for later re-processing.
Apache Airflow is a workflow orchestration tool. Pipelines are written in Python as DAGs (directed acyclic graphs) of tasks, and Airflow schedules, retries and monitors them.
dbt (data build tool) handles the T in ELT: transformations are written as SQL SELECT statements, dbt turns them into tables or views in the warehouse, and it adds testing, documentation and lineage.
Talend and Informatica are traditional ETL tools with graphical interfaces. Fivetran and Airbyte are connectors that automate the extract and load steps.
A data warehouse stores cleaned, structured data for analytics, while a data lake stores raw data of any format at low cost.
