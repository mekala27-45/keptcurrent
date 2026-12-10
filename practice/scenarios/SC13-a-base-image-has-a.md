# SC13: A base image has a critical finding

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

## Situation

The container scan reports a critical in the operating system packages of a base image.

Write your own first five checks before you open the list below.

<details>
<summary>The first five things to check</summary>

1. Check whether the package is actually used at run time by the service.
2. Check whether a newer image digest from the same publisher fixes it.
3. Update the pinned digest, rebuild, and rescan the image.
4. Run the unit's tests against the rebuilt image.
5. Update the pin list so the new digest is recorded with the date.

</details>
