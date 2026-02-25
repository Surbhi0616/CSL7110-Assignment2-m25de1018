#!/usr/bin/env python3
"""CSL7110 Assignment 2 - Question 1: k-Grams + Jaccard"""
import itertools
from collections import defaultdict

print("=== CSL7110 Q1: k-Grams & Jaccard Similarity ===")

# Step 1: Read documents
docs = {}
doc_lengths = {}
try:
    for name in ["D1", "D2", "D3", "D4"]:
        with open(f"minhash/{name}.txt", "r", encoding="utf-8") as f:
            text = f.read().lower()
            docs[name] = text
            doc_lengths[name] = len(text)
    print("✅ Found all 4 documents!")
    print("Document lengths:", doc_lengths)
except FileNotFoundError as e:
    print("❌ ERROR: Put D1.txt D2.txt D3.txt D4.txt in minhash/ folder first")
    print("Download from course materials!")
    exit(1)

# Step 2: k-gram functions
def char_kgrams(text, k):
    """Character k-grams (including spaces)"""
    grams = set()
    for i in range(len(text) - k + 1):
        grams.add(text[i:i+k])
    return grams

def word2grams(text):
    """Word 2-grams"""
    words = text.split()
    grams = set()
    for i in range(len(words) - 1):
        grams.add(f"{words[i]} {words[i+1]}")
    return grams

def jaccard(A, B):
    """Jaccard similarity |A∩B|/|A∪B|"""
    inter = len(A & B)
    union = len(A | B)
    return inter / union if union > 0 else 0.0

# Step 3: Generate all k-grams
print("\n🔨 Generating k-grams...")
char2 = {name: char_kgrams(docs[name], 2) for name in docs}
char3 = {name: char_kgrams(docs[name], 3) for name in docs}
word2 = {name: word2grams(docs[name]) for name in docs}

print("✅ char2:", {n: len(s) for n,s in char2.items()})
print("✅ char3:", {n: len(s) for n,s in char3.items()})
print("✅ word2:", {n: len(s) for n,s in word2.items()})

# Step 4: All pairs
pairs = list(itertools.combinations(["D1","D2","D3","D4"], 2))
print(f"\n📊 Computing {len(pairs)} pairs × 3 k-gram types = 18 values")

# Step 5: Jaccard tables
def print_table(name, kgrams):
    print(f"\n{name} Jaccard Similarity:")
    print("Pair     | Jaccard")
    print("-" * 20)
    for a,b in pairs:
        j = jaccard(kgrams[a], kgrams[b])
        print(f"{a}-{b:2} | {j:.4f}")

print_table("Char-2", char2)
print_table("Char-3", char3)
print_table("Word-2", word2)

print("\n🎉 Q1 COMPLETE! Copy these 18 numbers to your PDF!")
print("Take screenshot of this output!")
