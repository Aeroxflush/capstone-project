import numpy as np
import pandas as pd

# === 1. Baca Dataset ===
df = pd.read_csv("bsod_dataset.csv", sep=";")
gejala_cols = [c for c in df.columns if c.startswith("Gejala_")]

# === 2. BAM Training ===
# Input patterns (bipolar)
X = np.where(df[gejala_cols].values == 0, -1, 1)

# Output patterns (bipolar)  
labels = sorted(df["Kode_Penyebab"].unique())
output_patterns = {}
for i, label in enumerate(labels):
    pattern = np.full(len(labels), -1)
    pattern[i] = 1
    output_patterns[label] = pattern

Y = np.array([output_patterns[kode] for kode in df["Kode_Penyebab"]])

# Weight matrix
W = np.zeros((X.shape[1], Y.shape[1]))
for i in range(len(X)):
    W += np.outer(X[i], Y[i])

# === 3. BAM Recall Function ===
def bam_diagnose(gejala_input):
    # Convert to bipolar
    x = np.where(np.array(gejala_input) == 0, -1, 1)
    
    # BAM recall
    y = np.where(np.dot(x, W) >= 0, 1, -1)
    
    # Find best match
    best_match = None
    best_score = -1
    for label, pattern in output_patterns.items():
        score = np.sum(y == pattern)
        if score > best_score:
            best_match, best_score = label, score
    
    return best_match, (best_score / len(pattern)) * 100

# === 4. Simple Test ===
print("=== BAM BSOD DIAGNOSIS ===")
print(f"Trained on {len(df)} samples")
print(f"Input features: {len(gejala_cols)}")
print(f"Output classes: {len(labels)}")

# Test dengan data training
print("\n=== Validation ===")
correct = 0
for i, row in df.iterrows():
    gejala = row[gejala_cols].values.tolist()
    expected = row['Kode_Penyebab']
    predicted, confidence = bam_diagnose(gejala)
    
    status = "✓" if predicted == expected else "✗"
    if predicted == expected:
        correct += 1
    
    print(f"{status} {row['Stop_Code']:30} -> {predicted} ({confidence:.0f}%)")

print(f"\nAccuracy: {correct/len(df)*100:.1f}%")

# === 5. Functions for Flask ===
def diagnose_bsod_code(bsod_code):
    result = df[df['Stop_Code'] == bsod_code]
    if len(result) > 0:
        gejala = result[gejala_cols].values[0].tolist()
        predicted, confidence = bam_diagnose(gejala)
        
        # Get details
        detail = df[df['Kode_Penyebab'] == predicted].iloc[0]
        return {
            'kode_penyebab': predicted,
            'penyebab': detail['Penyebab'],
            'tingkat_keparahan': detail['Tingkat_Keparahan'],
            'deskripsi': detail['Deskripsi'],
            'solusi': detail['Solusi'],
            'confidence': confidence
        }
    return {
        'kode_penyebab': 'NOT_FOUND',
        'penyebab': 'Kode tidak dikenali',
        'tingkat_keparahan': 'Unknown',
        'deskripsi': 'Kode BSOD tidak ditemukan',
        'solusi': 'Cek kembali kode error',
        'confidence': 0
    }

def diagnose_gejala(gejala_list):
    predicted, confidence = bam_diagnose(gejala_list)
    detail = df[df['Kode_Penyebab'] == predicted].iloc[0]
    return {
        'kode_penyebab': predicted,
        'penyebab': detail['Penyebab'],
        'tingkat_keparahan': detail['Tingkat_Keparahan'],
        'deskripsi': detail['Deskripsi'],
        'solusi': detail['Solusi'],
        'confidence': confidence
    }

print("\n=== Ready for Flask ===")
print("Use: diagnose_bsod_code('MEMORY_MANAGEMENT')")
print("Use: diagnose_gejala([1, 0, 0, 0, 0, 0, 0])")