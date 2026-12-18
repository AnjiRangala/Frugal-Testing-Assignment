# GitHub Publishing Steps

## Current State

- Local Git repository initialized in `C:\ft\Frugal-Testing-Assignment`.
- No remote, commits, staging, or push has been created.
- An unauthenticated fetch of the requested GitHub URL returned 404. This does not distinguish an absent repository from a private repository the current session cannot view.
- The configured global Git author identity does not match the candidate. Do not commit using the current global identity.

## Confirm Before Publishing

1. Is `AnjiRangala/Frugal-Testing-Assignment` an existing private repository, or should one be created?
2. Should the repository be public or private? Do not change visibility without explicit confirmation.
3. What commit email should be used for Rangala Anji? The global Git identity currently belongs to a different person.
4. Is there explicit approval to push the prepared submission?

## Authenticate

After the destination and visibility are confirmed, authenticate with GitHub CLI in a terminal:

```powershell
gh auth login
gh auth status
```

Complete any browser/device verification directly in the terminal/browser. Do not paste passwords, access tokens, or recovery codes into chat.

## Verify Destination Before Adding a Remote

```powershell
gh repo view AnjiRangala/Frugal-Testing-Assignment
```

If the repository exists and is the intended destination, add the remote only after confirmation:

```powershell
git remote add origin https://github.com/AnjiRangala/Frugal-Testing-Assignment.git
git remote -v
```

If it does not exist, create it only after confirming the requested visibility. Do not use overwrite, force-push, or destructive cleanup commands.

## Commit and Push (After Approval)

Set the repository-local author identity using the email supplied by the candidate, then stage and review the exact file list. Do not copy the current global identity. For example, after the candidate confirms the email:

```powershell
git config user.name "Rangala Anji"
git config user.email "<confirmed candidate email>"
git add .
git diff --cached --stat
git status --short
git commit -m "Prepare Frugal Testing assignment for submission"
```

Push only after the candidate explicitly approves:

```powershell
git push -u origin main
```

If the local branch is not `main`, inspect `git branch --show-current` and agree on the target branch before pushing.