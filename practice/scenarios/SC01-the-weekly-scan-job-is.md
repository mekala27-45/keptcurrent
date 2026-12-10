# SC01: The weekly scan job is green but reported nothing

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

## Situation

Monday morning the scan job for claims-intake finished green with zero findings. Last week it reported 61.

Write your own first five checks before you open the list below.

<details>
<summary>The first five things to check</summary>

1. Open the job log and confirm every scanner step ran and wrote its output file. A step that did not run is a failure, not a pass.
2. Compare the scanner versions and rule pack digests with the pins in scan/rules.yaml and docs/pins.md.
3. Check the SBOM for the unit: if it lists no components, the build or the plugin failed before the scan.
4. Look at what changed in the unit and in the workflow since the last good run (git log on both paths).
5. Run the scan for that one unit by hand and compare its SARIF with last week's.

</details>
