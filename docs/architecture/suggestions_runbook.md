---
component: suggestions_runbook
title: Runbook: Suggestions
status: planned
milestone: suggestions
serves:
  - labyrinthe::books::suggestions
---

# Runbook: Suggestions

How to take Suggestions from merged code to contributors sending suggestions, and how to run it afterwards. Follow the sections in order. A step marked **(after #n)** needs that issue's work first; until then, skip it and come back.

## 0. Where things stand

| Piece | Issue | PR | What it gives |
| --- | --- | --- | --- |
| Product pages | — | #485 | what Suggestions is, rule by rule |
| Architecture (and this runbook) | — | #558 | how it is built |
| Request format and labels | #560 | #569 | the issue a suggestion becomes; the `suggestion` and `problem report` labels (already created) |
| Source map | #559 | #572 | which file and field each entry's words come from |
| "Suggest an edit" links | #564 | #574 | the links on the site, behind `SUGGEST_URL` |
| Contribute mode: accounts and sign-in | #561 | #576 | Google sign-in, accounts, terms, limits, the admin page |
| Checks before sending | #562 | (in progress) | what a draft must pass |
| Suggesting in chat, and filing | #563 | — | `/contribute/mcp`, the GitHub App filing issues |
| Suggest page (the editor) | #564 | #583 | `/contribute/suggest` |
| `/take-up`, release-notes credit | #565 | — | the committee turning a request into a pull request |
| Manifests and monitoring | #566 | #580 | `chat/deploy/` for the contribute mode: Deployment, volumes, backups, routes and rate limits, alerts |
| Homelab side | #567 | — | the Secret |
| Terms and privacy notice | #568 | — | the Club's agreement |

**Gates before anyone outside the committee can use it:**
1. Rules in chat is live: the reading server is deployed (#508) and `CHAT_URL` is set.
2. The Labyrinthe Club has agreed the contribution terms (#568). Until then `terms.md` is a draft, and `SUGGEST_URL` stays unset.

## 1. Merge the stack

The PRs are one GitHub stack (https://github.com/christiffer/labyrinthe_books/stack/575). Merge it bottom up, on GitHub or with `gh stack merge`, once each PR's checks pass. Merging changes nothing for players: the links need `SUGGEST_URL`, and the contribute mode needs a Deployment.

After merging, check:
- `devbox run check` passes on main (the rules index now has `sources.json` and `sources/`);
- the next chat image (`chat-image.yml`) builds: it carries the contribute code and the sources.

## 2. Accounts and keys (one time)

Keep every secret out of the repository. Each goes into the homelab's Secret (step 3) or a repository secret, nowhere else.

### 2.1 Google sign-in (contributors)
1. In the Google Cloud console, create a project (e.g. "Labyrinthe rules").
2. **OAuth consent screen:** External; app name "Labyrinthe rules"; support email and developer contact the committee's; scopes `openid` and `email` only (no sensitive scopes, so no Google verification). Add the privacy notice's URL (#568) when it exists.
3. **Publish the app** ("In production"). In "Testing", only listed test users can sign in, and their sign-ins expire after 7 days.
4. **Credentials → OAuth client ID → Web application**, with the authorised redirect URI `https://rules.christiffer.com/contribute/oauth/google/callback`. Add `http://localhost:8000/contribute/oauth/google/callback` to a second client for local testing, not this one.
5. Keep the client ID and secret for step 3 (`GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`).
6. The MCP sign-in (#563) uses the same redirect URI: no second one is needed.

### 2.2 GitHub sign-in (the committee's admin page)
1. GitHub → Settings → Developer settings → OAuth Apps → New: name "Labyrinthe rules admin", homepage `https://rules.christiffer.com/`, callback `https://rules.christiffer.com/contribute/admin/callback`.
2. Generate a client secret. Keep both (`GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET`).
3. Who gets in: anyone GitHub says can push to, maintain or administer `christiffer/labyrinthe_books`, checked at each sign-in. To add or remove a committee member, change their access to the repository; an admin session lasts 8 hours at most.

### 2.3 Two GitHub Apps (filing, and `/take-up`) **(after #563 and #565)**
Two Apps, so the key in the internet-facing pod can't push code. For each: GitHub → Settings → Developer settings → GitHub Apps → New, homepage the site, no webhook, "Only on this account", installed on `christiffer/labyrinthe_books` only, no account permissions; generate a private key (a `.pem` file) and note the App ID and installation ID.
1. **Labyrinthe suggestions** (filing): Issues: read and write, Metadata: read. Nothing else. Its id, installation id and key go to the homelab (§3), as `GITHUB_APP_ID`, `GITHUB_APP_INSTALLATION_ID` and the key file mounted at `GITHUB_APP_PRIVATE_KEY_PATH` (or its text in `GITHUB_APP_PRIVATE_KEY`). Create the labels `suggestion` and `problem report` in the repository first; the `book:` labels exist already.
2. **Labyrinthe take-up**: Contents, Pull requests and Issues: read and write, Metadata: read; no Workflows permission. Its id and key go into a GitHub environment (`take-up`) that only `main` may use: Settings → Environments → New environment `take-up`, Deployment branches and tags: "Selected branches", `main` only; environment secrets `TAKE_UP_APP_ID` (the App ID) and `TAKE_UP_APP_PRIVATE_KEY` (the whole `.pem` file). Never into the homelab. (`take-up.yml` mints its token with only those three permissions, and runs nothing from the branch it pushes to.)
   If the filing App's bot isn't `labyrinthe-suggestions[bot]` (its slug, then `[bot]`), set the repository variable `SUGGESTIONS_BOT` to its login: Take-up and the release notes trust requests only from issues it opened.
3. Branch protection on `main` must apply to the take-up App too (no bypass), so it can only open pull requests.

### 2.4 The session secret
Nothing to do: the homelab's tofu generates it (§3.1). Changing it later ends sign-ins in progress and makes open pages' forms fail once; signed-in sessions survive.

## 3. Homelab **(after #567)**

`chat/deploy/` (#566) brings the contribute Deployment, its Service, its volume, routes and rate limits, network policy and alerts. In the homelab repository, as #567 sets out:
1. **Create the Secret first:** Argo CD syncs the Deployment as soon as the manifests reach main, and the pod waits (`CreateContainerConfigError`) until the Secret exists. `labyrinthe-contribute` in the `labyrinthe-chat` namespace, with these keys (the names `deployment-contribute.yaml` reads):

   | Key | From | Needed |
   | --- | --- | --- |
   | `SESSION_SECRET` | §2.4: generated by the homelab's tofu | yes |
   | `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` | §2.1 | yes |
   | `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET` | §2.2 | no: without them the admin page says it isn't set up |
   | `GITHUB_APP_ID`, `GITHUB_APP_INSTALLATION_ID` | §2.3, the filing App | yes |
   | `github-app-private-key.pem` | §2.3, the filing App's `.pem` file | yes: mounted as a file, never an environment variable |
   | `DRAFT_TERMS_ACCOUNTS` | the committee's test accounts' email addresses, comma-separated | only for the smoke test (step 5); `PLACEHOLDER` otherwise, which matches no account. Email addresses stay out of git, so it is here rather than in the Deployment |

   Never the take-up App's key. The homelab keeps secrets as AWS SSM parameters, delivered by External Secrets, and tiffer/homelab#919 (on the homelab's Forgejo) adds them:
   - in `infrastructure/tofu/aws/k3s/ssm.tf`, one SecureString parameter per key under `/homelab/k8s/labyrinthe-chat/labyrinthe-contribute/` (`session-secret`, `google-client-id`, `google-client-secret`, `github-client-id`, `github-client-secret`, `github-app-id`, `github-app-installation-id`, `github-app-private-key`, `draft-terms-accounts`). `session-secret` is generated by tofu; the others are *seeded*: tofu creates them with `PLACEHOLDER` and never overwrites their value;
   - `kubernetes/apps/labyrinthe-chat/external-secret.yaml`, the `ExternalSecret` `labyrinthe-contribute` on the `aws-ssm` ClusterSecretStore, mapping each parameter to its key above.

   After that PR is merged and its tofu applied, put the seeded values into SSM yourself, never through git, e.g. `aws ssm put-parameter --overwrite --type SecureString --name /homelab/k8s/labyrinthe-chat/labyrinthe-contribute/google-client-id --value '…'`, and `--value file://labyrinthe-suggestions.private-key.pem` for the key (delete the file afterwards). Leave `draft-terms-accounts` as `PLACEHOLDER` (it matches no account) until step 5. External Secrets syncs within the hour (annotate the ExternalSecret `force-sync=$(date +%s)` to sync now): check `kubectl -n labyrinthe-chat get externalsecret labyrinthe-contribute` says `SecretSynced` and the Secret holds real values **before** this repository's contribute manifests (#580) reach main. A placeholder would start the pod with a wrong client or key.
2. **Storage:** nothing to add. `chat/deploy/` brings one 1 Gi claim, `labyrinthe-contribute-data` (`/data`, the database), on `longhorn-critical`, so it is backed up by Longhorn (the homelab's `critical` tier): a snapshot every 6 hours (4 kept) and a nightly backup to S3 (7 kept; the bucket keeps deleted ones 10 more days). Check in the Longhorn UI that its volume is in the `critical` group only (not also `default`: the homelab's docs/backups.md says why) and, the next morning, that it has a backup. **The product promises a closed account's details are gone from every copy within 3 weeks** (privacy 5): never give this volume longer retention, or copy it anywhere that keeps it longer. The same goes for `contribute.sqlite.before-restore` and the restored claim after a restore (§6).
3. **Routes:** nothing to add. `ingressroute-contribute.yaml` sends `/contribute/` and `/.well-known/oauth-*` on `rules.christiffer.com`, on the `tunnel` entrypoint, to the contribute Service with their rate limits; reading's generated Ingress keeps everything else. Check the homelab's Traefik has the `kubernetescrd` provider on (reading's rate limit already relies on it), that the cloudflared route for `rules.christiffer.com` goes to the `tunnel` entrypoint, and that Traefik's access log is off for that entrypoint or leaves out `Cf-Connecting-IP` (the app keeps no addresses, and neither may the route in front of it).
4. Argo CD syncs `chat/deploy/`. Check:
   - the `labyrinthe-contribute` pod is Running and Ready;
   - reading still answers: `python3 -I scripts/chat_probe.py https://rules.christiffer.com/mcp`;
   - `curl -s -o /dev/null -w '%{http_code}' https://rules.christiffer.com/readyz` is 404: the health checks aren't public;
   - the contribute pod's `/readyz` says the database answers: `kubectl -n labyrinthe-chat port-forward deploy/labyrinthe-contribute 9090` and `curl -s localhost:9090/readyz`;
   - `curl -s https://rules.christiffer.com/.well-known/oauth-authorization-server/contribute` answers the contribute mode's metadata (the route works);
   - the database was created: the first start runs the migrations;
   - the volume: in the Longhorn UI, `labyrinthe-contribute-data`'s volume is healthy with two replicas, in the `critical` group;
   - in Prometheus, the `labyrinthe-contribute` target is up and the `labyrinthe-contribute` rules are loaded.
5. **The smoke test (§4) needs sending to work while `terms.md` is a draft, for the committee only:** first set the `draft-terms-accounts` parameter (step 1) to the test accounts' email addresses, comma-separated, and let the Secret sync; then set `ALLOW_DRAFT_TERMS` to `"1"` in `chat/deploy/deployment-contribute.yaml` in a pull request (Argo CD's self-heal reverts a `kubectl set env`). Only those accounts can then send under the draft terms; any other account is told contributing isn't open yet (without `DRAFT_TERMS_ACCOUNTS` every account could, so never leave it out). Once §4 is done, set `ALLOW_DRAFT_TERMS` back to `"0"` in another pull request and put the parameter back to `PLACEHOLDER`. Never with `SUGGEST_URL` set.

## 4. Smoke test (committee only)

Do these with `SUGGEST_URL` still unset, so no player sees links.
1. **Sign in:** open `https://rules.christiffer.com/contribute/account`, sign in with Google with an account `DRAFT_TERMS_ACCOUNTS` names (§3.5), choose a name, agree the (draft) terms. Check too that an account it doesn't name can't send: the suggest page says contributing isn't open yet, and offers no Send.
2. **Admin:** open `/contribute/admin`, sign in with GitHub; your test account is listed with its email address. Suspend it with a reason; the account page now shows the reason. Lift it.
3. **(after #563)** In Claude, add a custom connector with `https://rules.christiffer.com/contribute/mcp`, sign in with Google, approve "Claude" on the consent page (it names the client and `claude.ai`), ask it to fix a word in a passage you choose, check the diff, agree (in the chat, or on the confirm page the link opens). An issue appears, by the Labyrinthe suggestions bot, labelled `suggestion` and `book: <book>` (and every book that prints the passage), with a link back. Report a problem the same way: `problem report`.
4. **(after #564)** Open `https://rules.christiffer.com/contribute/suggest?ref=<book>:<slug>&edition=<the release>` for the same passage (signed out first: it signs you in and comes back). Change a word, press Check: the diff and a preview of the new wording show, with anything pointed out. Send: the page shows the issue's link, and the issue says `From site`. Then:
   - put a line starting with `+ 1` in a box and Check: it is refused in plain words, with the escaped form, and there is no Send;
   - add `&edition=v00.01.1` to the address: the page asks you to make sure it is the passage you meant;
   - open a passage set into a chapter's layout (a chapter's own heading, say; the page says so): only "Report a problem" is offered. Report one, naming a second passage by its link from the site, and send it: `problem report`, with both passages;
   - with JavaScript on, Bold and Italic wrap the selection, and the preview and checks follow your typing after a pause; with it off, Check does the same.
5. **(after #565)** Comment `/take-up` on the test issue: the issue gets the link to a draft pull request on `suggestion/<issue>`, opened by the take-up App, with the change, `Closes #<issue>` and "Suggested by <name>"; `check.yml` and `label.yml` run on it. Check too:
   - `/take-up` from an account without write access does nothing, and `/take-up` on an issue you opened by hand answers that only requests sent through Suggestions are taken up;
   - change the same words on a branch and `/take-up into: #<that pull request>` on a second test request for the passage: the pull request gets a "needs reconciling" comment and label, and main's wording stays;
   - edit a third test request's text (any word) and `/take-up` it: it answers that the issue's text was edited and opens nothing.
   Close the pull requests and issues, and delete the `suggestion/<issue>` branches.
6. **Limits:** not worth exhausting by hand; the tests cover them.
7. **Close** the test account on its account page, and check it has gone from the admin page.

## 5. Switch on

When the gates in §0 are met:
1. **(after #563)** the connect page explains the contribute address; it goes out with the next release.
2. Set the repository variable `SUGGEST_URL` to `https://rules.christiffer.com/contribute/suggest`. The next **full** release puts "Suggest an edit" on every entry of the site (pre-releases never do).
3. Tell players (the forums, the next event).

## 6. Running it

- **Spam or abuse:** suspend the account on `/contribute/admin` with a reason; close or label the issues it filed. A suspended account can still read and close its account, not suggest.
- **A flood:** each account sends at most 20 a day (3 in its first week), everyone together 200 (`MAX_REQUESTS_PER_DAY`); an alert fires at 80% of the total. Lower it in the Deployment if needed.
- **New terms:** change `terms.md` (with the Club's agreement) and set a new `TERMS_VERSION`; every contributor agrees again before their next suggestion.
- **Privacy requests:** a contributor closes their own account. If one asks the committee to, there is no admin button yet: don't edit the database by hand (the image has no `sqlite3`, and without the app's foreign keys a hand delete leaves sessions behind). Ask them to close it themselves, or add a "close this account" action to the admin page (it calls the same `accounts.close`).
- **Rotating secrets:** Google or GitHub client secrets: make a new one, update the Secret, restart the pod, delete the old one. An App key: generate a second key, update the Secret (filing) or the `take-up` environment's secret, delete the old key. `SESSION_SECRET`: see §2.4.
- **Backups:** the homelab's, of the database's volume: Longhorn (the homelab's `critical` tier): a snapshot every 6 hours (4 kept) and a nightly backup to S3 (7 kept; the bucket keeps deleted ones 10 more days). So every copy is gone within 3 weeks (privacy 5). To take one now (before a risky change), make a snapshot or backup of the volume in the Longhorn UI.
- **Restore:** follow the comment at the top of `chat/deploy/manual/restore-contribute.yaml`:
  1. In the Longhorn UI, restore the backup (or snapshot) to a new volume and create its PV and PVC, `labyrinthe-contribute-restored` in `labyrinthe-chat`. Pause Argo CD's auto-sync (in the homelab's git if a parent Application declares this one: the parent would put it back), scale the contribute Deployment to 0 and wait for its pod to go.
  2. Set the file's image to the Deployment's; `kubectl create -f` it. It refuses while anything still has the database open. It copies the restored database with its `-wal` to `/tmp` (so the writes only in the `-wal` are kept), checks it, keeps the current database as `contribute.sqlite.before-restore` (SQLite's online backup, so with what was only in its `-wal`), puts the copy in place, and empties its browser sessions and its MCP clients' OAuth codes and tokens: every contributor and committee member signs in again, and every assistant connects again, so nothing signed out or revoked since the copy comes back. Requests sent since the copy stay on GitHub, but no longer count towards the limits.
  3. **A restore must not undo closures or suspensions** (privacy 5): every account closed since the copy is closed again, and every suspension made or lifted since is made or lifted again, before contributing reopens. When the database it replaces can be read, the Job does this itself, from that database, and its log says how many (`re-applied since the copy: …`). Set `RECONCILE` to `"0"` only when the restore is to undo a mistake in those, and then re-apply the rest by hand. When its log says to re-apply them by hand (a damaged database, a volume lost with its replicas), do it before step 4, from what the committee can see of the time since the copy's date:
     - suspensions: the admin page's Suspend and Lift, from the request issues the committee closed or labelled for abuse since that date and its notes;
     - closures: an account closed since is back with its email address. Closing leaves no list, so the admin page (the accounts now listed) and the request issues (who sent what, by name, since the copy's date) are all there is to go on, with any privacy request the committee had; close every account known to have closed since (as for privacy requests below). A closed account's anonymous marker (privacy 3) can't be rebuilt: the suspensions cover what matters.
  4. Delete the `labyrinthe-contribute-restored` claim, then its volume in the Longhorn UI (the class keeps volumes): it holds contributors' email addresses. Resume Argo CD's auto-sync, which brings the pod back. Everyone signs in again (the restore drops every session and assistant token).
  5. Delete `contribute.sqlite.before-restore` within 3 weeks (`kubectl -n labyrinthe-chat exec deploy/labyrinthe-contribute -- python -c 'import os; os.remove("/data/contribute.sqlite.before-restore")'`), once the restore is known good: it holds closed accounts' details too.

  A lost node: the volume has a replica on another node, and Longhorn moves the pod there; nothing to restore. A volume lost with both replicas: delete the `labyrinthe-contribute-data` claim, let Argo CD create a new one, and restore into it from a Longhorn backup (step 1 onwards).
- **Alerts:** in Grafana (`prometheusrule-contribute.yaml`): `LabyrintheContributeFilingFailing`, the latest filing in the last 24 hours failed on GitHub and none has succeeded since; a single failure is enough, since suggestions are rare (GitHub down, an expired or revoked key, the App uninstalled: check the pod's log and the App); `LabyrintheContributeDayTotalHigh`, the day's total past 80% of `MAX_REQUESTS_PER_DAY` (a flood: see above). The volume's backups are watched with the homelab's other Longhorn backups.
- **Switching off:** unset `SUGGEST_URL` (the links go at the next release; to remove them sooner, re-run the release's site deploy), and set the contribute Deployment's `replicas` to 0 in `chat/deploy/deployment-contribute.yaml`, in a pull request (sign-in and filing stop once Argo CD syncs; reading is unaffected). In a hurry, pause the Application's auto-sync and `kubectl scale` it to 0 first: with auto-sync on, self-heal brings it back.

## 7. Developing locally

To try it without any keys, use the test mode: `devbox run --config chat dev` serves `http://localhost:8001` with no sign-in (a local "Sign in as" form; MCP without a token) and writes each request to `build/dev-data/filed/` instead of filing it (`chat/README.md`, Running a test version locally). Point the site at it with `SUGGEST_URL=http://localhost:8001/contribute/suggest devbox run site --serve`. It runs only on localhost; never set `DEV_NO_AUTH` on the homelab. The rest of this section is for testing the real sign-in.

```sh
devbox run rules-index                     # build/index/ with sources.json and sources/
MODE=contribute INDEX_DIR=$PWD/build/index METRICS_PORT=0 DB_PATH=$PWD/build/contribute.sqlite \
  PUBLIC_URL=http://localhost:8000 COOKIE_SECURE=0 SESSION_SECRET=$(openssl rand -hex 32) \
  GOOGLE_CLIENT_ID=… GOOGLE_CLIENT_SECRET=… GITHUB_CLIENT_ID=… GITHUB_CLIENT_SECRET=… \
  devbox run --config chat serve          # http://localhost:8000/contribute/account
SUGGEST_URL=http://localhost:8000/contribute/suggest devbox run site --serve   # the site with the links
devbox run --config chat test             # the tests (fake Google and GitHub; no keys needed)
```

Use a separate Google OAuth client for local testing, with the redirect URI `http://localhost:8000/contribute/oauth/google/callback`, and a separate GitHub OAuth app with `http://localhost:8000/contribute/admin/callback`.
