"""Owner lab: the PySpark job. Read the consumed events and total them by status.

Run inside the spark container:
  /opt/spark/bin/spark-submit /lab/job.py /lab/out/consumed.jsonl /lab/out/totals.json
Generated data only.
"""

import json
import sys

from pyspark.sql import SparkSession
from pyspark.sql import functions as F


def main(source: str, target: str) -> None:
    spark = SparkSession.builder.appName("kc-owner-lab").getOrCreate()
    events = spark.read.json(source)
    by_status = (
        events.groupBy("status")
        .agg(F.count("*").alias("count"), F.round(F.sum("amount"), 2).alias("amount"))
        .orderBy("status")
        .collect()
    )
    result = {
        "spark": spark.version,
        "rows": events.count(),
        "distinct_claims": events.select("claim_id").distinct().count(),
        "by_status": {r["status"]: {"count": r["count"], "amount": r["amount"]} for r in by_status},
    }
    with open(target, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2, sort_keys=True)
    spark.stop()


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
