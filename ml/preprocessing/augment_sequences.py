"""
Data Augmentation for Sign Language Landmark Sequences
Generates robust spatial, temporal, static-hold, and ambidextrous variations:
1. Static Hand Pose Holds (simulating holding a sign still in front of a webcam)
2. Transition-to-Hold (hand moves into frame and holds pose)
3. Hand Ambidexterity Mirroring (Left Hand <-> Right Hand swap for one-handed signs)
4. Pose Attenuation / Dropout (forcing the network to classify by hand finger landmarks, not body pose)
5. Spatial Scaling, Translation, Gaussian Joint Jitter, and 2D Rotation
"""

import os
import glob
import numpy as np

def augment_sequence(sequence: np.ndarray, num_variations: int = 25) -> list[np.ndarray]:
    """
    Takes an input sequence of shape (T, D) (30, 225)
    and returns realistic variations including dynamic motion, static holds, and ambidextrous mirroring.
    Dimensions: 0:63 = LH, 63:126 = RH, 126:225 = Pose
    """
    T, D = sequence.shape
    variations = [sequence.copy()] # Original

    lh_active = np.any(sequence[:, :63] != 0)
    rh_active = np.any(sequence[:, 63:126] != 0)
    is_one_handed = (lh_active and not rh_active) or (rh_active and not lh_active)

    # Find the peak gesture frame (frame with highest hand landmark activation)
    hand_energies = np.linalg.norm(sequence[:, :126], axis=1)
    peak_idx = int(np.argmax(hand_energies)) if np.max(hand_energies) > 0 else 15
    peak_frame = sequence[peak_idx].copy()

    # -------------------------------------------------------------
    # 1. Static Hold Augmentations (Peak frame held over 30 frames)
    # Essential for live webcam recognition of alphabets and numbers!
    # -------------------------------------------------------------
    for _ in range(6):
        # Tile peak frame across all T frames
        static_seq = np.tile(peak_frame[np.newaxis, :], (T, 1))
        
        # Add slight joint noise to simulate subtle hand tremors while holding
        noise = np.random.normal(0, 0.012, size=(T, D)).astype(np.float32)
        # Only add noise where joints are non-zero
        mask = (static_seq != 0).astype(np.float32)
        static_seq += noise * mask

        # Slight spatial scale (+/- 8%)
        scale = np.random.uniform(0.92, 1.08)
        static_seq[:, :126] *= scale

        # Attenuate pose so model focuses on hand shape
        static_seq[:, 126:] *= np.random.uniform(0.2, 0.5)

        variations.append(static_seq.astype(np.float32))

    # -------------------------------------------------------------
    # 2. Transition-to-Hold (Hand enters frame at frames 0..5, holds till 29)
    # -------------------------------------------------------------
    for _ in range(4):
        trans_seq = np.zeros_like(sequence)
        # First 5 frames: blend from first frame to peak
        for t in range(5):
            alpha = t / 5.0
            trans_seq[t] = (1.0 - alpha) * sequence[0] + alpha * peak_frame
        # Remaining 25 frames: held static with subtle noise
        for t in range(5, T):
            trans_seq[t] = peak_frame + np.random.normal(0, 0.01, size=(D,)).astype(np.float32) * (peak_frame != 0)
        
        trans_seq[:, 126:] *= np.random.uniform(0.2, 0.6)
        variations.append(trans_seq.astype(np.float32))

    # -------------------------------------------------------------
    # 3. Dynamic Motion Augmentations with Pose Dropout
    # -------------------------------------------------------------
    for _ in range(8):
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

        # Pose dropout / attenuation: random reduction of pose reliance
        if np.random.rand() > 0.4:
            aug[:, 126:] *= np.random.uniform(0.1, 0.4) # Attenuate
        else:
            aug[:, 126:] = 0.0 # Full pose dropout!

        variations.append(aug.astype(np.float32))

    # -------------------------------------------------------------
    # 4. Ambidextrous Mirroring (for one-handed signs like numbers)
    # If signed with right hand, creates left-hand signed mirror copy!
    # -------------------------------------------------------------
    if is_one_handed:
        for _ in range(5):
            mirrored = sequence.copy()
            # Swap LH (0:63) and RH (63:126)
            temp_lh = mirrored[:, :63].copy()
            mirrored[:, :63] = mirrored[:, 63:126].copy()
            mirrored[:, 63:126] = temp_lh
            
            # Invert X coordinates for the mirrored hand (joints are (x, y, z))
            for j in range(0, 126, 3):
                mirrored[:, j] = -mirrored[:, j]

            # Also tile or add jitter
            noise = np.random.normal(0, 0.01, size=(T, D)).astype(np.float32)
            mirrored += noise * (mirrored != 0)
            mirrored[:, 126:] *= np.random.uniform(0.2, 0.5)

            variations.append(mirrored.astype(np.float32))

    return variations

def augment_dataset(processed_dir="ml/dataset/processed"):
    """
    Scans all .npy sequence files in processed_dir, removes old aug files,
    and generates new balanced, pose-attenuated, static-hold, and ambidextrous variants.
    """
    classes = sorted([d for d in os.listdir(processed_dir) if os.path.isdir(os.path.join(processed_dir, d))])
    print(f"[INFO] Augmenting sequences for {len(classes)} classes in {processed_dir}...")

    total_created = 0
    for c in classes:
        c_dir = os.path.join(processed_dir, c)
        
        # Remove existing aug files to regenerate fresh balanced dataset
        existing_augs = glob.glob(os.path.join(c_dir, "*_aug*.npy"))
        for f in existing_augs:
            try:
                os.remove(f)
            except OSError:
                pass

        base_files = glob.glob(os.path.join(c_dir, "*.npy"))
        if not base_files:
            continue

        for fpath in base_files:
            base_name = os.path.splitext(os.path.basename(fpath))[0]
            seq = np.load(fpath)
            
            aug_list = augment_sequence(seq)
            for i, aug_seq in enumerate(aug_list[1:], 1):
                out_path = os.path.join(c_dir, f"{base_name}_aug{i:02d}.npy")
                np.save(out_path, aug_seq)
                total_created += 1

    print(f"[PASS] Successfully generated {total_created} robust augmented sequence variations across {len(classes)} classes.")

if __name__ == "__main__":
    augment_dataset()
