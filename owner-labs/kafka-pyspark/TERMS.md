# Kafka and Spark: ten terms worth knowing

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

| Term | What it means | Where you saw it in the lab |
| --- | --- | --- |
| Topic | A named log of messages. Producers append to it, consumers read from it. | `claim-events` |
| Partition | A topic is split into ordered logs. Order holds inside a partition, not across them. More partitions let more consumers read at once. | `--partitions 3` |
| Offset | The position of a message in its partition. A consumer group stores the offset it has read up to. | the CURRENT-OFFSET column |
| Broker | A Kafka server that stores partitions and serves reads and writes. The lab runs one. | the `kafka` service |
| KRaft | The mode where Kafka keeps its own cluster metadata with a built in controller, instead of ZooKeeper. | the default of the image |
| Consumer group | Consumers that share the work of a topic. Each partition goes to one member of the group at a time. | `--group kc-lab` |
| Lag | How far a group is behind: the log end offset minus the committed offset, per partition. Growing lag means the consumer cannot keep up or has stopped. | the LAG column |
| Retention | How long or how much Kafka keeps before it deletes old messages, whether or not anyone read them. | broker defaults |
| Delivery guarantee | At most once, at least once, or exactly once. A consumer that commits after it processes gets at least once, so its processing must tolerate a repeat. | the second produce |
| Lazy evaluation | Spark builds a plan from transformations such as `groupBy` and `agg`, and runs nothing until an action such as `count` or `collect`. A `groupBy` moves rows between workers, which is called a shuffle. | `job.py` |
