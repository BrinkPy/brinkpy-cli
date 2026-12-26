# Security Policy

## Reporting a Vulnerability

If you find a security problem in Brinkpy CLI or in the Brinkpy service at brinkpy.app, please email brinkpy.app@gmail.com instead of opening a public issue. Include what you found, how to reproduce it, and the Brinkpy version (`brinkpy --version`) if it concerns the CLI.

I usually answer within a few days. I'll keep you informed while I work on a fix, and I'll credit you when the fix is released, unless you prefer not to be named.

The same contact is published in [security.txt](https://brinkpy.app/.well-known/security.txt).

## Supported Versions

Fixes go into the latest release of Brinkpy CLI. To get them, upgrade with `pip install --upgrade brinkpy`. The Brinkpy service is updated for all users at once.

## Testing Guidelines

- Test only with your own account and your own data.
- Don't try to access other users' runs or accounts.
- Don't run load or denial-of-service tests. The service has usage limits, and they apply to testing too.
