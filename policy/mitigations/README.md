# Mitigations

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

A mitigation is a file, never a comment. One file per finding. Fields:

| Field | Meaning |
| --- | --- |
| id | the mitigation id, also the file name |
| match | which finding: unit, and either package plus advisories, or file plus weakness class |
| action | by design, by environment, false positive, or accept the risk |
| technique | what control or fact makes the finding safe here |
| specifics | where and how that control applies, precisely |
| remaining_risk | what is still possible |
| verification | how a reviewer can check the claim, with the evidence files |
| approver, approved, expires | who approved it, when, and when it lapses |

An expired mitigation reopens its finding. A mitigation for a dependency covers only the advisories it lists; a new advisory on the same package leaves the finding open.
