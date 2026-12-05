# Protoemu write-up

[Read the PDF](writeup/protoemu-writeup.pdf) · [LaTeX source](writeup/protoemu-writeup.tex) · [Routed layout snapshot](writeup/protoemu-layout.png)

The report follows the project from requirements and architecture trials through
RTL verification, place and route, and checks on the accepted layout. It also
explains the three fanout exceptions and what still needs board testing.

## Build the PDF

From the repository root in WSL:

```sh
docker run --rm -v "$PWD/writeup:/w" -w /w debian:bookworm-slim sh /w/build.sh
```

## Render the layout snapshot

The PDF uses the checked-in PNG. To regenerate it, use KLayout 0.30.12 with
the IHP PDK's `sg13cmos5l.lyp` and the accepted GDS from the
[EVAL-053 stream-out](design/evals/EVAL-053-capture-deadline-reset.md#accepted-layout-and-verification).
Set `GDS` and `LYP` to the two files, then run from the repository root:

```sh
printf '%s  %s\n' 6ba49bc6084eb53cb0117c9b2bebaeac49378de5aa9bddae532ed3b73419b8b1 "$GDS" | sha256sum -c
QT_QPA_PLATFORM=offscreen klayout -b -r writeup/render-layout.rb \
  -rd gds="$GDS" -rd layers="$LYP" -rd output=writeup/protoemu-layout.png
```
