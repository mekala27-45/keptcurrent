# SC08: A partner transfer fails at three in the morning

> > Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

## Situation

The SFTP upload to a partner failed and the job retried three times.

Write your own first five checks before you open the list below.

<details>
<summary>The first five things to check</summary>

1. Check that the host name still resolves to the address you expect.
2. Check that the port is reachable from the job host.
3. Check whether the host key changed; never accept a new key without confirming it with the partner.
4. Check the sign in: key file present, permissions on it, account not locked or moved to another folder.
5. Check the disk on both sides and whether a partial file was left behind before retrying.

</details>
