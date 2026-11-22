"""
Data Augmentation for Sign Language Landmark Sequences
Generates robust spatial, temporal, static-hold, and ambidextrous variations:
1. Static Hand Pose Holds (simulating holding a sign still in front of a webcam)
2. Transition-to-Hold (hand moves into frame and holds pose)
3. Hand Ambidexterity Mirroring (Left Hand <-> Right Hand swap for one-handed signs)
4. Pose Attenuation / Dropout (forcing the network to classify by hand finger landmarks, not body pose)
5. Spatial Scaling, Translation, Gaussian Joint Jitter, and 2D Rotation
Ensures balanced class distribution across all 54 classes (~45 sequences per class).
"""

import os
import glob
import numpy as np

def generate_static_hold_variation(sequence: np.ndarray) -> np.ndarray:
    """Creates a static hold sequence from the peak frame with subtle jitter."""
    T, D = sequence.shape
    hand_energies = np.linalg.norm(sequence[:, :126], axis=1)
    peak_idx = int(np.argmax(hand_energies)) if np.max(hand_energies) > 0 else 0
    peak_frame = sequence[peak_idx].copy()

    static_seq = np.tile(peak_frame[np.newaxis, :], (T, 1))
    noise = np.random.normal(0, 0.012, size=(T, D)).astype(np.float32)
    mask = (static_seq != 0).astype(np.float32)
    static_seq += noise * mask

    scale = np.random.uniform(0.92, 1.08)
    static_seq[:, :126] *= scale
    static_seq[:, 126:] *= np.random.uniform(0.2, 0.5)
    return static_seq.astype(np.float32)

def generate_dynamic_variation(sequence: np.ndarray) -> np.ndarray:
    """Creates a dynamic motion sequence with temporal warping, rotation and jitter."""
    T, D = sequence.shape
    aug = sequence.copy()

    # Temporal speed warping (resample slightly faster/slower)
    speed_factor = np.random.uniform(0.85, 1.15)
    new_len = max(15, int(T * speed_factor))
    indices = np.linspace(0, T - 1, new_len).astype(np.int32)
    resampled = aug[indices]
    resampled_indices = np.linspace(0, new_len - 1, T).astype(np.int32)
    aug = resampled[resampled_indices]

    # Spatial scaling
    scale = np.random.uniform(0.90, 1.10)
    aug[:, :126] *= scale

    # Gaussian joint jitter
    noise = np.random.normal(0, 0.01, size=(T, D)).astype(np.float32)
    aug += noise * (aug != 0)

    # 2D In-plane slight rotation (+/- 8 degrees)
    angle = np.radians(np.random.uniform(-8.0, 8.0))
    cos_a, sin_a = np.cos(angle), np.sin(angle)
    for j in range(0, D, 3):
        if j + 1 < D:
            x = aug[:, j]
            y = aug[:, j + 1]
            aug[:, j] = x * cos_a - y * sin_a
            aug[:, j + 1] = x * sin_a + y * cos_a

    # Pose dropout / attenuation
    if np.random.rand() > 0.4:
        aug[:, 126:] *= np.random.uniform(0.1, 0.4)
    else:
        aug[:, 126:] = 0.0

    return aug.astype(np.float32)

def generate_mirrored_variation(sequence: np.ndarray) -> np.ndarray:
    """Mirrors a one-handed sequence (swaps LH and RH, inverts X coordinates)."""
    T, D = sequence.shape
    mirrored = sequence.copy()

    # Swap LH (0:63) and RH (63:126)
    temp_lh = mirrored[:, :63].copy()
    mirrored[:, :63] = mirrored[:, 63:126].copy()
    mirrored[:, 63:126] = temp_lh

    # Invert X coordinates for the hand joints (x is at index 0, 3, 6, ...)
    for j in range(0, 126, 3):
        mirrored[:, j] = -mirrored[:, j]

    noise = np.random.normal(0, 0.01, size=(T, D)).astype(np.float32)
    mirrored += noise * (mirrored != 0)
    mirrored[:, 126:] *= np.random.uniform(0.2, 0.5)
    return mirrored.astype(np.float32)

def augment_sequence(sequence: np.ndarray, num_variations: int = 25) -> list[np.ndarray]:
    """
    Generates num_variations realistic variations of an input sequence (30, 225).
    """
    variations = [sequence.copy()]
    lh_active = np.any(sequence[:, :63] != 0)
    rh_active = np.any(sequence[:, 63:126] != 0)
    is_one_handed = (lh_active and not rh_active) or (rh_active and not lh_active)

    while len(variations) <= num_variations:
        rand_val = np.random.rand()
        if rand_val < 0.35:
            variations.append(generate_static_hold_variation(sequence))
        elif rand_val < 0.70 or not is_one_handed:
            variations.append(generate_dynamic_variation(sequence))
        else:
            variations.append(generate_mirrored_variation(sequence))

    return variations[:num_variations + 1]

def augment_dataset(processed_dir="ml/dataset/processed", target_per_class: int = 45):
    """
    Scans all .npy sequence files in processed_dir, purges old aug files,
    and generates balanced variants to achieve ~target_per_class sequences per class.
    """
    classes = sorted([d for d in os.listdir(processed_dir) if os.path.isdir(os.path.join(processed_dir, d))])
    print(f"[INFO] Augmenting sequences for {len(classes)} classes to ~{target_per_class} samples each...")

    total_created = 0
    total_total = 0

    for c in classes:
        c_dir = os.path.join(processed_dir, c)

        # Remove existing aug files to ensure fresh, clean generation
        existing_augs = glob.glob(os.path.join(c_dir, "*_aug*.npy"))
        for f in existing_augs:
            try:
                os.remove(f)
            except OSError:
                pass

        base_files = sorted(glob.glob(os.path.join(c_dir, "*.npy")))
        if not base_files:
            continue

        num_base = len(base_files)
        needed = max(0, target_per_class - num_base)

        if needed == 0:
            # Already has sufficient base files; add 5 slight hold variations for extra stability
            needed = 5

        # Distribute needed variations across base files
        augs_per_base = max(1, needed // num_base)
        created_for_class = 0

        for fpath in base_files:
            if created_for_class >= needed:
                break
            base_name = os.path.splitext(os.path.basename(fpath))[0]
            seq = np.load(fpath)

            count_for_this = min(augs_per_base, needed - created_for_class)
            aug_list = augment_sequence(seq, num_variations=count_for_this)
            for i, aug_seq in enumerate(aug_list[1:], 1):
                out_path = os.path.join(c_dir, f"{base_name}_aug{i:02d}.npy")
                np.save(out_path, aug_seq)
                created_for_class += 1
                total_created += 1

        total_files = len(glob.glob(os.path.join(c_dir, "*.npy")))
        total_total += total_files

    print(f"[PASS] Successfully generated {total_created} balanced augmented sequence variations.")
    print(f"[INFO] Total dataset size across all {len(classes)} classes: {total_total} sequences.")

if __name__ == "__main__":
    augment_dataset()
