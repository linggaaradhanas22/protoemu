# Write-up

The write-up is a LaTeX document, not a Markdown file:

- Source: [`writeup/protoemu-writeup.tex`](writeup/protoemu-writeup.tex)
- Built PDF: [`writeup/protoemu-writeup.pdf`](writeup/protoemu-writeup.pdf)

Build it with:

```sh
docker run --rm -v "$PWD/writeup:/w" -w /w texlive/texlive:latest \
  latexmk -pdf -interaction=nonstopmode protoemu-writeup.tex
```

The document covers the problem, the architecture, the timed-I/O model, the
instruction set, the design process, the final silicon figures, the two hard
parts of the physical work, the use of AI tools, and what is not proven yet. It
includes two diagrams: the block diagram and the timed-I/O time line.

This file exists because the trace checker requires `WRITEUP.md` at the
repository root for gate G7. The content lives in the LaTeX source.
