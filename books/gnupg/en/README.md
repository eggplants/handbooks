# Introduction

How do you check that a design document you received by email was really sent by the person it appears to come from? And in the other direction, is it safe to attach a file that contains a client's personal data to an email? Even if you put a password on a `.zip` file, you still have to send that password by another route.

![Left: a file that arrives as plaintext. Right: a file that arrives encrypted and signed.](images/before-after.svg)

GnuPG is a command-line tool that solves both problems with a pair of keys. If you encrypt a file with the recipient's public key, only the holder of the matching secret key can read it. If you sign a file with your own secret key, the recipient can use your public key to confirm two things: that you signed it, and that its content has not changed on the way. The command is `gpg`, and the same keys also work for signing Git commits, verifying packages and authenticating over SSH.

## Audience

This book assumes that you can type basic commands in a terminal. You do not need to know the mathematics of cryptography or the OpenPGP specification. The book explains what a key pair can do and where to be careful.

## Version

The explanations and examples in this book are based on GnuPG 2.5.24, released on September 23, 2026. Check your version with `gpg --version`. The examples were produced by running GnuPG 2.5.24, built from source together with its dependencies, in a Debian 13 container.

## Conventions

Command lines start with `$` to set them apart from their output. The examples use the login name `alice` and the home directory `/home/alice`. The output includes the messages `gpg` writes to standard error. Key fingerprints and signature times will differ in your environment.

```console
$ gpg --version | head -1
gpg (GnuPG) 2.5.24
```

So that no real key is damaged, the examples use keys prepared for two people, Alice and Bob. Alice (`alice@example.com`) is "you" in this book, and Bob (`bob@example.com`) is the person you correspond with. Many examples start from the point where the keys created so far already exist.

## Reading this book

If you are new to GnuPG, [Basic usage](basics/README.md) in Part 1 lets you create a key and try encryption and signing from start to finish. Part 2 covers key management, exchanging keys with other people, and the finer points of encryption and signing. It also covers `gpg-agent`, configuration files and the SSH integration. Part 3 collects examples that combine GnuPG with other tools, such as signing Git commits. From Part 2 on, you can go straight to the section you need.
