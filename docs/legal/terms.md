---
title: "Terms of Service"
description: "The terms that apply to using Brinkpy CLI and the Brinkpy API, including accounts, subscriptions, free trials, acceptable use, and limits of liability."
---

# Terms of Service

Legal terms can be long, so here is what matters most. With Brinkpy:

- **Your problems and results are yours.**
- **We don't keep copies of them.** The API deletes your problem file when the run finishes, and the result files as soon as it sends them back to you. The results you save stay on your computer.
- **We don't train AI on your problems or results.**
- **We never sell your problems or results.** Our request logs keep only the details listed in the [Privacy Policy](privacy.md).

Last updated: December 30, 2026

These terms apply to the Brinkpy API, the website at brinkpy.app, and Brinkpy CLI when you use it to access the Brinkpy API (together, "Brinkpy"). The Brinkpy CLI source code and the packaged example problems are licensed separately under the Apache License 2.0, as described in [Brinkpy CLI, Documentation, and API](#brinkpy-cli-documentation-and-api). Brinkpy is developed and operated by Cesar Carrasco ("we", "us"). By creating an account or using Brinkpy, you agree to these terms, including the arbitration of disputes described in [Disputes](#disputes). Brinkpy CLI asks you to confirm your agreement before your first run, and again when these terms change. If you do not agree, do not use Brinkpy.

## Accounts

You need an account to run analyses, designs, and simulations. You sign in through Auth0, as described in [User Authentication](../auth.md).

You must be at least 13 years old to use Brinkpy, or older if the law where you live requires it. If you are under 18, a parent or guardian must agree to these terms for you.

- Give an email address you can receive mail at, and keep it current.
- Keep your sign-in private. Each account is for one person. Do not share it.
- You are responsible for what is done with your account.

## Free Access and Paid Plans

Brinkpy is free to use at this time. Paid plans will be introduced later, and we will announce them at least 30 days before any charge applies. When paid plans are available:

- **Free trial.** A new user can use Brinkpy free for 14 days from their first run. Users who already use Brinkpy when the paid plans start get 14 days from the start date. No payment method is needed for the trial.
- **Plans.** An Academic plan for students and teachers, and a Professional plan for everyone else, each billed monthly or yearly. Current prices are shown on the [home page](../index.md#pricing).
- **Academic eligibility.** The Academic plan is offered automatically when the verified email address of your account belongs to a university or other academic institution. If you believe you qualify but are not offered it, write to us. We may ask for reasonable proof, and we may move an account to the Professional plan at its next renewal if it no longer qualifies.
- **Course codes.** We may give teachers promotion codes for their students. A code may be used only as stated when it is issued.
- **Renewal.** A subscription renews automatically at the end of each billing period until you cancel it. You can cancel at any time. Cancellation takes effect at the end of the current billing period, and you keep access until then.
- **Failed payments.** If a renewal payment fails, the payment is retried for a limited time. Access continues during that time, and stops if the payment still fails.
- **Price changes.** We may change prices. A change applies to an existing subscription only from its next renewal after we give you at least 30 days' notice.
- **Refunds.** See the [Refund Policy](refunds.md).

## Payments

Subscriptions are sold through Stripe, which acts as the merchant of record through its Link service. Stripe processes your payment, collects any sales tax or value-added tax, and issues your receipts and invoices. Your purchase is also subject to the terms Stripe shows at checkout. We never receive your full card details.

Academic prices include any sales tax or value-added tax. Professional prices are shown before tax, and tax is added at checkout where it applies.

## Your Problems and Results

Your problem files, profiles, and results remain yours. You grant us a limited, temporary license to host, copy, and process your uploaded problem file solely as needed to run your request and return the results to you. We use an uploaded problem file only to run the request you sent it with. The API deletes it when the run finishes, and deletes the result files as soon as it sends them back to the CLI. See the [Privacy Policy](privacy.md).

## Acceptable Use

Do not:

- Try to get around the limits of a plan, the [usage limits](../cli/index.md#usage-limits), or the rules for problem files described in the documentation, or try to access files, programs, or the network from a problem file.
- Try to access another user's data, or probe, test, or attack the security of Brinkpy, except as allowed in writing by us.
- Send requests designed to overload the service, or use automated means to send requests at a rate no person running the CLI would.
- Resell, rent, or share access to Brinkpy, or use it to offer a competing service.
- Send requests to the Brinkpy API other than through Brinkpy CLI, a version of it that you changed for your own use, or other software we provide.
- Use a changed version of Brinkpy CLI, or any other software or service, to send requests to the Brinkpy API for other people. You may distribute changed versions of Brinkpy CLI under the Apache License 2.0, but only the person who changed a version may use it with the Brinkpy API. Sharing unchanged copies of Brinkpy CLI is fine.
- Use Brinkpy for anything unlawful.

We may suspend or close an account that breaks these rules, with notice where reasonable.

## Engineering Results

Brinkpy computes reliability estimates from the problem you define. The results depend on your limit state function, your probability distributions, and the methods and options you choose, and every method has limitations described in the documentation.

You are responsible for checking that the problem you define represents your system, and for verifying the results before relying on them. Brinkpy does not replace professional engineering judgment, design codes, or review by a qualified engineer. Do not use Brinkpy as the only basis for a decision where a failure could cause injury, death, or significant property damage.

## Brinkpy CLI, Documentation, and API

Brinkpy CLI and the packaged example problems are open source under the [Apache License 2.0](https://github.com/BrinkPy/brinkpy-cli/blob/main/LICENSE). You may use, copy, modify, and distribute them under that license. The license covers only that code. It gives no copyright, patent, or other rights to the Brinkpy API, the service it provides, or the documentation, even though the documentation's source files are in the same repository (see its [NOTICE](https://github.com/BrinkPy/brinkpy-cli/blob/main/NOTICE) file). Using the Brinkpy service is governed by these terms, including the Acceptable Use rules above.

The Brinkpy API and the documentation are owned by us and protected by copyright. You may not copy, modify, or distribute the documentation except as the law permits. The Brinkpy name and logo are our trademarks. Modified versions of the CLI must not be named, branded, or presented as Brinkpy, or as endorsed by us.

## Feedback

If you send us suggestions, ideas, or other feedback about Brinkpy, for example in a GitHub issue or by email, we may use them to improve Brinkpy or for any other purpose, without any obligation or payment to you. Feedback does not include your problem files, profiles, or results, which remain yours as described in [Your Problems and Results](#your-problems-and-results). Please send only feedback you have the right to share.

## Availability and Changes

We aim to keep Brinkpy available, but we do not promise that it will always be available or free of errors. We may change, add, or remove features. We may stop offering Brinkpy, and if we do, we will give at least 30 days' notice and refund any prepaid time you cannot use.

## Disclaimer

Brinkpy is provided "as is" and "as available". To the extent the law allows, we disclaim all warranties, express or implied, including warranties of merchantability, fitness for a particular purpose, accuracy, and non-infringement.

## Limitation of Liability

To the extent the law allows, we are not liable for any indirect, incidental, special, consequential, or punitive damages, or for lost profits, data, or business, arising from your use of Brinkpy, including any decision based on its results. Our total liability for any claim relating to Brinkpy is limited to the greater of US$100 or the amount you paid for Brinkpy in the 12 months before the claim.

Some places do not allow some of these limits. Where that is the case, they apply only as far as the law allows.

## Ending Your Use

You can stop using Brinkpy at any time. To close your account and have your data deleted, write to us (see [Privacy Policy](privacy.md#your-choices-and-rights)). If we close your account because you broke these terms, no refund is due.

## Changes to These Terms

We may update these terms. We will post the new version on this page with a new date, and for material changes we will notify you by email or in the CLI at least 30 days before they take effect. If you keep using Brinkpy after that, the new terms apply.

## Law

These terms are governed by the laws of the State of Texas, USA, without regard to its conflict of laws rules. This does not take away any protection you have under the mandatory consumer laws of the country where you live.

## Disputes

If you have a dispute with us about Brinkpy or these terms, email us first at brinkpy.app@gmail.com and describe it. We will try to resolve it with you informally within 30 days.

If we cannot resolve it that way, the dispute will be decided by binding arbitration administered by the American Arbitration Association (AAA) under its rules that apply to the dispute, before a single arbitrator. The arbitration will take place in El Paso, Texas, or by videoconference. The arbitrator's award is final and binding, and judgment on it may be entered in any court that has jurisdiction. The Federal Arbitration Act governs this agreement to arbitrate.

You and we may bring claims against each other only individually, not as a plaintiff or class member in a class, collective, or representative proceeding. The arbitrator may not combine the claims of more than one person or preside over any class, collective, or representative proceeding.

**You and we each give up the right to a trial by jury** for any dispute about Brinkpy or these terms, to the extent the law allows.

## Contact

Questions about these terms: brinkpy.app@gmail.com
