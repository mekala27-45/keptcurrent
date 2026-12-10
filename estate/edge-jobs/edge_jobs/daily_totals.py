"""PySpark job: paid totals per provider per day. The row logic is plain Python so it can be tested without Spark."""


def to_row(line):
    claim_ref, provider_id, day, paid = line.split(",")
    return (provider_id, day), float(paid)


def totals(lines):
    out = {}
    for line in lines:
        key, paid = to_row(line)
        out[key] = round(out.get(key, 0.0) + paid, 2)
    return out


def run(input_path, output_path):  # pragma: no cover - needs Spark
    from pyspark.sql import SparkSession

    spark = SparkSession.builder.appName("daily-totals").getOrCreate()
    rdd = spark.sparkContext.textFile(input_path).map(to_row).reduceByKey(lambda a, b: a + b)
    rdd.map(lambda kv: f"{kv[0][0]},{kv[0][1]},{kv[1]:.2f}").saveAsTextFile(output_path)
    spark.stop()
