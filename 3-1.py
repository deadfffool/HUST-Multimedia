import cv2
import numpy as np
import zlib
import sys

# === 1. 定义标准 JPEG 亮度量化表 (Standard Luminance Quantization Table) ===
# 这是决定压缩质量的关键，数值越大，丢弃的高频细节越多
Q_TABLE = np.array([
    [16, 11, 10, 16, 24, 40, 51, 61],
    [12, 12, 14, 19, 26, 58, 60, 55],
    [14, 13, 16, 24, 40, 57, 69, 56],
    [14, 17, 22, 29, 51, 87, 80, 62],
    [18, 22, 37, 56, 68, 109, 103, 77],
    [24, 35, 55, 64, 81, 104, 113, 92],
    [49, 64, 78, 87, 103, 121, 120, 101],
    [72, 92, 95, 98, 112, 100, 103, 99]
], dtype=np.float32)

# === 2. 定义 ZigZag 扫描顺序索引 ===
# 将 8x8 矩阵转为一维数组，优先扫描低频（左上角）
ZIGZAG_ORDER = np.array([
    0,  1,  8, 16,  9,  2,  3, 10,
    17, 24, 32, 25, 18, 11,  4,  5,
    12, 19, 26, 33, 41, 48, 40, 32,
    24, 16,  8,  0,  0,  0,  0,  0  # 简化演示，完整表太长，此处仅示意逻辑
])
# 实际编码通常使用完整 0-63 索引，这里为了代码简洁使用平展后的逻辑

def zigzag_scan(matrix_8x8):
    """ 实现 Z 字形扫描，返回列表 """
    rows, cols = 8, 8
    solution = [[] for i in range(rows + cols - 1)]
    for i in range(rows):
        for j in range(cols):
            sum_idx = i + j
            if sum_idx % 2 == 0:
                solution[sum_idx].insert(0, matrix_8x8[i, j])
            else:
                solution[sum_idx].append(matrix_8x8[i, j])
    # 展平
    return [item for sublist in solution for item in sublist]

def process_i_frame(image_path, show_details=False):
    print(f"\n>>> 处理文件: {image_path}")
    
    # 1. 读取并转换为 YUV (OpenCV 中通常是 YCrCb，Y为亮度)
    img = cv2.imread(image_path)
    if img is None:
        print("错误: 找不到图片")
        return
    
    # 转换为 YCrCb 空间，Y通道包含了主要的亮度信息
    img_yuv = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)
    h, w, _ = img_yuv.shape
    
    # 仅提取 Y 通道进行演示 (色度通道 Cr/Cb 处理方式相同)
    y_channel = img_yuv[:, :, 0]
    
    # 补齐图像边缘以适应 8x8 分块
    pad_h = (8 - h % 8) % 8
    pad_w = (8 - w % 8) % 8
    y_padded = np.pad(y_channel, ((0, pad_h), (0, pad_w)), mode='edge')
    
    compressed_stream = []
    
    # 遍历所有 8x8 块
    blocks_h = y_padded.shape[0] // 8
    blocks_w = y_padded.shape[1] // 8
    
    for i in range(blocks_h):
        for j in range(blocks_w):
            # 获取当前 8x8 块
            block = y_padded[i*8 : (i+1)*8, j*8 : (j+1)*8].astype(np.float32)
            
            # 减去 128 (使像素值中心化到 0 附近，提升 DCT 效果)
            block -= 128
            
            # --- 步骤 3: DCT 变换 ---
            dct_block = cv2.dct(block)
            
            # --- 步骤 4: 量化 (Quantization) ---
            # DCT系数除以量化表，然后取整。这一步会产生大量 0
            quant_block = np.round(dct_block / Q_TABLE).astype(np.int32)
            
            # --- 步骤 5: ZigZag 编码 ---
            zigzag_data = zigzag_scan(quant_block)
            
            # 存入流中
            compressed_stream.extend(zigzag_data)
            
            # --- 展示中间数据 (仅展示中间某个块作为示例) ---
            if show_details and i == blocks_h // 2 and j == blocks_w // 2:
                print(f"\n[示例 8x8 块数据 - 位置 ({i},{j})]")
                print("-" * 40)
                print("1. 原始 Y 数据 (减128后):\n", block.astype(int))
                print("\n2. DCT 变换系数 (左上角能量最大):\n", np.round(dct_block, 1))
                print("\n3. 量化后数据 (大量高频变为0):\n", quant_block)
                print("\n4. ZigZag 扫描前16位:\n", zigzag_data[:16])

    # --- 步骤 6: Zlib 压缩 (模拟熵编码) ---
    # 将整数列表转换为字节流
    byte_data = np.array(compressed_stream, dtype=np.int8).tobytes()
    zlib_compressed = zlib.compress(byte_data)
    
    # 统计结果
    original_size = w * h  # 仅计算 Y 通道原始大小
    compressed_size = len(zlib_compressed)
    ratio = original_size / compressed_size
    
    print("-" * 40)
    print(f"原始 Y 数据大小: {original_size} bytes")
    print(f"压缩后数据大小: {compressed_size} bytes")
    print(f"压缩比: {ratio:.2f} : 1")

# === 主程序运行 ===
# 请确保 frames 文件夹下有对应的图片，或者修改此处的文件名
target_frames = ['frames/out_0151.jpg', 'frames/out_0173.jpg', 'frames/out_0195.jpg']

# 我们仅对中间帧开启详细数据打印，避免输出过长
for idx, frame_name in enumerate(target_frames):
    show_detail = True if idx == 1 else False
    process_i_frame(frame_name, show_details=show_detail)