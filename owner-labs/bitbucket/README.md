# Owner lab: Bitbucket

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Make a free Bitbucket workspace yourself, push a mirror of this repository, and watch `bitbucket-pipelines.yml` run once. About forty five minutes.

## 1. The workspace

Sign up at bitbucket.org and create a workspace and an empty repository named `keptcurrent`. Make the repository private: the mirror carries the `answers` branch, which holds the reference answers. Creating the account, accepting its terms and choosing how you sign in are your steps.

For pushing over HTTPS, Bitbucket asks for an API token or an app password made under your personal settings. Give it repository write only, and keep it in the Git credential manager. Never put it in a file in this repository.

## 2. Push a mirror

A mirror clone holds every branch and tag exactly as GitHub has them. Push only branches and tags from it, so GitHub's own pull request refs stay behind.

```
git clone --mirror https://github.com/mekala27-45/keptcurrent.git kc-mirror
cd kc-mirror
git push --prune https://bitbucket.org/<workspace>/keptcurrent.git "refs/heads/*:refs/heads/*" "refs/tags/*:refs/tags/*"
```

`--prune` deletes on Bitbucket any branch GitHub no longer has. Run the same two lines in `kc-mirror` (a `git fetch --prune` first) whenever you want the mirror current. In your normal clone, add the remote once so the recorder can read it: `git remote add bitbucket https://bitbucket.org/<workspace>/keptcurrent.git`.

## 3. The pipeline

Repository settings > Pipelines > Settings, and enable Pipelines. The next push runs `bitbucket-pipelines.yml`: lint and the unit tests that need no database, no Java and no Windows, inside the free build minutes. The image is pinned by digest and uv by version and hash, the same as on GitHub.

Pipelines run on the next push, so push the mirror again after you enable them, or start a run from the Pipelines page. Open the pipeline, read each step's log, and copy the address of the result page.

## 4. Record, check, commit

```
pwsh owner-labs/bitbucket/Record-Run.ps1 -PipelineUrl https://bitbucket.org/<workspace>/keptcurrent/pipelines/results/1 -Result SUCCESSFUL
uv run python owner-labs/check.py bitbucket
```

The checker passes when every branch on GitHub has the same commit on Bitbucket, the result page address has the right shape, and the result is SUCCESSFUL. It cannot open the page itself, so it trusts the result you typed; the address lets anyone check it. Commit the evidence file yourself, with no co-author line, and push it to both remotes.
