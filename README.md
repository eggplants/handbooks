# Unofficial OSS Handbooks

[![ci](https://github.com/eggplants/handbooks/actions/workflows/ci.yml/badge.svg)](https://github.com/eggplants/handbooks/actions/workflows/ci.yml)

<!-- handbooks:start -->
| Handbook | Project |
|---|---|
| [Arcane handbook](books/arcane/) | [getarcaneapp/arcane](https://github.com/getarcaneapp/arcane) |
| [ARTEX handbook](books/artex/) | [jiwoochris/artex-global](https://github.com/jiwoochris/artex-global) |
| [Asterisk handbook](books/asterisk/) | [asterisk/asterisk](https://github.com/asterisk/asterisk) |
| [CDK Terrain handbook](books/cdk-terrain/) | [open-constructs/cdk-terrain](https://github.com/open-constructs/cdk-terrain) |
| [coreutils handbook](books/coreutils/) | [coreutils/coreutils](https://github.com/coreutils/coreutils) |
| [FFmpeg handbook](books/ffmpeg/) | [ffmpeg.org](https://ffmpeg.org) |
| [gawk handbook](books/gawk/) | [savannah.gnu.org/projects/gawk](https://savannah.gnu.org/projects/gawk) |
| [ghq handbook](books/ghq/) | [x-motemen/ghq](https://github.com/x-motemen/ghq) |
| [GnuPG handbook](books/gnupg/) | [gpg/gnupg](https://github.com/gpg/gnupg) |
| [ImageMagick handbook](books/imagemagick/) | [ImageMagick/ImageMagick](https://github.com/ImageMagick/ImageMagick) |
| [Kubernetes handbook](books/kubernetes/) | [kubernetes/kubernetes](https://github.com/kubernetes/kubernetes) |
| [MikoPBX handbook](books/mikopbx/) | [mikopbx/Core](https://github.com/mikopbx/Core) |
| [mise handbook](books/mise/) | [jdx/mise](https://github.com/jdx/mise) |
| [pnpm handbook](books/pnpm/) | [pnpm/pnpm](https://github.com/pnpm/pnpm) |
| [ripgrep handbook](books/ripgrep/) | [BurntSushi/ripgrep](https://github.com/BurntSushi/ripgrep) |
| [sed handbook](books/sed/) | [GNU sed](https://www.gnu.org/software/sed/) |
| [tailscale handbook](books/tailscale/) | [tailscale/tailscale](https://github.com/tailscale/tailscale) |
| [Terraform handbook](books/terraform/) | [hashicorp/terraform](https://github.com/hashicorp/terraform) |
| [yt-dlp handbook](books/yt-dlp/) | [yt-dlp/yt-dlp](https://github.com/yt-dlp/yt-dlp) |
<!-- handbooks:end -->

## Development

```bash
mise install
mise run init

mise run serve ghq

mise run build
mise run preview
```

### Generate a new handbook

```bash
claude --model sonnet --advisor opus
```

```txt
/create-handbook-auto ripgrep / https://github.com/BurntSushi/ripgrep v14 / https://example.com/docs
```

## License

The handbooks in [`books/`](books/), their text and figures, are licensed under
[CC BY 4.0](LICENSE).

The build typesets the Japanese handbooks into PDFs with
[honkit-plugin-minitype](https://github.com/eggplants/honkit-plugin-minitype).
[minitype](https://typeset.jp), which it runs, is licensed under
[PolyForm Noncommercial 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0):
using it for a commercial purpose needs the permission of its author. That
license does not apply to the PDFs it writes.
