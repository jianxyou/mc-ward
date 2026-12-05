#!/bin/bash
cd "$(dirname "$0")"
export PATH=$HOME/Library/TinyTeX/bin/universal-darwin:$PATH
export TEXINPUTS=./style//:
export BSTINPUTS=./style//:
pdflatex -interaction=nonstopmode main_acl.tex > /dev/null 2>&1
bibtex main_acl > /dev/null 2>&1
pdflatex -interaction=nonstopmode main_acl.tex > /dev/null 2>&1
pdflatex -interaction=nonstopmode main_acl.tex | grep -E "Output written|Error"
