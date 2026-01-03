import cv2
import numpy as np
import zlib

# === 配置参数 ===
BLOCK_SIZE = 8
# 题目要求搜索范围 48x64 (即垂直 ±24, 水平 ±32)
SEARCH_RANGE_Y = 24  
SEARCH_RANGE_X = 32

# 复用上一题的量化表 Q_TABLE (此处省略定义，假设已存在)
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

def get_mse(block1, block2):
    """计算两个块的均方误差"""
    return np.mean((block1 - block2) ** 2)

def motion_estimation_and_residual(curr_block, ref_img, c_x, c_y):
    """
    在参考帧 ref_img 的 (c_x, c_y) 周围搜索最佳匹配块
    返回: 最佳匹配块, 最小MSE, 运动矢量(dx, dy)
    """
    h, w = ref_img.shape
    best_mse = float('inf')
    best_match = np.zeros((8, 8), dtype=np.float32)
    mv = (0, 0) # 运动矢量

    # 遍历搜索窗口 (48x64 范围)
    for dy in range(-SEARCH_RANGE_Y, SEARCH_RANGE_Y):
        for dx in range(-SEARCH_RANGE_X, SEARCH_RANGE_X):
            # 计算参考块的左上角坐标
            ref_y, ref_x = c_y + dy, c_x + dx

            # 边界检查：确保参考块在图像内部
            if ref_y < 0 or ref_y + BLOCK_SIZE > h or ref_x < 0 or ref_x + BLOCK_SIZE > w:
                continue

            # 获取参考块
            ref_block = ref_img[ref_y : ref_y+BLOCK_SIZE, ref_x : ref_x+BLOCK_SIZE].astype(np.float32)
            
            # 计算 MSE
            mse = get_mse(curr_block, ref_block)

            if mse < best_mse:
                best_mse = mse
                best_match = ref_block
                mv = (dx, dy)

    return best_match, best_mse, mv

def compress_block_jpeg(block_data):
    """对 8x8 数据块进行 DCT -> 量化 -> ZigZag (简化模拟)"""
    # DCT 变换
    dct_block = cv2.dct(block_data)
    # 量化
    quant_block = np.round(dct_block / Q_TABLE).astype(np.int32)
    # 此处省略 ZigZag 展平，直接返回量化后的非零数据以模拟编码流
    return quant_block.flatten().tolist()

# === 主处理流程 ===
def process_p_frame_experiment(i_frame_path, p_frame_path):
    # 读取图像并转为灰度 (模拟 Y 通道)
    img_i = cv2.imread(i_frame_path, cv2.IMREAD_GRAYSCALE)
    img_p = cv2.imread(p_frame_path, cv2.IMREAD_GRAYSCALE)
    
    h, w = img_p.shape
    
    p_frame_stream = [] # P帧压缩流 (存残差)
    i_frame_stream = [] # I帧压缩流 (存原始像素)
    
    print(f"正在处理 P帧 ({h}x{w})... 这可能需要一点时间...")

    # 为了演示，我们选取图像中心的一个块来详细展示数据
    demo_y, demo_x = h // 2, w // 2
    
    for y in range(0, h, BLOCK_SIZE):
        for x in range(0, w, BLOCK_SIZE):
            # 1. 获取当前 P 帧的块
            curr_block = img_p[y:y+BLOCK_SIZE, x:x+BLOCK_SIZE].astype(np.float32)
            
            # --- I 帧编码逻辑 (仅作为对比) ---
            # I帧直接对原始像素做 DCT
            i_frame_stream.extend(compress_block_jpeg(curr_block - 128))

            # --- P 帧编码逻辑 ---
            # 2. 运动估计：在 I 帧中找个最像的
            best_match, mse, mv = motion_estimation_and_residual(curr_block, img_i, x, y)
            
            # 3. 计算残差 (Residual) = 当前块 - 预测块
            residual = curr_block - best_match
            
            # 4. 对残差进行 DCT 和量化
            p_frame_stream.extend(compress_block_jpeg(residual))

            # === 展示中间结果 (仅针对中心块) ===
            if y == demo_y and x == demo_x:
                print(f"\n[中间结果展示 - 坐标 ({x}, {y})]")
                print(f"1. 匹配到的最小 MSE: {mse:.4f}")
                print(f"2. 运动矢量 (Motion Vector): {mv} (表示块移动了多少像素)")
                print("3. 原始 P帧块数据:\n", curr_block.astype(int))
                print("4. 最佳匹配 I帧块数据:\n", best_match.astype(int))
                print("5. 残差块 (Diff) - 注意数值非常小:\n", residual.astype(int))

    # 最终压缩
    compressed_i = zlib.compress(np.array(i_frame_stream, dtype=np.int8).tobytes())
    compressed_p = zlib.compress(np.array(p_frame_stream, dtype=np.int8).tobytes()) # 注：实际P帧还需加上MV数据
    
    return len(compressed_i), len(compressed_p), h*w

# 运行
size_i, size_p, raw_size = process_p_frame_experiment('frames/out_0173.jpg', 'frames/out_0174.jpg')

print("=" * 40)
print(f"原始单通道数据大小: {raw_size} bytes")
print(f"I 帧压缩后大小: {size_i} bytes")
print(f"P 帧压缩后大小: {size_p} bytes (仅含残差数据)")
print("-" * 40)
# 计算压缩率 (原始大小 / 压缩后大小)
print(f"I 帧压缩率: {raw_size / size_i :.2f} : 1")
print(f"P 帧压缩率: {raw_size / size_p :.2f} : 1")
print("=" * 40)