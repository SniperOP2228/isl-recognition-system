"""
Export High-Resolution Sign Reference Images and Master ISL Charts
Extracts clear, centered gesture frames from authentic ISL dataset videos for:
- All 26 Alphabets (A to Z) - Two-Handed ISL
- All 11 Numbers (0 to 10) - Single-Handed ISL
- Popular Vocabulary Words (HELLO, THANK_YOU, etc.)
Generates:
1. Individual high-quality images in frontend/public/signs/
2. Master ISL Alphabet Reference Chart (isl_alphabet_chart.jpg)
3. Master ISL Numbers Reference Chart (isl_numbers_chart.jpg)
"""

import os
import sys
import glob
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))
from ml.preprocessing.extract_landmarks import ISLLandmarkExtractor

OUTPUT_DIR = "frontend/public/signs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

RAW_DIR = "ml/dataset/raw"

LETTER_MAP = {
    "A": ("7SzLUH_gHXM_seg001", 24, 37, "Thumb touched by right index"),
    "B": ("7ZroQQqvpC4_seg001", 57, 66, "Two circles touching (eyeglasses)"),
    "C": ("PyFE3-xF-xM_seg002", 64, 72, "Curved C-shape facing forward"),
    "D": ("7SzLUH_gHXM_seg001", 37, 50, "Left index up, right thumb+index loop"),
    "E": ("KbkCJ0pvUq4_seg001", 71, 81, "Index finger touched by right index"),
    "F": ("7ZroQQqvpC4_seg001", 0, 9, "Two crossed fingers of both hands"),
    "G": ("PyFE3-xF-xM_seg002", 134, 147, "Two fists side-by-side touching"),
    "H": ("7SzLUH_gHXM_seg001", 50, 61, "Right palm flat across left palm"),
    "I": ("7SzLUH_gHXM_seg001", 149, 161, "Middle finger touched by right index"),
    "J": ("7SzLUH_gHXM_seg001", 266, 280, "Trace J from middle finger down palm"),
    "K": ("PyFE3-xF-xM_seg002", 25, 36, "Right bent index on left index"),
    "L": ("7ZroQQqvpC4_seg001", 81, 87, "L-shape on flat open left palm"),
    "M": ("7SzLUH_gHXM_seg001", 94, 108, "3 fingers resting on open left palm"),
    "N": ("7SzLUH_gHXM_seg001", 68, 81, "2 fingers resting on open left palm"),
    "O": ("7SzLUH_gHXM_seg001", 254, 266, "Ring finger touched by right index"),
    "P": ("7SzLUH_gHXM_seg001", 0, 9, "Loop on top knuckle of left index"),
    "Q": ("7ZroQQqvpC4_seg001", 33, 43, "Circle with right index hooked tail"),
    "R": ("7SzLUH_gHXM_seg001", 9, 24, "Right index hooked in left palm crook"),
    "S": ("7SzLUH_gHXM_seg001", 208, 218, "Right pinky hooked over left index"),
    "T": ("7SzLUH_gHXM_seg001", 130, 139, "Right index touches bottom edge of hand"),
    "U": ("7ZroQQqvpC4_seg001", 76, 81, "Pinky finger touched by right index"),
    "V": ("KbkCJ0pvUq4_seg001", 40, 51, "V-shape resting on left open palm"),
    "W": ("7SzLUH_gHXM_seg001", 188, 199, "Interlocked fingers pointing upright"),
    "X": ("KbkCJ0pvUq4_seg001", 81, 95, "Crossed index fingers forming X"),
    "Y": ("7SzLUH_gHXM_seg001", 236, 254, "Right index in crook of left thumb/index"),
    "Z": ("PyFE3-xF-xM_seg002", 47, 57, "Right fingers zigzag on left flat hand")
}

