# Owner lab: Kafka and PySpark

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

One topic, one consumer group, one small PySpark job, all in containers. Then the ten terms worth knowing, in [TERMS.md](TERMS.md). About two hours.

## 1. Install

Docker Desktop for Windows with the WSL 2 backend, and PowerShell 7. Docker Desktop is free for personal use; its installer asks you to accept its terms, and that is your step. Both images are pinned by digest in `compose.yaml` and listed in `docs/pins.md`.

## 2. Start the broker

From `owner-labs/kafka-pyspark`:

```
docker compose up -d kafka
docker compose exec kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --create --topic claim-events --partitions 3 --replication-factor 1
```

## 3. Produce

`data/events.jsonl` holds 500 generated claim events, one JSON object a line.

```
Get-Content data/events.jsonl | docker compose exec -T kafka /opt/kafka/bin/kafka-console-producer.sh --bootstrap-server localhost:9092 --topic claim-events
```

## 4. Consume with a group

```
New-Item -ItemType Directory -Force out | Out-Null
docker compose exec -T kafka /opt/kafka/bin/kafka-console-consumer.sh --bootstrap-server localhost:9092 --topic claim-events --group kc-lab --from-beginning --max-messages 500 | Set-Content out/consumed.jsonl
docker compose exec kafka /opt/kafka/bin/kafka-consumer-groups.sh --bootstrap-server localhost:9092 --describe --group kc-lab
```

Read the LAG column. Then produce the file a second time and describe the group again before you consume. Say to yourself what the lag means now. Consume again with `--max-messages 500` until the lag is zero, and keep only the last 500 lines in `out/consumed.jsonl`.

## 5. The PySpark job

```
docker compose --profile job run --rm spark /opt/spark/bin/spark-submit /lab/job.py /lab/out/consumed.jsonl /lab/out/totals.json
```

The job reads the consumed events, counts rows and distinct claims, and totals the amount by status. Read `job.py` and find which lines are transformations and which one starts the work.

## 6. Record, check, commit

```
pwsh ./Record-Run.ps1
uv run python ../check.py kafka-pyspark
docker compose down
```

The checker reads `evidence/owner-labs/kafka-pyspark.json`. It passes when the topic has three partitions holding 1000 events after the two produces, the group has no lag on any partition, the consumed file has 500 events, and the job totals match the data file. Commit the evidence file yourself, with no co-author line. `out/` is ignored by git.

The recorder was written without Docker in reach, so it has not run end to end yet. If a line it parses looks different on your machine, fix the recorder and say so in the commit.
