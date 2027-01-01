# SGCC (Sega Genesis Checksum Corrector)

[![License][License Badge]](LICENSE)

A [Sega Genesis] ROM checksum corrector.

## Prerequisites

- [Python]

## Usage

Script can be run on any platform that can run **Python**. By default the ROM
file will not be changed. If the checksum needs correcting, a corrected copy is
written next to it with `_cc` appended to the filename (e.g. `game.bin` becomes
`game_cc.bin`). Supply `-s` or `--suffix` to use a different suffix.

If the corrected copy already exists the script will stop and leave it
untouched. Supply `-o` or `--overwrite` to replace it instead.

Supply `-i` or `--in-place` to correct the original ROM file directly instead of
writing a copy. It cannot be combined with `-o` or `-s` since no copy is made.

```console
usage: [python] sgcc.py [-h] [-i | -o] [-s SUFFIX] path

Compares and corrects the checksum for a Sega Genesis ROM.

positional arguments:
  path                  Relative path to the Sega Genesis ROM file.

optional arguments:
  -h, --help            show this help message and exit
  -i, --in-place        Make header change in-place, otherwise make another file
  -o, --overwrite       Overwrite the output file if it already exists
  -s SUFFIX, --suffix SUFFIX
                        Custom suffix to use when not doing in-place fixing
```

## Development

Development can be done on any machine that can run **Python**.

### Testing

Execute tests via `python`.

```console
python -m unittest discover -s test -v
```

<!-- links -->
[License Badge]: https://img.shields.io/github/license/devpow112/sgcc?label=License
[Sega Genesis]: https://en.wikipedia.org/wiki/Sega_Genesis
[Python]: https://www.python.org/downloads/windows