NUMBER_DESCRIPTIONS = {
    "0": "Fingers curved touching thumb (O)",
    "1": "Index finger extended upright",
    "2": "Index and middle fingers extended (V)",
    "3": "Thumb, index, middle fingers up",
    "4": "Four fingers up, thumb tucked",
    "5": "All five fingers spread wide open",
    "6": "Thumb touches pinky, 3 fingers up",
    "7": "Thumb touches ring finger, 3 fingers up",
    "8": "Thumb touches middle finger",
    "9": "Thumb touches index finger (OK sign)",
    "10": "Thumbs up / open-closed flash"
}

def crop_and_annotate(frame, label, subtitle, width=480, height=360, is_two_handed=True):
    """Crops centered on upper body and hands, resizes, and adds an aesthetic HUD overlay."""
    h, w = frame.shape[:2]

    # For landscape frames (like 1920x1080 numbers), crop center 65% to focus on signer
    if w > h:
        crop_w = int(h * (4.0 / 3.0))
        cx = w // 2
        x1 = max(0, cx - crop_w // 2)
        x2 = min(w, x1 + crop_w)
        cropped = frame[:, x1:x2]
    else:
        # Portrait (like 802x1048 letters): crop upper 75%
        crop_h = int(w * (3.0 / 4.0))
        y1 = int(h * 0.15)
        y2 = min(h, y1 + crop_h)
        cropped = frame[y1:y2, :]

    resized = cv2.resize(cropped, (width, height), interpolation=cv2.INTER_AREA)

    # Convert to PIL for anti-aliased typography
    img_pil = Image.fromarray(cv2.cvtColor(resized, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(img_pil)

    # Top-Left Header Badge
    badge_color = (16, 185, 129, 220) if is_two_handed else (14, 165, 233, 220)
    badge_text = "TWO-HANDED ISL" if is_two_handed else "SINGLE-HAND (RIGHT)"

    # Bottom Gradient Overlay
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d_overlay = ImageDraw.Draw(overlay)
    # Dark gradient at bottom
    for i in range(70):
        alpha = int((i / 70.0) * 210)
        d_overlay.rectangle([(0, height - 70 + i), (width, height - 70 + i + 1)], fill=(15, 23, 42, alpha))
    img_pil = Image.alpha_composite(img_pil.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(img_pil)

    # Label Text (e.g. "A" or "NUM 5")
    # Draw dark banner at top left
    draw.rounded_rectangle([(10, 10), (10 + len(label) * 16 + 20, 48)], radius=8, fill=(15, 23, 42, 220))
    draw.text((20, 14), label, fill=(255, 255, 255))

    # Hand type pill
    pill_x = width - 150
    draw.rounded_rectangle([(pill_x, 10), (width - 10, 34)], radius=6, fill=badge_color[:3])
    draw.text((pill_x + 8, 14), badge_text, fill=(255, 255, 255))

    # Subtitle / gesture instruction at bottom
    draw.text((15, height - 48), subtitle, fill=(241, 245, 249))

    return cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)

def export_alphabets(extractor):
    print("\n[EXPORT 1/3] Extracting and Annotating ISL Alphabets (A to Z)...")
    images_dict = {}

    for letter, (vid_uid, start_f, end_f, desc) in LETTER_MAP.items():
        vid_path = os.path.join(RAW_DIR, "_fingerspelling_cache", f"{vid_uid}.mp4")
        if not os.path.exists(vid_path):
            print(f"[WARN] Missing {vid_path}")
            continue

        cap = cv2.VideoCapture(vid_path)
        mid_f = (start_f + end_f) // 2
        cap.set(cv2.CAP_PROP_POS_FRAMES, mid_f)
        ret, frame = cap.read()
        cap.release()

        if ret:
            annotated = crop_and_annotate(
                frame,
                label=f"Letter {letter}",
                subtitle=desc,
                is_two_handed=True
            )
            out_file = os.path.join(OUTPUT_DIR, f"LETTER_{letter}.jpg")
            cv2.imwrite(out_file, annotated, [cv2.IMWRITE_JPEG_QUALITY, 92])
            images_dict[letter] = annotated
            print(f"  [SAVED] {out_file}")

    return images_dict

def export_numbers():
    print("\n[EXPORT 2/3] Extracting and Annotating ISL Numbers (0 to 10)...")
    images_dict = {}

    for num in range(11):
        num_str = str(num)
        fpath = os.path.join(RAW_DIR, f"NUM_{num_str}", f"NUM_{num_str}.mp4")
        if not os.path.exists(fpath):
            candidates = glob.glob(os.path.join(RAW_DIR, f"NUM_{num_str}", "*.mp4"))
            if candidates:
                fpath = candidates[0]

        cap = cv2.VideoCapture(fpath)
        cnt = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        # Best clear frame is at 50%
        target_f = max(5, int(cnt * 0.50))
        cap.set(cv2.CAP_PROP_POS_FRAMES, target_f)
        ret, frame = cap.read()
        cap.release()

        if ret:
            annotated = crop_and_annotate(
                frame,
                label=f"Number {num}",
                subtitle=NUMBER_DESCRIPTIONS.get(num_str, "Right hand gesture"),
                is_two_handed=False
            )
            out_file = os.path.join(OUTPUT_DIR, f"NUM_{num_str}.jpg")
            cv2.imwrite(out_file, annotated, [cv2.IMWRITE_JPEG_QUALITY, 92])
            images_dict[num_str] = annotated
            print(f"  [SAVED] {out_file}")

    return images_dict

def export_words():
    print("\n[EXPORT 3/3] Extracting Popular Words...")
    word_map = {
        "HELLO": ("HELLO/Hello.mp4", 0.50, "Open palm at forehead waving", False),
        "THANK_YOU": ("THANK_YOU/Thank_You.mp4", 0.50, "Fingertips from chin moving forward", False),
        "GOOD_MORNING": ("GOOD_MORNING/Early_Morning.mp4", 0.55, "Thumbs up then rising gesture", False),
        "GOOD_NIGHT": ("GOOD_NIGHT/Good_Night.mp4", 0.50, "Sunset gesture downward", False),
        "BOOK": ("BOOK/Book.mp4", 0.50, "Palms opening like a book", True),
        "CAR": ("CAR/Car.mp4", 0.50, "Both hands steering wheel motion", True),
        "HOUSE": ("HOUSE/Detached_House.mp4", 0.50, "Both hands forming roof and walls", True)
    }

    for word, (rel_path, pct, desc, is_two) in word_map.items():
        fpath = os.path.join(RAW_DIR, rel_path)
        if not os.path.exists(fpath):
            continue
        cap = cv2.VideoCapture(fpath)
        cnt = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(cnt * pct))
        ret, frame = cap.read()
        cap.release()

        if ret:
            annotated = crop_and_annotate(
                frame,
                label=word.replace('_', ' '),
                subtitle=desc,
                is_two_handed=is_two
            )
            out_file = os.path.join(OUTPUT_DIR, f"{word}.jpg")
            cv2.imwrite(out_file, annotated, [cv2.IMWRITE_JPEG_QUALITY, 92])
            print(f"  [SAVED] {out_file}")

def create_composite_charts(alphabet_imgs, number_imgs):
    print("\n[CHART GENERATION] Assembling Master ISL Alphabet and Numbers Charts...")
    card_w, card_h = 360, 270

    # 1. ALPHABET CHART (6 Columns x 5 Rows for 26 letters + header)
    cols = 6
    rows = 5
    header_h = 100
    chart_w = cols * card_w + (cols + 1) * 15
    chart_h = rows * card_h + (rows + 1) * 15 + header_h

    alpha_canvas = Image.new("RGB", (chart_w, chart_h), (15, 23, 42))
    draw = ImageDraw.Draw(alpha_canvas)

    # Header Title
    draw.rectangle([(0, 0), (chart_w, header_h)], fill=(30, 41, 59))
    draw.text((30, 20), "INDIAN SIGN LANGUAGE (ISL) — OFFICIAL TWO-HANDED ALPHABET CHART", fill=(255, 255, 255))
    draw.text((30, 58), "All 26 ISL Letters (A–Z) use BOTH hands: Left Hand acts as base/canvas, Right Hand performs the gesture. Vowels (A, E, I, O, U) touch Thumb to Pinky.", fill=(148, 163, 184))

    letters = [chr(i) for i in range(ord('A'), ord('Z') + 1)]
    for idx, l in enumerate(letters):
        r = idx // cols
        c = idx % cols
        x = 15 + c * (card_w + 15)
        y = header_h + 15 + r * (card_h + 15)

        if l in alphabet_imgs:
            im = cv2.resize(alphabet_imgs[l], (card_w, card_h), interpolation=cv2.INTER_AREA)
            im_pil = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))
            alpha_canvas.paste(im_pil, (x, y))

    alpha_chart_path = os.path.join(OUTPUT_DIR, "isl_alphabet_chart.jpg")
    alpha_canvas.save(alpha_chart_path, quality=92)
    print(f"[PASS] Saved Master Alphabet Chart -> {alpha_chart_path} ({chart_w}x{chart_h})")

    # 2. NUMBERS CHART (4 Columns x 3 Rows for 11 numbers 0 to 10)
    num_cols = 4
    num_rows = 3
    num_chart_w = num_cols * card_w + (num_cols + 1) * 15
    num_chart_h = num_rows * card_h + (num_rows + 1) * 15 + header_h

    num_canvas = Image.new("RGB", (num_chart_w, num_chart_h), (15, 23, 42))
    draw_num = ImageDraw.Draw(num_canvas)

    # Header
    draw_num.rectangle([(0, 0), (num_chart_w, header_h)], fill=(30, 41, 59))
    draw_num.text((30, 20), "INDIAN SIGN LANGUAGE (ISL) — NUMBERS CHART (0 TO 10)", fill=(255, 255, 255))
    draw_num.text((30, 58), "Official ISLRTC Dictionary Signs. Performed with dominant hand (Right Hand) clearly facing the camera.", fill=(148, 163, 184))

    for idx, num_str in enumerate([str(i) for i in range(11)]):
        r = idx // num_cols
        c = idx % num_cols
        x = 15 + c * (card_w + 15)
        y = header_h + 15 + r * (card_h + 15)

        if num_str in number_imgs:
            im = cv2.resize(number_imgs[num_str], (card_w, card_h), interpolation=cv2.INTER_AREA)
            im_pil = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))
            num_canvas.paste(im_pil, (x, y))

    num_chart_path = os.path.join(OUTPUT_DIR, "isl_numbers_chart.jpg")
    num_canvas.save(num_chart_path, quality=92)
    print(f"[PASS] Saved Master Numbers Chart -> {num_chart_path} ({num_chart_w}x{num_chart_h})")

    # Copy both charts to the conversation artifact directory for instant viewing
    artifact_dir = "C:/Users/prate/.gemini/antigravity/brain/2027ae3e-04fa-433a-b548-19586693976e"
    if os.path.exists(artifact_dir):
        import shutil
        shutil.copy2(alpha_chart_path, os.path.join(artifact_dir, "isl_alphabet_chart.jpg"))
        shutil.copy2(num_chart_path, os.path.join(artifact_dir, "isl_numbers_chart.jpg"))
        print(f"[PASS] Copied charts to artifact directory: {artifact_dir}")

def main():
    extractor = ISLLandmarkExtractor()
    alpha_imgs = export_alphabets(extractor)
    num_imgs = export_numbers()
    export_words()
    create_composite_charts(alpha_imgs, num_imgs)
    print("\n[COMPLETE] All sign images and reference charts exported successfully!")

if __name__ == "__main__":
    main()
