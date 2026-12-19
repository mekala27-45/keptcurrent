# Pins

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Every action, image and tool this repository trusts, pinned and checked. The pin gate fails when a workflow or Dockerfile uses something not listed here.

## GitHub Actions (full commit hash)

Verified with `git ls-remote --tags` against the action repository on 2026-12-10. The CodeQL action was moved to v4.39.6 and verified the same way on 2026-12-12.

| Action | Tag | Commit |
| --- | --- | --- |
| actions/checkout | v4.4.0 | 11d5960a326750d5838078e36cf38b85af677262 |
| astral-sh/setup-uv | v6.8 | d0cc045d04ccac9d8b7881df0226f9e82c39688e |
| actions/upload-artifact | v4.6.2 | ea165f8d65b6e75b540449e92b4886f43607fa02 |
| actions/setup-java | v4.9.1 | cf277c60eb25467037889841efdb72551f06f6c3 |
| actions/setup-node | v4.4.0 | 49933ea5288caeca8642d1e84afbd3f7d6820020 |
| actions/setup-go | v5.6.0 | 40f1582b2485089dde7abd97c1529aa768e1baff |
| github/codeql-action | v4.39.6 | 819595899d1cfe1cc8699600736abce75d59edb3 |
| actions/configure-pages | v5.0.0 | 983d7736d9b0ae728b81ab479565c72886d7745b |
| actions/upload-pages-artifact | v3.0.1 | 56afc609e74202658d3ffba0e8f6dda462b719fa |
| actions/deploy-pages | v4.0.5 | d6db90164ac5ed86f2b6aed7e0febac5b3c0c03e |
| actions/github-script | v7.1.0 | f28e40c7f34bde8b3046d885e986cb6290c5673b |
| actions/cache | v4.3.0 | 0057852bfaa89a56745cba8c7296529d2fc39830 |

## Images (digest)

Read from the registry manifest endpoint (Docker Hub and mcr.microsoft.com) on 2026-12-10. The estate base images are deliberately old; they are still pinned, so a scan of them is repeatable.

| Image | Tag read | Digest | Used by |
| --- | --- | --- | --- |
| eclipse-temurin | 8-jre | sha256:d774fec55d96905c7f78de59586ce17cc2ece698116cba0a6906a957b3d8543e | estate/deploy claims-intake |
| eclipse-temurin | 17-jre-focal | sha256:d7ec0d23cc1675eb16a266af1d4f5d41db60260af3fcd81c42de2e6ed3dc4dba | estate/deploy eligibility-api |
| python | 3.9-slim-buster | sha256:320a7a4250aba4249f458872adecf92eea88dc6abd2d76dc5c0f01cac9b53990 | estate/deploy audit-export until the move in records/changes/M02.md, and the before image in ops/images |
| node | 14-alpine | sha256:434215b487a329c9e867202ff89e704d3a75e554822e07f3e0c0f9e606121b33 | estate/deploy member-portal |
| mcr.microsoft.com/dotnet/aspnet | 6.0 | sha256:e70c493f8af7f95bf459cb2b15c7e7a6173228929c2b7a9a6836b19377890e78 | estate/deploy rules-service |
| mcr.microsoft.com/mssql/server | 2022-latest | sha256:aa8b3d8c1fcfbc2613c30c9f47df4cdb83cca7d1af3793809be23d9268dc8aff | estate/deploy sqlserver, ops/sql |
| python | 3.12-slim-bookworm | sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64 | ops/transfers/container, the first target tried in ops/images, and bitbucket-pipelines.yml |
| python | 3.11-slim-bookworm | sha256:ef56ae98435cc40d8a27020b0b32a9941515acd5840f0fba34858bb34dd362d1 | estate/deploy audit-export after the move, read on 2026-12-12 from the mirror.gcr.io copy of Docker Hub, which gave the same digests as Docker Hub for the two python rows above |
| apache/kafka | 4.3.2 | sha256:852a0d49fc4e656b022e7f23785411802c9a088c78a7c5e39f33969de9c227a7 | owner-labs/kafka-pyspark, the image index, read on 2026-12-12 from the mirror.gcr.io copy of Docker Hub |
| spark | 4.3.0-scala2.13-java21-python3-ubuntu | sha256:3b8a53e0e0bb4ac570f4c9677752246837e3750097007f418c0b96879444d30f | owner-labs/kafka-pyspark, the image index, read the same way |
| mcr.microsoft.com/dotnet/aspnet | 8.0 | sha256:dccacae9e0e103b5d3ba5fbe442dd8d3316b990cd8f2ec9be0a0ec9db0c0e520 | read for the Phase 2 image migration |

