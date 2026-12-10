# SC09: A secret is found in the repository history

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

## Situation

The secret scanner flags a database password in a commit from last year.

Write your own first five checks before you open the list below.

<details>
<summary>The first five things to check</summary>

1. Confirm whether the value is real or a test value; treat it as real until proven otherwise.
2. Find where the credential is used and who owns that system.
3. Rotate the credential first; removing it from history does not make it secret again.
4. Move the value to the secret store or an environment variable and change the code to read it from there.
5. Add the pattern to the scanner if it was missed, and record the incident with the date it was rotated.

</details>
