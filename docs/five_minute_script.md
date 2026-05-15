# 5-Minute Project Presentation Script

Hi, my project is called **Enterprise Operations Analytics Platform**. I built it to mirror the type of work a Data Analyst performs in an enterprise environment: building trusted data pipelines, validating data quality, defining KPIs, preparing analytical datasets, and translating the results into business decisions.

The business scenario combines finance, supply chain, and operations. The project generates synthetic order, shipment, inventory, finance plan, finance actual, supplier contract, and support event data. That lets me demonstrate analysis across multiple domains instead of only building a single dashboard.

The pipeline starts in Python. `data_generation.py` creates structured and semi-structured source data, including JSON-style supplier contract terms. `quality.py` applies validation checks such as unique order IDs, positive quantities, valid discount percentages, and supplier contract rules. This reflects data governance and contract validation work that protects downstream reporting.

Next, `pipeline.py` transforms raw data into curated KPI outputs. The KPI table includes net revenue, gross margin, plan variance, on-time delivery rate, freight percentage of revenue, and order volume by month and region. These KPIs are documented in `docs/kpi_framework.md` so business and technical teams use consistent definitions.

I also included SQL models in the `sql` folder. These show how the same KPI logic, data validation checks, and customer feature-store extract would be written in an analytical warehouse. This demonstrates that the project is not just Python-based; it also supports SQL-first analytics workflows.

For exploratory analysis, the notebook outlines show how I would identify trends, anomalies, and optimization opportunities. For example, I would look for regions where revenue is below plan while delivery performance is also declining. That creates a business narrative: the issue may not only be demand, but also operational execution.

The project also prepares a customer-month feature store. It includes order counts, net revenue, delivery delay, support ticket count, and stockout risk. This is designed to support Data Science teams with forecasting, churn-risk, or operational ML models.

Finally, the Streamlit dashboard turns the curated data into an executive operating view. It allows users to filter regions, monitor revenue and margin, compare plan versus actuals, review delivery performance, and inspect data quality checks before trusting the report.

If this were deployed in production, I would orchestrate the workflow with Airflow, run large transformations with PySpark on EMR, ingest streaming events with Kafka, use Flink for real-time operational metrics, and deploy dashboard or API services on EKS. Those deployment notes are included in the documentation.

Overall, this project demonstrates the full Data Analyst skill set from the job description: SQL, Python, Pandas, PySpark-style transformations, ETL design, data modeling, validation, KPI governance, exploratory analysis, dashboarding, stakeholder communication, and ML-ready dataset preparation.
