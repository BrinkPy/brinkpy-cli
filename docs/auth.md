---
title: "Authentication"
description: "How Brinkpy CLI signs you in to the Brinkpy API through your browser with Auth0, how to check your sign-in status, and how to fix sign-in problems."
---

# Authentication

Brinkpy CLI requires authentication with the Brinkpy API to run analyses, design workflows, and simulations.

Authentication is provided through [Auth0](https://auth0.com), a widely used identity platform.

!!! info "Automatic authentication"
    You do not need to authenticate manually before using Brinkpy CLI. The first time you run `analyze`, `design`, or `simulate`, the CLI checks for a valid token. If none is found, it starts the sign-in flow before the command proceeds. Later commands reuse the stored token. Other commands, such as `profile` and `examples`, do not require sign-in.

    You can also sign in at any time using `brinkpy user auth`.

## Authenticate User

Start the sign-in flow to obtain an access token:

```bash
brinkpy user auth
```

The sign-in flow works as follows:

1. Brinkpy prints a sign-in link and a user code, and opens the link in your browser at `auth.brinkpy.app`.
2. Check that the code shown in the browser matches the code printed in the terminal.
3. **First time:** select **Sign up** to create your account. On later sign-ins, select **Log in**.
4. Return to the terminal. Sign-in completes automatically.

The sign-in link already includes the user code, so you do not need to type it. If the browser doesn't open, for example on a remote server or in Google Colab, select the printed link or copy it into a browser (see [Running Brinkpy in a Browser](cli/browser.md)).

Auth0 also sends you an email with a verification link. You can run Brinkpy without clicking it. It's needed only for the Academic plan (see [Plans and Subscription](subscription.md)).

If you are already signed in, `brinkpy user auth` keeps your current sign-in. To sign in again, for example with a different account, add `--force`:

```bash
brinkpy user auth --force
```

If your browser is still signed in to the previous account at `auth.brinkpy.app`, it may sign you in to that account again. To choose a different account, open the sign-in link in a private browser window. Your previous sign-in stays in place until the new one completes.

## Check Authentication Status

Show the user ID of the account you are signed in with:

```bash
brinkpy user id
```

This prints `User is authenticated as:` followed by your user ID, or `User is not authenticated.` if no sign-in information is stored. The command only reads the stored sign-in information. It does not check whether the token has expired. Brinkpy handles expired tokens automatically the next time you run `analyze`, `design`, or `simulate`.

## Terms of Service

On your first run, after you choose the problem file, Brinkpy asks you to accept the [Terms of Service](legal/terms.md). It shows the link and a short summary, and you type `yes` to accept. The command then continues by itself. Brinkpy asks again only when the terms change. If you type anything else, nothing runs, and Brinkpy asks again on your next run.

To accept the terms without a run, for example before using Brinkpy from a script that can't answer the question, run:

```bash
brinkpy user terms
```

Add `--yes` to accept without being asked. Brinkpy records which version of the terms you accepted and when, linked to your account (see the [Privacy Policy](legal/privacy.md)).

## Authentication Notes

- Brinkpy refreshes expired access tokens automatically. You are asked to sign in again only if the refresh fails.
- The CLI uses only public Auth0 values (domain, client ID, and audience) and does not store any client secret.
- Sign-in information is sent only to Auth0 (to sign in and refresh tokens) and to the Brinkpy API.
- Tokens are stored in a file named `auth_tokens.json` in your user configuration folder:
    - macOS: `~/Library/Application Support/Brinkpy/`
    - Linux: `~/.config/Brinkpy/`
    - Windows: `%LOCALAPPDATA%\Brinkpy\Brinkpy\`

    On macOS and Linux, the file can be read only by your user account. Deleting the file signs you out.

## Troubleshooting

Brinkpy checks whether your stored token is still valid, refreshes it when possible, and starts a new sign-in when required. If you still have problems:

1. Make sure you have an active internet connection.
2. Check that you can open `https://auth.brinkpy.app` in your browser.
3. If you see `Device code expired`, run the command again to start a new sign-in.
4. Sign in again with `brinkpy user auth --force`.

For persistent issues, contact support at [brinkpy.app@gmail.com](mailto:brinkpy.app@gmail.com).
