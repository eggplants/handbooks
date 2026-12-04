# How trust works

The values that appear in a listing, such as `ultimate`, `full` and `unknown`, come from two separate judgments combined. You do not have to sign and judge every single key by hand. GnuPG's trust model lets you widen the range of keys whose judgment you can leave to other people.

![A chain of trust: if Alice trusts Bob, whom she has signed, then Carol's key, which Bob has signed, also becomes valid](../images/trust.svg)

The two judgments are validity and owner trust. Validity expresses how likely it is that the key belongs to the person named in its user ID. Owner trust expresses how far you can rely on the owner of a key when they check other people's keys and sign them. The former is a fact about each key, and the latter is your own assessment of its owner.

Validity is determined as follows. Your own key is `ultimate`, and a key you have signed becomes `full`. In addition, a key signed by a person whom you trust as a key owner also becomes valid.

The example starts from the situation in which Alice knows Bob and has signed his key. Bob has signed Carol's key. Alice imports Carol's key.

```console
$ gpg --quick-sign-key 0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2029-12-03

pub  ed25519/25FF3E7E3D0954E6
     created: 2026-12-04  expires: 2029-12-03  usage: SC  
     trust: unknown       validity: unknown
      0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6

     bob <bob@example.com>

This key is due to expire on 2029-12-03.
$ gpg --import carol.pub.asc
gpg: key E62481BB892F70D8: public key "carol <carol@example.com>" imported
gpg: Total number processed: 1
gpg:               imported: 1
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   1  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: depth: 1  valid:   1  signed:   1  trust: 1-, 0q, 0n, 0m, 0f, 0u
gpg: next trustdb check due at 2029-12-03
$ gpg -k bob carol
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6
uid           [  full  ] bob <bob@example.com>
sub   cv25519 2026-12-04 [E]
      00535C4E7241D3B6CD24363A4358F372415FEC25

pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      D7B1F43F29F5902E4856E160E62481BB892F70D8
uid           [  undef ] carol <carol@example.com>
sub   cv25519 2026-12-04 [E]
      006B354D92520C5A09F2FA9AA5533363B82BFA90
```

Bob's key is `full` because Alice signed it. Carol's key stays `undef` (validity undetermined) even though Bob has signed it, because Alice does not yet trust Bob's checking.

Alice decides to place trust in Bob's checking of other people's keys. She uses the `trust` command of `--edit-key`.

```console
$ printf 'trust\n4\nquit\n' | gpg --batch --no-tty --command-fd 0 --edit-key bob@example.com
$ gpg -k bob carol
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   1  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: depth: 1  valid:   1  signed:   1  trust: 0-, 0q, 0n, 0m, 1f, 0u
gpg: depth: 2  valid:   1  signed:   0  trust: 1-, 0q, 0n, 0m, 0f, 0u
gpg: next trustdb check due at 2029-12-03
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6
uid           [  full  ] bob <bob@example.com>
sub   cv25519 2026-12-04 [E]
      00535C4E7241D3B6CD24363A4358F372415FEC25

pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      D7B1F43F29F5902E4856E160E62481BB892F70D8
uid           [  full  ] carol <carol@example.com>
sub   cv25519 2026-12-04 [E]
      006B354D92520C5A09F2FA9AA5533363B82BFA90
```

Among the choices that follow `trust`, `4` means "trust fully" (full). When she chooses it, the trust database is recalculated, and Carol's key, which Bob signed, became `full`. Following the chain of signatures, the key was judged to be valid.

The choices for owner trust are as follows.

| Choice | Meaning |
|---|---|
| 1 | Do not know |
| 2 | Do not trust |
| 3 | Trust marginally |
| 4 | Trust fully |
| 5 | Trust ultimately. Used for your own keys |

In the default trust model of `gpg` (`pgp`), a key becomes valid if one person you trust fully has signed it, or if three people you trust marginally have signed it. These numbers appear on the `marginals needed: 3  completes needed: 1` line that is printed before the listing.

## Saving owner trust

Owner trust is stored not in the key but in the trust database (`trustdb.gpg`). When you move to another machine, write it out with `--export-ownertrust` and import it on the new machine with `--import-ownertrust`.

```console
$ gpg --export-ownertrust
# List of assigned trustvalues, created Fri Dec  4 12:47:02 2026 UTC
# (Use "gpg --import-ownertrust" to restore them)
2FD338D8F81B116C9016F77A24588DEDE66E3739:6:
0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6:5:
```

In this output, the number at the end of each line is the trust value: `6` means ultimate, and `5` means full trust (`4` in the choices above). After you edit trust by hand, or after you import a large number of keys, you can recalculate the trust database with `--check-trustdb`.

```console
$ gpg --check-trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   1  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: depth: 1  valid:   1  signed:   1  trust: 0-, 0q, 0n, 0m, 1f, 0u
gpg: depth: 2  valid:   1  signed:   0  trust: 1-, 0q, 0n, 0m, 0f, 0u
gpg: next trustdb check due at 2029-12-03
```

## `--trust-model always`: skip the checks

With `--trust-model always`, every key is regarded as valid, and you can encrypt without warnings. Because it does not examine the chain of signatures, you should use it only when you have already checked the keys yourself.
