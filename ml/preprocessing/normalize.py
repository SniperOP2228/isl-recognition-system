"""
Feature Normalization Module for ISL Landmarks
Provides spatial normalization (scale and translation invariance)
and temporal normalization (uniform resampling to fixed sequence length).
"""

import numpy as np

def normalize_hand_landmarks(hand_landmarks):
    """
    Normalizes 21 3D hand landmarks (shape: (21, 3) or flattened (63,)).
    Translates wrist to origin (0,0,0) and scales by maximum span
    (e.g., distance from wrist to middle MCP or bounding radius).
    If hand is not detected (all zeros), returns zeros.
    """
    pts = np.array(hand_landmarks, dtype=np.float32).reshape(-1, 3)
    
    # If hand was missing (all zeros)
    if np.all(pts == 0):
        return pts.flatten()
        
    # Wrist is landmark index 0
    wrist = pts[0, :].copy()
    translated = pts - wrist
    
    # Compute maximum distance from wrist to any joint to normalize scale
    distances = np.linalg.norm(translated, axis=1)
    max_dist = np.max(distances)
    
    if max_dist > 1e-6:
        normalized = translated / max_dist
    else:
        normalized = translated
        
    return normalized.flatten()

def normalize_pose_landmarks(pose_landmarks):
    """
    Normalizes 33 3D pose landmarks (shape: (33, 3) or flattened (99,)).
    Uses shoulder midpoint as center and shoulder width as scale factor.
    """
    pts = np.array(pose_landmarks, dtype=np.float32).reshape(-1, 3)
    if np.all(pts == 0):
        return pts.flatten()
        
    # Left shoulder = 11, Right shoulder = 12 in MediaPipe Pose
    left_shoulder = pts[11, :]
    right_shoulder = pts[12, :]
    
    shoulder_center = (left_shoulder + right_shoulder) / 2.0
    shoulder_dist = np.linalg.norm(left_shoulder - right_shoulder)
    
    translated = pts - shoulder_center
    if shoulder_dist > 1e-6:
        normalized = translated / shoulder_dist
    else:
        normalized = translated
        
    return normalized.flatten()

def sample_sequence_uniformly(frames_array, target_len=30):
    """
    Resamples a sequence of frames of shape (N, feature_dim)
    to a fixed sequence length of target_len using uniform interpolation.
    
    If N == target_len: returns as is.
    If N < target_len: pads with the last frame (or zero pads).
    If N > target_len: samples indices uniformly from [0, N-1].
    """
    n_frames = len(frames_array)
    if n_frames == 0:
        return np.zeros((target_len, frames_array.shape[1] if frames_array.ndim > 1 else 126), dtype=np.float32)
        
    if n_frames == target_len:
        return np.array(frames_array, dtype=np.float32)
        
    indices = np.linspace(0, n_frames - 1, target_len).astype(np.int32)
    return np.array([frames_array[i] for i in indices], dtype=np.float32)
