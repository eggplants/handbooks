# Permitted use

ARTEX actually runs real tools such as `curl` and `nmap`. If you point it at the wrong target, the probing becomes an attack on someone else's system. The global edition spells out what you may use it for in a document that the login screen makes you accept.

## The Usage Notice on the login screen

Besides a username (fixed to `ARTEX`) and a password, the login screen has a checkbox, "I have read and agree to the Usage Notice". The "Log in" button stays disabled until you tick the box and enter the password. The "Usage Notice" link opens the full text of the "ARTEX Usage Notice and Disclaimer" (Version v1.0, effective September 18, 2026). Your agreement is not saved, so the login screen asks for it every time you open it.

![The login screen. It shows the username, the password, the checkbox for agreeing to the Usage Notice, and the Log in button](../images/screen-login.png)

Three articles bear on permitted use.

- Article 2 (permitted scope): ARTEX is provided only for personal study, learning from the code, exploring the principles of security techniques, and technical verification in a local isolated environment that you built yourself. The notice says it suits uses that are neither offensive nor destructive, such as learning, academic research, and code review.
- Article 3 (prohibited): scanning, probing, exploiting, or attacking websites, online services, and networked systems that belong to others or to third parties. A parenthetical adds that this holds whether or not you are authorized and whether or not the asset is yours. The article also prohibits real penetration tests, attack-and-defense exercises, red team and blue team exercises, and use in production environments. It lists destructive or criminal acts too, such as unauthorized intrusion, data theft, extortion, and denial of service.
- Article 6 (compliance with laws): you are responsible for obeying the laws of your own country and region on network security, data protection, and computer crime. You alone bear the responsibility for any violation.

Besides these, Article 1 states the AGPL-3.0 license, and Article 5 says that the author does not run a centralized service and neither collects nor sends usage data. The text appears in the language of the screen (English, Korean, Chinese, or Spanish). There is no Japanese version, so this book is based on the English text.

## The warning in the README

The README says at the start that the repository is published only to build defensive and detection skills inside authorized environments. It then says that in October 2026 several Korean news organizations reported that investigators had found signs that the upstream ARTEX was used in breaches of personal information at Korean financial institutions, and that the investigation continues. This book has not verified the report.

The README asks four things of its users.

- Do not scan, probe, or attack any target that you do not own or do not have explicit written permission to test.
- Do not target live services or other people's assets. To test, use an environment that you prepared yourself and isolated.
- Read it from the defender's point of view.
- Follow the laws of your own country and region on network security, data protection, and computer crime. Even with permission, be careful how you handle the personal data that a diagnosis exposes.

The README leaves one exception, targets for which you have written permission. The notice on the screen does not allow even that.

## This book's policy

The two documents disagree, so this book follows the narrower one. Every example was run inside a Docker network with no route to the outside, against only a small web server, `acme-shop`, written for these examples. Whatever ARTEX does, it cannot reach beyond that network. [Build a closed lab with `docker network create --internal`](../recipes/isolated-lab.md) shows how to build it.

This book does not describe procedures for attacking real targets, or ways to make probing evade detection. Part 5 covers how the probed side can find ARTEX's traces.

## Safeguards inside ARTEX

ARTEX has three mechanisms that stop risky operations. Each one watches the operations that ARTEX runs and stops them; none of them blocks traffic itself.

- Intercept rules: when a tool name or its input matches a string or regular expression you set, ARTEX rejects the run, waits for approval, or allows it. Twenty rules that reject destructive operations such as `rm -rf` and `DROP TABLE` come built in, and 19 of them are enabled by default.
- Asset blocking: refuses it when an agent tries to register the domains or IP addresses you specify as assets with `insert_assets`. Four rules that block domains containing `.gov`, `.gov.cn`, `.edu`, and `.edu.cn` are there from the start.
- Approvals: when an operation matches a rule that is set to wait for approval, a person decides whether to allow or reject it.

[Safeguards against risky operations](../safety/README.md) explains the details. These are fences around agents that act on the LLM's judgment. They do not limit, on the network side, whom ARTEX probes. To limit its targets, narrow where the network of the container that runs ARTEX can reach.
