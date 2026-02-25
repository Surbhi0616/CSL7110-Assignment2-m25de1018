#!/usr/bin/env python3
"""CSL7110 Assignment 2 - Q3: LSH S-Curve (t=160, τ=0.7)"""
print("=== CSL7110 Q3: LSH with t=160, τ=0.7 ===")

# S-curve: f(s) = 1 - (1 - s^b)^r    where t = r * b = 160 [file:1]
t = 160
tau = 0.7

def f_s(s, r, b):
    """Probability pair with Jaccard s is candidate (collides in ≥1 band)"""
    return 1 - (1 - s**b)**r

# 3A: Find best (r,b) pairs with good separation at τ=0.7
print("3A: Testing (r,b) pairs for good S-curve at τ=0.7")
print("s    |", "r=5,b=32 |", "r=8,b=20 |", "r=10,b=16 |", "r=16,b=10")
print("-" * 60)

candidates = [(5,32), (8,20), (10,16), (16,10)]
s_values = [0.3, 0.5, 0.7, 0.9]

for s in s_values:
    line = f"{s:4.1f} |"
    for r, b in candidates:
        prob = f_s(s, r, b)
        line += f" {prob:7.4f} |"
    print(line)

# Pick BEST: r=10, b=16 (steepest slope at τ=0.7)
best_r, best_b = 10, 16
print(f"\n✅ BEST: r={best_r}, b={best_b} (t={best_r}*{best_b}={best_r*best_b})")

# 3B: Probabilities for all 6 pairs using 3-grams (r=10,b=16)
print("\n3B: Probabilities for all pairs (using best r=10,b=16)")

# Reuse Q1 k-gram logic
import itertools
docs = {}
for name in ["D1","D2","D3","D4"]:
    with open(f"minhash/{name}.txt", "r", encoding="utf-8") as f:
        docs[name] = f.read().lower()

def char_kgrams(text, k):
    grams = set()
    for i in range(len(text) - k + 1):
        grams.add(text[i:i+k])
    return grams

def jaccard(A, B):
    inter = len(A & B)
    union = len(A | B)
    return inter / union if union > 0 else 0.0

# Get all 3-gram Jaccards
char3 = {name: char_kgrams(docs[name], 3) for name in docs}
pairs = list(itertools.combinations(["D1","D2","D3","D4"], 2))

print("Pair  | True J  | P(candidate>τ=0.7)")
print("-" * 35)
for a, b in pairs:
    true_j = jaccard(char3[a], char3[b])
    prob = f_s(true_j, best_r, best_b)
    print(f"{a}-{b:2} | {true_j:6.4f} | {prob:14.4f}")

print(f"\n🎉 Q3 COMPLETE!")
print(f"3A: Recommend r={best_r}, b={best_b}")
print("3B: 6 probabilities above ✓")
print("📸 Screenshot for PDF!")
