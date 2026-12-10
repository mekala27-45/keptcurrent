# eligibility-api

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Java 17, Spring Boot 2.7, Maven. A web service that reads eligibility requests as XML and answers from SQL Server. Tests use H2 in SQL Server mode.

```
mvn -B test              # the unit tests, practice checks excluded
mvn -B test -Dpractice   # the practice checks only; each fails until its finding is fixed
```

The planted findings are listed in `inventory/planted.yaml`. Most are practice and stay open on main.
