"""D16 验收：三句话的余弦相似度排序。"""

import numpy as np

from services.embedding_service import embed_texts

texts = [
    "猫在沙发上睡觉。",        # A
    "小猫躺在沙发上打盹。",    # B
    "今天股市大跌。",          # C
]

vecs = np.array(embed_texts(texts))
sim = vecs @ vecs.T

print("A vs B", round(float(sim[0][1]), 4))
print("A vs C", round(float(sim[0][2]), 4))
print("B vs C", round(float(sim[1][2]), 4))