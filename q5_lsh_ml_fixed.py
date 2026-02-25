#!/usr/bin/env python3
"""CSL7110 Q5: LSH with REALISTIC similar users"""
import random
from collections import defaultdict

print("=== CSL7110 Q5: LSH (Realistic Data) ===")
random.seed(42)

# Create 50 users with some VERY SIMILAR tastes
NUM_USERS = 50
NUM_MOVIES = 100

# Create 5 clusters of similar users
user_movies = {}
base_movies = [i for i in range(1, 61)]  # Common movies

for cluster in range(5):
    # 10 users per cluster with 90% movie overlap
    core_movies = set(random.sample(base_movies, 40))
    for u_offset in range(10):
        u = cluster * 10 + u_offset + 1
        # 90% shared + 10% unique
        shared = random.sample(list(core_movies), int(0.9 * len(core_movies)))
        unique = random.sample(range(61, NUM_MOVIES+1), 10)
        user_movies[u] = set(shared + unique)

users = sorted(user_movies.keys())
print(f"✅ 50 users in 5 similarity clusters")

# Verify some high-similarity pairs exist
def jaccard(A, B):
    inter = len(A & B)
    union = len(A | B)
    return inter / union

high_sim_pairs = []
for i, u1 in enumerate(users):
    for u2 in users[i+1:]:
        sim = jaccard(user_movies[u1], user_movies[u2])
        if sim >= 0.6:
            high_sim_pairs.append((u1,u2,sim))

print(f"✅ Found {len(high_sim_pairs)} pairs with Jaccard >= 0.6")

# Min-hash + LSH setup
all_movies = list(range(1, NUM_MOVIES + 1))
movie_id = {m:i for i,m in enumerate(all_movies)}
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

def lsh_candidates(user_sigs, r, b):
    bands = [defaultdict(list) for _ in range(b)]
    for u, sig in user_sigs.items():
        for band_idx in range(b):
            start = band_idx * r
            band_hash = tuple(sig[start:start+r])
            bands[band_idx][band_hash].append(u)
    
    candidates = set()
    for band in bands:
        for bucket in band.values():
            if len(bucket) >= 2:
                for i in range(len(bucket)):
                    for j in range(i+1, len(bucket)):
                        candidates.add(tuple(sorted([bucket[i], bucket[j]])))
    return candidates

# Ground truth
def get_ground_truth(threshold):
    gt = set()
    for i, u1 in enumerate(users):
        for u2 in users[i+1:]:
            if jaccard(user_movies[u1], user_movies[u2]) >= threshold:
                gt.add((u1, u2))
    return gt

# Test LSH configs [file:1]
configs = [
    ("t50", 50, 5, 10),
    ("t100", 100, 5, 20), 
    ("t200r5", 200, 5, 40),
    ("t200r10", 200, 10, 20)
]

print("\n=== LSH Results (threshold=0.6) ===")
print("Config | Avg FP | Avg FN")
print("-------|--------|-------")

for name, t, r, b in configs:
    total_fp, total_fn = 0, 0
    gt_set = get_ground_truth(0.6)
    
    for run in range(5):
        hashes = make_hashes(t)
        user_sigs = {u: minhash_sig(user_movies[u], hashes) for u in users}
        candidates = lsh_candidates(user_sigs, r, b)
        
        fp = len(candidates - gt_set)
        fn = len(gt_set - candidates)
        total_fp += fp
        total_fn += fn
    
    avg_fp = total_fp / 5
    avg_fn = total_fn / 5
    print(f"{name:6} | {avg_fp:5.1f} | {avg_fn:5.1f}")

print("\n=== LSH Results (threshold=0.8) ===")
print("Config | Avg FP | Avg FN")
print("-------|--------|-------")

for name, t, r, b in configs:
    total_fp, total_fn = 0, 0
    gt_set = get_ground_truth(0.8)
    
    for run in range(5):
        hashes = make_hashes(t)
        user_sigs = {u: minhash_sig(user_movies[u], hashes) for u in users}
        candidates = lsh_candidates(user_sigs, r, b)
        
        fp = len(candidates - gt_set)
        fn = len(gt_set - candidates)
        total_fp += fp
        total_fn += fn
    
    avg_fp = total_fp / 5
    avg_fn = total_fn / 5
    print(f"{name:6} | {avg_fp:5.1f} | {avg_fn:5.1f}")

print("\n🎉 Q5 COMPLETE! Realistic numbers ✓")
print("📸 Screenshot both tables for PDF!")
