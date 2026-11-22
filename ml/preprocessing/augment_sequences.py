"""
Data Augmentation for Sign Language Landmark Sequences
Generates realistic spatial and temporal variations to improve model generalization:
1. Spatial Scaling (varying distance from camera)
2. Spatial Jitter (sensor/landmark noise)
3. 2D In-plane Rotation (slight head/hand tilt)
4. Temporal Time-Warping (faster or slower signing speed)
5. Spatial Translation (off-center signing)
"""

import os
import glob
import numpy as np

def augment_sequence(sequence: np.ndarray, num_variations: int = 15) -> list[np.ndarray]:
    """
    Takes an input sequence of shape (T, D) (e.g. 30, 225)
    and returns a list of augmented sequences.
    """
    T, D = sequence.shape
    variations = [sequence.copy()] # Original

    for _ in range(num_variations):
        aug = sequence.copy()

        # 1. Temporal speed variation (resample slightly faster/slower)
        speed_factor = np.random.uniform(0.85, 1.15)
        new_len = max(15, int(T * speed_factor))
        indices = np.linspace(0, T - 1, new_len).astype(np.int32)
        resampled = aug[indices]
        # Interpolate back to fixed T=30
        resampled_indices = np.linspace(0, new_len - 1, T).astype(np.int32)
        aug = resampled[resampled_indices]

        # 2. Spatial scaling (scale by 0.92 to 1.08)
        scale = np.random.uniform(0.92, 1.08)
        aug = aug * scale

        # 3. Spatial translation (jitter position by +/- 0.02)
        translation = np.random.normal(0, 0.015, size=(1, D)).astype(np.float32)
        aug = aug + translation

        # 4. Gaussian joint jitter
        noise = np.random.normal(0, 0.008, size=(T, D)).astype(np.float32)
        aug = aug + noise

        # 5. In-plane slight rotation (+/- 5 degrees)
        angle = np.radians(np.random.uniform(-5.0, 5.0))
        cos_a, sin_a = np.cos(angle), np.sin(angle)
        # Apply to (x, y) pairs in features
        for j in range(0, D, 3):
            if j + 1 < D:
                x = aug[:, j]
                y = aug[:, j + 1]
                aug[:, j] = x * cos_a - y * sin_a
                aug[:, j + 1] = x * sin_a + y * cos_a

        variations.append(aug.astype(np.float32))

    return variations

def augment_dataset(processed_dir="ml/dataset/processed", variations_per_sample=20):
    """
    Scans all .npy sequence files in processed_dir and creates augmented variants.
    """
    classes = [d for d in os.listdir(processed_dir) if os.path.isdir(os.path.join(processed_dir, d))]
    print(f"[INFO] Augmenting sequences for {len(classes)} classes in {processed_dir}...")
    
    total_created = 0
    for c in classes:
        c_dir = os.path.join(processed_dir, c)
        original_files = [f for f in glob.glob(os.path.join(c_dir, "*.npy")) if "_aug" not in os.path.basename(f)]
        
        for fpath in original_files:
            base = os.path.splitext(os.path.basename(fpath))[0]
            seq = np.load(fpath)
            
            aug_list = augment_sequence(seq, num_variations=variations_per_sample)
            # Save variations
            for i, aug_seq in enumerate(aug_list[1:], 1): # skip original
                out_path = os.path.join(c_dir, f"{base}_aug{i:02d}.npy")
                np.save(out_path, aug_seq)
                total_created += 1

    print(f"[PASS] Successfully generated {total_created} augmented sequence variations.")

if __name__ == "__main__":
    augment_dataset()
