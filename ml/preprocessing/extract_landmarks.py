"""
MediaPipe Landmark Extraction Module for ISL
Supports both modern MediaPipe Tasks API (HolisticLandmarker) and legacy mp.solutions.holistic.
Extracts coordinated 3D hand, pose, and facial keypoints from video frames.
"""

import os
import cv2
import numpy as np
import mediapipe as mp
from ml.preprocessing.normalize import normalize_hand_landmarks, normalize_pose_landmarks

# Standard MediaPipe Hand Connections (21 landmarks)
HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),        # Thumb
    (0, 5), (5, 6), (6, 7), (7, 8),        # Index
    (0, 9), (9, 10), (10, 11), (11, 12),    # Middle
    (0, 13), (13, 14), (14, 15), (15, 16), # Ring
    (0, 17), (17, 18), (18, 19), (19, 20), # Pinky
    (5, 9), (9, 13), (13, 17)              # Palm base
]

POSE_UPPER_BODY_CONNECTIONS = [
    (11, 12), # Left Shoulder - Right Shoulder
    (11, 13), (13, 15), # Left Arm
    (12, 14), (14, 16), # Right Arm
    (11, 23), (12, 24), # Torso to Hips
    (23, 24)
]

class ISLLandmarkExtractor:
    def __init__(
        self,
        static_image_mode=False,
        model_complexity=1,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5,
        include_pose=True,
        is_selfie_camera=True,
        task_model_path="ml/models/holistic_landmarker.task"
    ):
        self.include_pose = include_pose
        self.is_selfie_camera = is_selfie_camera
        self.use_tasks_api = False
        self.holistic = None
        self.task_landmarker = None

        # Check for legacy mp.solutions.holistic vs Tasks API
        if hasattr(mp, "solutions") and hasattr(mp.solutions, "holistic"):
            # Legacy MediaPipe 0.10.x Solutions API
            self.mp_holistic = mp.solutions.holistic
            self.mp_drawing = mp.solutions.drawing_utils
            self.mp_drawing_styles = mp.solutions.drawing_styles
            self.holistic = self.mp_holistic.Holistic(
                static_image_mode=static_image_mode,
                model_complexity=model_complexity,
                min_detection_confidence=min_detection_confidence,
                min_tracking_confidence=min_tracking_confidence
            )
        else:
            # Modern MediaPipe 1.x Tasks API
            self.use_tasks_api = True
            from mediapipe.tasks.python import vision
            from mediapipe.tasks.python.core.base_options import BaseOptions

            # Ensure model asset exists
            if not os.path.exists(task_model_path):
                self._download_task_model(task_model_path)

            base_options = BaseOptions(model_asset_path=task_model_path)
            options = vision.HolisticLandmarkerOptions(
                base_options=base_options,
                running_mode=vision.RunningMode.IMAGE,
                min_hand_landmarks_confidence=min_detection_confidence,
                min_pose_detection_confidence=min_detection_confidence
            )
            self.task_landmarker = vision.HolisticLandmarker.create_from_options(options)

            hand_model_path = os.path.join(os.path.dirname(task_model_path), "hand_landmarker.task")
            if not os.path.exists(hand_model_path):
                self._download_hand_model(hand_model_path)
            if os.path.exists(hand_model_path):
                hand_bo = BaseOptions(model_asset_path=hand_model_path)
                hand_opt = vision.HandLandmarkerOptions(
                    base_options=hand_bo,
                    running_mode=vision.RunningMode.IMAGE,
                    num_hands=2,
                    min_hand_detection_confidence=0.3
                )
                self.hand_detector = vision.HandLandmarker.create_from_options(hand_opt)
            else:
                self.hand_detector = None

    def _download_task_model(self, dest_path):
        import urllib.request
        os.makedirs(os.path.dirname(dest_path), exist_ok=True)
        url = "https://storage.googleapis.com/mediapipe-models/holistic_landmarker/holistic_landmarker/float16/latest/holistic_landmarker.task"
        print(f"[INFO] Downloading MediaPipe holistic task model to {dest_path}...")
        urllib.request.urlretrieve(url, dest_path)

    def _download_hand_model(self, dest_path):
        import urllib.request
        os.makedirs(os.path.dirname(dest_path), exist_ok=True)
        url = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task"
        print(f"[INFO] Downloading MediaPipe HandLandmarker task model to {dest_path}...")
        urllib.request.urlretrieve(url, dest_path)

    def process_frame(self, frame_bgr, normalize=True):
        """
        Processes a BGR frame, runs landmark extraction, and returns
        extracted numerical landmarks and detection flags.
        """
        if self.use_tasks_api:
            return self._process_tasks_api(frame_bgr, normalize=normalize)
        else:
            return self._process_solutions_api(frame_bgr, normalize=normalize)

    def _process_tasks_api(self, frame_bgr, normalize=True):
        frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
        res = self.task_landmarker.detect(mp_image)

        # MediaPipe detects hands from a third-person camera perspective.
        # For a front-facing selfie camera, third-person right is user's physical left,
        # and third-person left is user's physical right.
        if self.is_selfie_camera:
            raw_user_lh_list = res.right_hand_landmarks if (res.right_hand_landmarks and len(res.right_hand_landmarks) > 0) else None
            raw_user_rh_list = res.left_hand_landmarks if (res.left_hand_landmarks and len(res.left_hand_landmarks) > 0) else None
        else:
            raw_user_lh_list = res.left_hand_landmarks if (res.left_hand_landmarks and len(res.left_hand_landmarks) > 0) else None
            raw_user_rh_list = res.right_hand_landmarks if (res.right_hand_landmarks and len(res.right_hand_landmarks) > 0) else None

        # User Left Hand
        if raw_user_lh_list:
            lh = np.array([[lm.x, lm.y, lm.z] for lm in raw_user_lh_list], dtype=np.float32).flatten()
            lh_detected = True
            lh_list = raw_user_lh_list
        else:
            lh = np.zeros(63, dtype=np.float32)
            lh_detected = False
            lh_list = None

        # User Right Hand
        if raw_user_rh_list:
            rh = np.array([[lm.x, lm.y, lm.z] for lm in raw_user_rh_list], dtype=np.float32).flatten()
            rh_detected = True
            rh_list = raw_user_rh_list
        else:
            rh = np.zeros(63, dtype=np.float32)
            rh_detected = False
            rh_list = None

        # Fallback to direct HandLandmarker if Holistic missed hands
        if (not lh_detected and not rh_detected) and getattr(self, "hand_detector", None) is not None:
            try:
                hand_res = self.hand_detector.detect(mp_image)
                if hand_res.hand_landmarks and len(hand_res.hand_landmarks) > 0:
                    for i, h_pts in enumerate(hand_res.hand_landmarks):
                        h_flat = np.array([[lm.x, lm.y, lm.z] for lm in h_pts], dtype=np.float32).flatten()
                        mp_name = "Right"
                        if i < len(hand_res.handedness) and len(hand_res.handedness[i]) > 0:
                            mp_name = hand_res.handedness[i][0].category_name

                        # Invert third-person camera perspective for selfie mode
                        if self.is_selfie_camera:
                            user_hand = "Left" if mp_name == "Right" else "Right"
                        else:
                            user_hand = mp_name

                        if user_hand == "Left" and not lh_detected:
                            lh = h_flat
                            lh_detected = True
                            lh_list = h_pts
                        elif not rh_detected:
                            rh = h_flat
                            rh_detected = True
                            rh_list = h_pts
            except Exception:
                pass

        # Pose (res.pose_landmarks is list of 33 NormalizedLandmarks or empty)
        pose_list = res.pose_landmarks if (res.pose_landmarks and len(res.pose_landmarks) > 0) else None
        if pose_list and self.include_pose:
            pose = np.array([[lm.x, lm.y, lm.z] for lm in pose_list], dtype=np.float32).flatten()
            pose_detected = True
        else:
            pose = np.zeros(99, dtype=np.float32)
            pose_detected = False

        # Apply spatial normalization
        if normalize:
            norm_lh = normalize_hand_landmarks(lh)
            norm_rh = normalize_hand_landmarks(rh)
            if self.include_pose:
                norm_pose = normalize_pose_landmarks(pose)
                combined = np.concatenate([norm_lh, norm_rh, norm_pose])
            else:
                combined = np.concatenate([norm_lh, norm_rh])
        else:
            if self.include_pose:
                combined = np.concatenate([lh, rh, pose])
            else:
                combined = np.concatenate([lh, rh])

        return {
            "results": res,
            "features": combined,
            "left_hand": lh,
            "right_hand": rh,
            "pose": pose,
            "left_hand_detected": lh_detected,
            "right_hand_detected": rh_detected,
            "any_hand_detected": lh_detected or rh_detected,
            "lh_raw_points": lh_list,
            "rh_raw_points": rh_list,
            "pose_raw_points": pose_list
        }

    def _process_solutions_api(self, frame_bgr, normalize=True):
        image_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        image_rgb.flags.writeable = False
        results = self.holistic.process(image_rgb)
        image_rgb.flags.writeable = True

        if results.left_hand_landmarks:
            lh = np.array([[lm.x, lm.y, lm.z] for lm in results.left_hand_landmarks.landmark], dtype=np.float32).flatten()
            lh_detected = True
            lh_list = results.left_hand_landmarks.landmark
        else:
            lh = np.zeros(63, dtype=np.float32)
            lh_detected = False
            lh_list = None

        if results.right_hand_landmarks:
            rh = np.array([[lm.x, lm.y, lm.z] for lm in results.right_hand_landmarks.landmark], dtype=np.float32).flatten()
            rh_detected = True
            rh_list = results.right_hand_landmarks.landmark
        else:
            rh = np.zeros(63, dtype=np.float32)
            rh_detected = False
            rh_list = None

        if results.pose_landmarks and self.include_pose:
            pose = np.array([[lm.x, lm.y, lm.z] for lm in results.pose_landmarks.landmark], dtype=np.float32).flatten()
            pose_detected = True
            pose_list = results.pose_landmarks.landmark
        else:
            pose = np.zeros(99, dtype=np.float32)
            pose_detected = False
            pose_list = None

        if normalize:
            norm_lh = normalize_hand_landmarks(lh)
            norm_rh = normalize_hand_landmarks(rh)
            if self.include_pose:
                norm_pose = normalize_pose_landmarks(pose)
                combined = np.concatenate([norm_lh, norm_rh, norm_pose])
            else:
                combined = np.concatenate([norm_lh, norm_rh])
        else:
            if self.include_pose:
                combined = np.concatenate([lh, rh, pose])
            else:
                combined = np.concatenate([lh, rh])

        return {
            "results": results,
            "features": combined,
            "left_hand": lh,
            "right_hand": rh,
            "pose": pose,
            "left_hand_detected": lh_detected,
            "right_hand_detected": rh_detected,
            "any_hand_detected": lh_detected or rh_detected,
            "lh_raw_points": lh_list,
            "rh_raw_points": rh_list,
            "pose_raw_points": pose_list
        }

    def draw_landmarks(self, frame_bgr, processed_dict):
        """
        Draws visual landmark skeletons onto the given BGR image frame.
        Works across both Tasks API and Solutions API using direct OpenCV primitives.
        """
        annotated = frame_bgr.copy()
        h, w, _ = annotated.shape

        def draw_hand_skeleton(pts, color_joint, color_bone):
            if not pts:
                return
            coords = [(int(lm.x * w), int(lm.y * h)) for lm in pts]
            # Draw bones
            for start_idx, end_idx in HAND_CONNECTIONS:
                if start_idx < len(coords) and end_idx < len(coords):
                    cv2.line(annotated, coords[start_idx], coords[end_idx], color_bone, 2)
            # Draw joints
            for idx, pt in enumerate(coords):
                cv2.circle(annotated, pt, 4 if idx == 0 else 3, color_joint, -1)
                cv2.circle(annotated, pt, 4 if idx == 0 else 3, (255, 255, 255), 1)

        # Draw Left Hand (Lime joints, Green bones)
        draw_hand_skeleton(processed_dict.get("lh_raw_points"), (50, 255, 50), (0, 200, 0))
        # Draw Right Hand (Sky joints, Blue bones)
        draw_hand_skeleton(processed_dict.get("rh_raw_points"), (255, 200, 50), (220, 150, 0))

        # Draw Pose Upper Body
        pose_pts = processed_dict.get("pose_raw_points")
        if pose_pts and self.include_pose:
            p_coords = [(int(lm.x * w), int(lm.y * h)) for lm in pose_pts]
            for s, e in POSE_UPPER_BODY_CONNECTIONS:
                if s < len(p_coords) and e < len(p_coords):
                    cv2.line(annotated, p_coords[s], p_coords[e], (255, 255, 0), 2)
            for idx in [11, 12, 13, 14, 15, 16]:
                if idx < len(p_coords):
                    cv2.circle(annotated, p_coords[idx], 4, (0, 255, 255), -1)

        return annotated

    def close(self):
        if self.holistic:
            self.holistic.close()
        if self.task_landmarker:
            self.task_landmarker.close()
