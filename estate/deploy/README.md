# deploy

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Container files and Kubernetes manifests on old base images. Third party base images are pinned by digest; the images built here are named `keptcurrent/<unit>` and are never pushed. The base images are deliberately at or past end of life.

| Image | Base | State on 2026-12-10 |
| --- | --- | --- |
| claims-intake | eclipse-temurin 8 JRE | old line, still patched |
| eligibility-api | eclipse-temurin 17 JRE on Ubuntu 20.04 | Ubuntu 20.04 past standard support |
| audit-export | python 3.11 slim on Debian 12 | moved from python 3.9 on Debian 10 on 2026-12-12, see records/changes/M02.md |
| member-portal | node 14 alpine | Node 14 past end of life |
| rules-service | aspnet 6.0 | .NET 6 past end of life |

```
uv run pytest estate/deploy/tests
```
