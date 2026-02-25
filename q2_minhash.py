#!/usr/bin/env python3
import random
print("=== Q2 Min-Hashing ===")
docs = {}
for name in ["D1", "D2"]:
    with open(f"minhash/{name}.txt") as f:
        docs[name] = f.read().lower()
# [rest of code above]
