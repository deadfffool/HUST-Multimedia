import cv2
import os
import matplotlib.pyplot as plt
FRAME_DIR = "frames"  
FPS = 5               
THRESHOLD = 0.3 

def calculate_rgb_histograms(image_path):
    img = cv2.imread(image_path)
    if img is None:
        return None, None, None
    b_hist = cv2.calcHist([img], [0], None, [256], [0, 256])
    g_hist = cv2.calcHist([img], [1], None, [256], [0, 256])
    r_hist = cv2.calcHist([img], [2], None, [256], [0, 256])
    cv2.normalize(b_hist, b_hist, alpha=0, beta=1, norm_type=cv2.NORM_MINMAX)
    cv2.normalize(g_hist, g_hist, alpha=0, beta=1, norm_type=cv2.NORM_MINMAX)
    cv2.normalize(r_hist, r_hist, alpha=0, beta=1, norm_type=cv2.NORM_MINMAX)
    return b_hist, g_hist, r_hist

frame_files = sorted([os.path.join(FRAME_DIR, f) for f in os.listdir(FRAME_DIR) if f.endswith(('.jpg', '.png'))])

diff_scores = []
detected_boundaries = []
prev_b, prev_g, prev_r = calculate_rgb_histograms(frame_files[0])

for i in range(1, len(frame_files)):
    curr_b, curr_g, curr_r = calculate_rgb_histograms(frame_files[i])
    
    if prev_b is not None and curr_b is not None:
        score_b = cv2.compareHist(prev_b, curr_b, cv2.HISTCMP_BHATTACHARYYA)
        score_g = cv2.compareHist(prev_g, curr_g, cv2.HISTCMP_BHATTACHARYYA)
        score_r = cv2.compareHist(prev_r, curr_r, cv2.HISTCMP_BHATTACHARYYA)
        
        avg_score = (score_b + score_g + score_r) / 3.0
        diff_scores.append(avg_score)
        
        # 阈值判断
        if avg_score > THRESHOLD:
            timestamp = i / FPS
            detected_boundaries.append((i, timestamp, avg_score))

    prev_b, prev_g, prev_r = curr_b, curr_g, curr_r

print(f"检测到 {len(detected_boundaries)} 个切点 (Threshold: {THRESHOLD})")
for idx, ts, score in detected_boundaries:
    m, s = int(ts // 60), ts % 60
    print(f"[Frame {idx:04d}] Time {m:02d}:{s:05.2f} - Score: {score:.4f}")

plt.figure(figsize=(10, 5))
plt.title("Frame Difference")
plt.xlabel("Frame Index")
plt.ylabel("Difference Score")
plt.plot(diff_scores, color='gray', label='Difference')
plt.axhline(y=THRESHOLD, color='r', linestyle='--', label='Threshold')
plt.scatter([x[0]-1 for x in detected_boundaries], [x[2] for x in detected_boundaries], color='red')
plt.legend()
plt.savefig("histogram_difference.png")