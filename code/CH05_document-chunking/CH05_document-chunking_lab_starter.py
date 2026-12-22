"""
RAG: The Complete 20-Chapter Field Guide
Chapter 5: Document Chunking | Lab STARTER

Complete each exercise below, then run this file and compare with the expected output.
Run:  python CH05_document-chunking_lab_starter.py
Needs: Python 3.10+ (standard library only)
"""
import re

# Rules for a board game, with headings
GUIDE = """# Setup
Place the board in the middle. Each player takes five cards.
# Turns
Roll the die and move your token. Draw a card if you land on a star.
Pass the die to the left.
# Winning
The first player to reach the castle wins."""


# ======================================================================
# Exercise 1: Fixed-size with overlap
# Write fixed chunks, which takes windows of size words and steps
# forward so that overlap words repeat, stopping once a window reaches
# the last word. Chunk ten number words with size 4 and overlap 1.
# Expected output:
#   one two three four
#   four five six seven
#   seven eight nine ten
# ======================================================================
print("--- Exercise 1 ---")
def fixed_chunks(text, size, overlap):
    # TODO: windows of `size` words; next window starts `overlap` words back;
    # stop after the window that reaches the last word
    return []

TEN = "one two three four five six seven eight nine ten"
for chunk in fixed_chunks(TEN, 4, 1):
    print(chunk)


# ======================================================================
# Exercise 2: Split on headings
# Write sections, which splits the guide on its headings and returns
# heading and body pairs, with the body's line breaks turned into
# spaces. Print each heading with its word count.
# Expected output:
#   Setup: 11 words
#   Turns: 22 words
#   Winning: 8 words
# ======================================================================
print("--- Exercise 2 ---")
def sections(text):
    # TODO: return a list of (heading, body) pairs
    return []

for heading, body in sections(GUIDE):
    print(f"{heading}: {len(body.split())} words")


# ======================================================================
# Exercise 3: Sentence-safe children
# Write children. For each section, group whole sentences into child
# chunks of at most max words, never cutting a sentence. Give each child
# an ID made of the lowercase heading, a hash sign, and a number from 1.
# Expected output:
#   setup#1: Place the board in the middle. Each player takes five cards.
#   turns#1: Roll the die and move your token.
#   turns#2: Draw a card if you land on a star.
#   turns#3: Pass the die to the left.
#   winning#1: The first player to reach the castle wins.
# ======================================================================
print("--- Exercise 3 ---")
def children(text, max_words=12):
    # TODO: split each section body into sentences and group them
    return []

for cid, chunk in children(GUIDE):
    print(f"{cid}: {chunk}")
