# rules-service

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

.NET 8 library with one old package (Newtonsoft.Json 12.0.3). It loads payment rules and decides which claims need review. Package versions are locked in `packages.lock.json`.

```
dotnet test tests/RulesService.Tests --filter "Category!=Practice"
dotnet test tests/RulesService.Tests --filter "Category=Practice"
```
