# remit-batch

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Java 11, plain Java SE, Gradle. A nightly batch that parses remittance files, writes a report per file and logs heavily through Log4j.

```
gradle test              # the unit tests, practice checks excluded
gradle test -Ppractice   # the practice checks only; each fails until its finding is fixed
```

Dependencies are locked in `gradle.lockfile`. The planted findings are listed in `inventory/planted.yaml`.
