# Setting up a Windows computer for the practice folder

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

This page lists what to install on a Windows 10 or 11 computer to work every drill and practice finding, and how to check that each tool runs. Use winget from a normal PowerShell window unless a line says otherwise. Every tool here is free.

## 1. Install

| Tool | Why | Install |
| --- | --- | --- |
| Git | get the repository, commit your fixes | `winget install --id Git.Git -e` |
| PowerShell 7 | the PowerShell drills and the checkers run in pwsh | `winget install --id Microsoft.PowerShell -e` |
| Pester 5 | the PowerShell drill checkers | in pwsh: `Install-Module Pester -MinimumVersion 5.5 -Scope CurrentUser` |
| uv | runs Python and the checkers with the locked packages | `winget install --id astral-sh.uv -e` |
| Temurin JDK 8, 11 and 17 | the three Java units each build on their own runtime | `winget install --id EclipseAdoptium.Temurin.8.JDK -e`, then the same with 11 and 17 |
| Maven 3.9 | builds claims-intake and eligibility-api | download the binary zip from maven.apache.org, check it with `Get-FileHash -Algorithm SHA512` against the .sha512 file published beside it, unzip it and add its bin folder to PATH |
| SQL Server Express LocalDB | the SQL drills and tuning pieces | `winget install --id Microsoft.SQLServer.2022.Express -e`, choose LocalDB, or install LocalDB alone from the SQL Server download page |
| ODBC Driver 18 for SQL Server | lets Python reach LocalDB | `winget install --id Microsoft.msodbcsql.18 -e` |
| SQL Server Management Studio (optional) | read plans by eye | `winget install --id Microsoft.SQLServerManagementStudio -e` |

remit-batch builds with its own Gradle wrapper, which checks the distribution it downloads against the pinned checksum. Nothing else to install for it.

## 2. Tell the checkers where each JDK is

The Java checker picks a JDK per unit from these variables. Set them once in pwsh, with the folders winget created:

```
[Environment]::SetEnvironmentVariable('JAVA_HOME_8_X64',  'C:\Program Files\Eclipse Adoptium\jdk-8.0.xxx-hotspot', 'User')
[Environment]::SetEnvironmentVariable('JAVA_HOME_11_X64', 'C:\Program Files\Eclipse Adoptium\jdk-11.0.xx-hotspot', 'User')
[Environment]::SetEnvironmentVariable('JAVA_HOME_17_X64', 'C:\Program Files\Eclipse Adoptium\jdk-17.0.xx-hotspot', 'User')
```

Replace the x with the version folder you see under C:\Program Files\Eclipse Adoptium. Open a new window afterwards.

## 3. Get the repository and its packages

```
git clone https://github.com/mekala27-45/keptcurrent.git
cd keptcurrent
uv sync --group sql
```

## 4. Build the lab database

```
sqllocaldb start MSSQLLocalDB
$env:KC_SQL_CONN = 'DRIVER={ODBC Driver 18 for SQL Server};SERVER=(localdb)\MSSQLLocalDB;Trusted_Connection=yes'
uv run python -m ops.sqltools.measure build
```

The build loads generated rows only and takes a few minutes. Put the KC_SQL_CONN line in your pwsh profile if you do not want to set it each time.

## 5. Check each tool runs

Run these one at a time. Each line says what a good answer looks like.

| Check | Good answer |
| --- | --- |
| `git --version` | a version number |
| `pwsh -v` | PowerShell 7.4 or later |
| `(Get-Module Pester -ListAvailable \| Sort-Object Version \| Select-Object -Last 1).Version` | 5.5 or later |
| `uv run python --version` | Python 3.12 |
| `& "$env:JAVA_HOME_8_X64\bin\java" -version` and the same for 11 and 17 | 1.8, 11 and 17 |
| `mvn -v` | Apache Maven 3.9 or later |
| `sqllocaldb info MSSQLLocalDB` | State: Running |
| `uv run python practice/check.py --list` | the list of drills and findings |
| `uv run python practice/check.py PS01` | FAIL PS01, because the drill is not done yet |
| `uv run python practice/check.py SQL01` | FAIL SQL01; CANNOT RUN means KC_SQL_CONN is not set |
| `uv run python practice/check.py CI-07 --no-rescan` | FAIL CI-07, after Maven downloads what it needs the first time |

A FAIL on a drill you have not done yet is the right answer: it shows the checker runs. CANNOT RUN means a tool or the database is missing, and the line after it says which.

## 6. The rescan for Java findings

A Java practice finding counts as fixed when its check passes and the rescan no longer reports it. The scanners install with `scan/tools/install.sh`, which needs a Linux shell. On Windows, run the check with `--no-rescan`, push your branch, and let the scan workflow do the rescan on the Linux runner.
