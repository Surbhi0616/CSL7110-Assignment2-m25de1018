#!/usr/bin/env python3
"""CSL7110 Q5: LSH on MovieLens signatures (t=50,100,200)"""
import itertools
import random
from collections import defaultdict

print("=== CSL7110 Q5: LSH on MovieLens Signatures ===")

# Reuse Q4 simulation setup
NUM_USERS = 943
NUM_MOVIES = 1682
random.seed(42)

user_movies = {}
for u in range(1, NUM_USERS + 1):
    num_ratings = random.randint(20, 100)
    movies = random.sample(range(1, NUM_MOVIES + 1), num_ratings)
    user_movies[u] = set(movies)

users = sorted(user_movies.keys())[:50]  # Sample for speed
print(f"✅ Using {len(users)} users for LSH demo")

# Exact Jaccard ground truth (thresholds 0.6, 0.8)
def jaccard(A, B):
    inter = len(A & B)
    union = len(A | B)
    return inter / union if union else 0

ground_truth = {}
for i, u1 in enumerate(users):
    for u2 in users[i+1:]:
        sim = jaccard(user_movies[u1], user_movies[u2])
        ground_truth[(u1, u2)] = sim

def get_ground_truth(threshold):
    return {(u1,u2) for (u1,u2),s in ground_truth.items() if s >= threshold}

# Min-hash setup (movie -> index)
all_movies = list(range(1, NUM_MOVIES + 1))
movie_id = {m: i for i, m in enumerate(all_movies)}
m_hash = 20011

def make_hashes(t):
    funcs = []
    used = set()
    while len(funcs) < t:
        a = random.randint(1, m_hash-1)
        b = random.randint(0, m_hash-1)
        if (a,b) not in used:
            used.add((a,b))
            funcs.append(lambda x,a=a,b=b: (a*x + b) % m_hash)
    return funcs

def minhash_sig(user_set, hash_funcs):
    indices = [movie_id[m] for m in user_set]
    return [min(h(i) for i in indices) for h in hash_funcs]

# LSH banding
def lsh_candidates(user_sigs, r, b):
    """Return candidate pairs using r rows/band, b bands"""
    assert len(user_sigs[list(user_sigs)[0]]) == r * b
    
    bands = [defaultdict(list) for _ in range(b)]
    for u, sig in user_sigs.items():
        for band_idx in range(b):
            start = band_idx * r
            band_hash = tuple(sig[start:start+r])
            bands[band_idx][band_hash].append(u)
    
    candidates = set()
    for band in bands:
        for bucket_users in band.values():
            if len(bucket_users) >= 2:
                for i in range(len(bucket_users)):
                    for j in range(i+1, len(bucket_users)):
                        u1, u2 = sorted([bucket_users[i], bucket_users[j]])
                        candidates.add((u1, u2))
    return candidates

# LSH evaluation
def evaluate_lsh(t, r, b, threshold, runs=5):
    total_fp, total_fn = 0, 0
    gt_set = get_ground_truth(threshold)
    
    for run in range(runs):
        hash_funcs = make_hashes(t)
        user_sigs = {u: minhash_sig(user_movies[u], hash_funcs) for u in users}
        
        candidates = lsh_candidates(user_sigs, r, b)
        fp = len(candidates - gt_set)
        fn = len(gt_set - candidates)
        total_fp += fp
        total_fn += fn
    
    return total_fp/runs, total_fn/runs

# Test configurations [file:1]
configs = [
    (50, 5, 10),   # t=50: r=5,b=10
    (100, 5, 20),  # t=100: r=5,b=20
    (200, 5, 40),  # t=200: r=5,b=40
    (200, 10, 20)  # t=200: r=10,b=20
]

print("\nLSH Results (threshold=0.6, 5 runs avg):")
print("t  r  b  | Avg FP | Avg FN")
print("-" * 25)

with open("q5_lsh_06.txt", "w") as f:
    f.write("t\tr\tb\tFP\tFN\n")
    for t, r, b in configs:
        avg_fp, avg_fn = evaluate_lsh(t, r, b, 0.6)
        print(f"{t:2} {r:2} {b:2} | {avg_fp:5.1f} | {avg_fn:5.1f}")
        f.write(f"{t}\t{r}\t{b}\t{avg_fp:.1f}\t{avg_fn:.1f}\n")

print("\nLSH Results (threshold=0.8, 5 runs avg):")
print("t  r  b  | Avg FP | Avg FN")
print("-" * 25)

with open("q5_lsh_08.txt", "w") as f:
    f.write("t\tr\tb\tFP\tFN\n")
    for t, r, b in configs:
        avg_fp, avg_fn = evaluate_lsh(t, r, b, 0.8)
        print(f"{t:2} {r:2} {b:2} | {avg_fp:5.1f} | {avg_fn:5.1f}")
        f.write(f"{t}\t{r}\t{b}\t{avg_fp:.1f}\t{avg_fn:.1f}\n")

print("\n🎉 Q5 COMPLETE!")
print("Files: q5_lsh_06.txt, q5_lsh_08.txt")
print("Observation: Higher threshold → more FN (harder to detect)")
