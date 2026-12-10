# edge-jobs

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

A PySpark job and a Kafka consumer, kept small for familiarity. The row logic and the message handler are plain Python, so the tests run without Spark or a broker. `requirements.txt` pins the old runtime versions the scanners read.

```
.venv/bin/pytest              # unit tests
.venv/bin/pytest -m practice  # practice checks
```
