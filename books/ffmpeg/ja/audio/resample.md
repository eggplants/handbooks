# `-ar` / `-ac`: サンプリング周波数とチャンネル数を変える

音声認識にかける録音は「16000 Hz のモノラルで」と指定されることがある。古いカーナビは 44100 Hz の MP3 しか読まない。受け取る側の都合に合わせて、サンプリング周波数とチャンネル数を変える場面は多い。

`-ar` がサンプリング周波数、`-ac` がチャンネル数である。

```console
$ ffmpeg -v error -i audio.wav -ar 16000 -ac 1 speech.wav
$ ffprobe -v error -show_entries stream=sample_rate,channels,bit_rate -of default=nw=1 speech.wav
sample_rate=16000
channels=1
bit_rate=256000
$ ls -sh audio.wav speech.wav
1.9M audio.wav
316K speech.wav
```

サンプリング周波数が三分の一、チャンネルが半分になったので、大きさは六分の一になった。

## ステレオからモノラルにするとき

`-ac 1` は、左右のチャンネルを混ぜて一本にする。左右に同じ音が入っていれば元の音量のままで、片側だけに入っている音は半分の大きさになる。

片方のチャンネルだけを取り出したいときや、混ぜる割合を決めたいときは、`pan` フィルターを使う。次の例は左のチャンネルだけをモノラルにする。

```console
$ ffmpeg -v error -i audio.wav -af "pan=mono|c0=c0" left.wav
$ ffprobe -v error -show_entries stream=channels -of default=nw=1 left.wav
channels=1
```

`pan=mono|c0=c0` は、「出力はモノラルで、その 0 番めのチャンネルは、入力の 0 番めのチャンネル」という意味である。`c0=0.5*c0+0.5*c1` と書けば、左右を半分ずつ混ぜる。`|` はシェルが解釈する文字なので、全体を引用符で囲む。

## モノラルからステレオにするとき

`-ac 2` をモノラルの入力に指定すると、同じ音が左右に入る。[「基本的な使い方」](../basics/README.md)で `input.mp4` を作ったときの `-ac 2` がこれで、モノラルの正弦波をステレオにしていた。

## サンプルの形式を変える

1 サンプルを何ビットで記録するかは、WAV では PCM のコーデックの名前で決める。`pcm_s16le` が 16 ビット、`pcm_s24le` が 24 ビットである。

```console
$ ffmpeg -v error -i audio.wav -c:a pcm_s24le -ar 96000 hires.wav
$ ffprobe -v error -show_entries stream=codec_name,sample_rate,bits_per_raw_sample -of default=nw=1 hires.wav
codec_name=pcm_s24le
sample_rate=96000
bits_per_raw_sample=24
```

サンプリング周波数やビット数を上げても、元の録音にない情報は増えない。16 ビットの録音を 24 ビットにしても、音はよくならず、ファイルが大きくなるだけである。上げるのは、受け取る側が形式を指定しているときに限る。
