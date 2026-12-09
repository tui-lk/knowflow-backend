"""D16 探针：能不能加载 bge 模型并算出向量。只打印 ASCII 结果。"""

import os

os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")

from sentence_transformers import SentenceTransformer

model = SentenceTransformer("BAAI/bge-small-zh-v1.5")
vec = model.encode(["猫在沙发上睡觉。"], normalize_embeddings=True)
print("dim", vec.shape, "norm", round(float((vec[0] ** 2).sum()), 4))