## End of life sources

`policy/eol.yaml` holds the end of life dates for the deploy base images. Each source is read at a fixed commit, so the table is repeatable. Read on 2026-12-12.

| Source | Commit | File |
| --- | --- | --- |
| nodejs/Release | 6065a837c0c151577f449c666fec019069ffba77 | schedule.json |
| dotnet/core | 3e3ae8f925f839e60c74295b871de8b95b5b5baf | release-notes/releases-index.json |
| endoflife-date/endoflife.date | f6b2bb2e61e94b402c32a42a90ec5f843d2e1ed5 | products (eclipse-temurin, ubuntu, python, debian) |
| docker-library/repo-info | 91017a848c61637762bede30accbe66c5efb0449 | the digests of eclipse-temurin 17-jre-noble and node 24-alpine used on the answers branch |

## Build tools

| Tool | Version | Check |
| --- | --- | --- |
| OpenRewrite Maven plugin (ops/javamig) | org.openrewrite.maven:rewrite-maven-plugin 6.46.1 | fetched from Maven Central with strict checksums (`mvn -C`), version read from Maven Central on 2026-12-12 |
| OpenRewrite Spring recipes (ops/javamig) | org.openrewrite.recipe:rewrite-spring 6.37.1, recipe UpgradeSpringBoot_4_0 | same |
| uv for the Bitbucket pipeline | 0.11.32 | `owner-labs/bitbucket/uv-requirements.txt`, installed with `pip --require-hashes`; wheel sha256 3da76cd4e2697de30928b8a8524bd39183ac1e08cb7e72833807c022b7cba6c4 read from PyPI on 2026-12-12 |
| Gradle distribution (remit-batch wrapper) | 8.14.3 | distributionSha256Sum bd71102213493060956ec229d946beee57158dbd89d0e62b91bca0fa2c5f3531 from services.gradle.org, enforced by the wrapper |
| Gradle wrapper jar | 8.14.3 | sha256 7d3a4ac4de1c32b59bc6a4eb8ecb8e612ccd0cf1ae1e99f66902da64df296172, equal to the value services.gradle.org publishes |

## Scanners

Read on 2026-12-10 from each tool's own package source. `scan/tools/install.sh` installs exactly these, and each install checks a published checksum.

| Scanner | Version | Source | Check |
| --- | --- | --- | --- |
| OSV-Scanner | v2.7.1 | Go module github.com/google/osv-scanner/v2, `scan/tools/go/osv-scanner/go.mod` | go.sum hash h1:U7tpL4Gjajxb/laKd9Is1YswSZVu/mbLhReVlUpi57g= verified by sum.golang.org; `go version -m` on the binary reports it |
| gitleaks | v8.30.1 | Go module github.com/zricethezav/gitleaks/v8, `scan/tools/go/gitleaks/go.mod` | go.sum hash h1:PmEvCfVI7ti9dV3s5aMZUY7sS2GxRvG3yzih7E+cS3w= verified by sum.golang.org |
| Grype | v0.122.1 | Go module github.com/anchore/grype, `scan/tools/go/grype/go.mod` | go.sum verified by sum.golang.org; database checksum checked by Grype on download |
| Syft | v1.57.2 | Go module github.com/anchore/syft, `scan/tools/go/syft/go.mod` | go.sum verified by sum.golang.org |
| Semgrep | 1.189.0 | PyPI, `scan/tools/python/requirements.txt` | installed with --require-hashes |
| Bandit | 1.9.4 (with sarif extra) | PyPI, same file | installed with --require-hashes |
| SpotBugs | 4.10.5 | Maven Central, `scan/tools/spotbugs/pom.xml` | Maven strict checksums (-C) |
| FindSecBugs plugin | 1.14.0 | Maven Central, same pom | Maven strict checksums (-C) |
| Maven dependency plugin | 3.11.0 | Maven Central, named in full in `scan/tools/install.sh` | Maven strict checksums (-C) |
| PSScriptAnalyzer | 1.25.0 | PowerShell Gallery, exact version | same version the Windows runner ships |
| CycloneDX Maven plugin | 2.9.3 | Maven Central | Maven strict checksums (-C) |
| Semgrep rule packs | java, python, javascript, csharp, dockerfile, kubernetes | semgrep.dev, `scan/rules.yaml` | sha256 of each pack, refused when it changes |
| Grype database | schema v6, built 2026-12-09T06:24:53Z | grype.anchore.io | the build time is recorded with every scan |

Trivy is optional in the spec and is not used: after the March 2026 incident its tags were the attack path, and the other scanners cover the same ground.
