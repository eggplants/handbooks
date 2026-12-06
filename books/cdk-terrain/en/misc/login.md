# `cdktn login`: log in to HCP Terraform

To use HCP Terraform (formerly Terraform Cloud) or Terraform Enterprise as the place where state is kept, you need an API token. `cdktn login` gets that token and saves it in the credentials file that Terraform reads. This book does not use an HCP Terraform account, so it did not run this command. The behavior described below was confirmed by reading the `cdktn` source.

```console
$ cdktn login
```

When you run it, it opens the token creation page in a browser (`https://app.terraform.io/app/settings/tokens?source=terraform-login`) and asks you to enter the token. The characters you type are hidden as `*`. The token is saved in plain text in `~/.terraform.d/credentials.tfrc.json`. This is the same file that `terraform login` uses, so `terraform` and `tofu` use the same token afterward.

To use Terraform Enterprise, pass the host name to `--tfe-hostname`.

```console
$ cdktn login --tfe-hostname tfe.example.com
```

In an environment without a terminal, you can pass a token you saved earlier through standard input.

```console
$ cat my-token.txt | cdktn login
```

When you run `cdktn init` without `--local`, the same login flow starts too ([`cdktn init`: create a project](../basics/init.md)). If a valid token is already saved, the login step is skipped.
