# Lab terms beside public Veracode terms

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

This lab does not use Veracode and does not claim to. It uses free scanners. This page puts each lab term beside the term Veracode uses in its public documentation, so the words line up in an interview. The Veracode column comes from docs.veracode.com, read on 2026-12-12. Where the two differ, the last column says how.

## Scans

| Lab | Veracode | How they differ |
| --- | --- | --- |
| Semgrep, SpotBugs, Bandit and PSScriptAnalyzer on source and classes | Static Analysis | Veracode scans compiled packages on its own platform. The lab runs open source rules in CI. |
| OSV-Scanner and Grype on dependencies and images, with Syft bills of materials | Software Composition Analysis (SCA) | Veracode keeps its own database and can give a vulnerability without a CVE its own id. The lab uses public advisory databases only. |
| Gitleaks | (part of static findings; hardcoded secrets) | Veracode lets a hardcoded secret be marked a potential false positive without asking its support team. The lab treats every secret finding the same way. |
| Not built | Dynamic Analysis | The lab never runs the estate as a live service. |
| Not built | Manual Penetration Testing (MPT) | Out of scope. |

## Severity

| Lab | Veracode | Note |
| --- | --- | --- |
| very high | 5 - Very High (Critical) | |
| high | 4 - High | |
| medium | 3 - Medium | |
| low | 2 - Low | |
| very low | 1 - Very Low | |
| (dropped) | 0 - Informational | The lab keeps five levels and does not store informational results. |

## Status of a finding

| Lab | Veracode | How they differ |
| --- | --- | --- |
| new | Open, with New Finding = Yes | Veracode keeps new as a flag on an open finding. The lab keeps it as a status. |
| open | Open | |
| reopened | Open, with Reopened Finding = Yes | Same as new: a flag in Veracode, a status here. |
| fixed | Closed, through a scan | Both close a finding only when a later scan no longer finds it. |
| mitigated | Mitigation Status: Accepted | The lab has no proposed or rejected state. A mitigation file is either valid or the finding stays open. |

## Mitigations

| Lab | Veracode | How they differ |
| --- | --- | --- |
| by design | Mitigate by Design | |
| by environment | Mitigate by Network Environment, Mitigate by OS Environment | Veracode splits the environment into network and operating system. The lab has one action. |
| false positive | Potential False Positive | Veracode says to keep this for findings its support confirms as wrong analysis, except hardcoded secrets. |
| accept the risk | Accept the Risk | In Veracode the Technique part does not appear for this action. The lab still asks for all four parts. |
| (not used) | Reported to Library Maintainer | |
| technique, specifics, remaining risk, verification | TSRV: Technique, Specifics, Remaining Risk, Verification | The same four parts. Veracode requires them when an organization buys mitigation proposal review. |
| approver, approved date | Mitigation Approver role; Mitigation Accepted | The lab writes the approver into the file. Veracode records it as an action on the finding. |
| expires | (no public equivalent found) | The lab reopens a finding when its mitigation expires. |

## Policy

| Lab | Veracode | How they differ |
| --- | --- | --- |
| pass | Passed | |
| conditional | Conditional Pass | Both mean a policy relevant finding is still inside its grace period. |
| did not pass | Did Not Pass | Both include a finding past its grace period and a required scan not done. |
| (not modelled) | Not Assessed | Every unit in the lab has been scanned, so the lab has no such state. A unit whose last scan is older than the interval did not pass. |
| grace_days per severity | grace period | Veracode defines it as the time teams have to resolve findings before policy compliance changes. Its built in policies use 0 days. |
| scan_every_days | required scans and how often they must occur | Veracode names the scan type in the rule, for example Static (quarterly). The lab has one interval for any scan. |
| not_allowed | policy rules that disallow a severity | |

## Sources

- Veracode Platform methodology and scoring: docs.veracode.com/r/review_methodology
- Propose mitigations for flaws: docs.veracode.com/r/Propose_mitigations_for_flaws
- Policies: docs.veracode.com/r/c_appsec_policies
- Built-in security policies: docs.veracode.com/r/Built_in_security_policies
- Findings explore data dictionary: docs.veracode.com/r/Findings_explore_data_dictionary
