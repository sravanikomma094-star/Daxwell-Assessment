# PySpark Workflow Outline

The local implementation uses Pandas for easy execution. The same transformation pattern maps directly to PySpark:

```python
from pyspark.sql import functions as F

orders = spark.read.csv("s3://company/raw/orders/", header=True, inferSchema=True)
shipments = spark.read.csv("s3://company/raw/shipments/", header=True, inferSchema=True)

kpis = (
    orders.join(shipments, "order_id", "left")
    .withColumn("month", F.date_trunc("month", F.col("order_date")))
    .withColumn("gross_revenue", F.col("quantity") * F.col("unit_price"))
    .withColumn("net_revenue", F.col("gross_revenue") * (1 - F.col("discount_pct")))
    .withColumn("on_time", F.col("delivered_date") <= F.col("promised_date"))
    .groupBy("month", "region")
    .agg(
        F.countDistinct("order_id").alias("orders"),
        F.sum("net_revenue").alias("net_revenue"),
        F.avg(F.col("on_time").cast("double")).alias("on_time_delivery_rate"),
    )
)
```

In production this job would run on EMR or Spark on EKS with partitioned writes to a curated data lake.
