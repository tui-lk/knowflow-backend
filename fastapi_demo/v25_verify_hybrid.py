"""v2.5 验收：混合检索（向量路 + 关键词路 + RRF）。

两段验收：
1. D17 的 3 篇文档 + 5 个问题：混合检索 Top1 命中 5/5。
2. 4 篇文档构造互补样例：问题 ``QX-7742 的报销流程是什么？``
   - 向量路把语义相近的报销文档排前面，巡检文档排不到第一；
   - 关键词路凭编号 ``QX-7742`` 把巡检文档排第一；
   - RRF 融合后巡检文档升到第一；
   - reranker 精排后仍保持第一。

直接在进程内用 TestClient 调用真实接口，不启动 uvicorn，不调用 DeepSeek。
"""

import uuid

from fastapi.testclient import TestClient

import app as app_module
from db import get_connection
from services import search_service

TAG = uuid.uuid4().hex[:6]
USER = f"pytest-v25-{TAG}"
PASSWORD = "secret123"
Q_PREFIX = f"pytest-v25-{TAG}-q"
H_PREFIX = f"pytest-v25-{TAG}-h"

DOCS = {
    "报销": (
        "差旅报销制度",
        "出差交通：高铁二等座实报实销，飞机经济舱。\n\n"
        "住宿标准：一线城市每晚不超过 600 元，其他城市不超过 400 元。\n\n"
        "出差补贴：每人每天 100 元，按实际出差天数计算。\n\n"
        "发票要求：所有发票需在出差结束后 30 天内提交财务，逾期不予报销。",
    ),
    "年假": (
        "年假与调休规定",
        "年假天数：入职满一年享受 5 天带薪年假，满三年 10 天，满五年 15 天。\n\n"
        "调休规则：加班可申请调休，调休有效期 3 个月，过期作废。\n\n"
        "年假使用：年假不可跨年累计，当年未休完的部分最多顺延到次年三月。\n\n"
        "申请流程：提前三个工作日在系统提交，由直属主管审批。",
    ),
    "代码评审": (
        "代码评审规范",
        "评审人数：每个合并请求至少需要 1 名同事 approve 才能合并。\n\n"
        "提交规模：单次提交建议不超过 400 行，超过需要拆分。\n\n"
        "分支保护：禁止直接向 main 分支推送代码，必须走合并请求。\n\n"
        "持续集成:CI 必须全部通过，红色状态下不允许合并。",
    ),
}

CASES = [
    ("住宿费一晚最多能报多少钱？", "报销"),
    ("入职三年可以休多少天年假？", "年假"),
    ("调休没用完过期了怎么办？", "年假"),
    ("PR 要几个人同意才能合？", "代码评审"),
    ("发票最晚什么时候提交？", "报销"),
]

HYBRID_DOCS = {
    "目标": (
        "设备巡检登记",
        "食堂本周菜单：周一米饭配青菜，周二面条配鸡蛋，周三馒头配豆腐，"
        "周四米粉配豆芽，周五饺子配紫菜汤。食堂开放时间为上午十一点半到十二点半，"
        "晚上五点半到六点半。就餐人员需刷卡进入，不得打包外带。"
        "餐具用完后请放到回收处，保持桌面整洁。周末食堂只供应早餐和午餐，"
        "节假日另行通知。早餐供应时间为七点到八点半，品种包括包子、油条、豆浆和粥。"
        "午餐和晚餐每餐提供两荤两素一汤，米饭和馒头不限量。员工可通过内部系统查询每周菜单，"
        "也可以在意见簿上写下建议。食堂每月开展一次卫生检查，检查结果在公告栏公布。"
        "遇有大型活动需要加餐，须提前三天向后勤组申请。食堂工作人员统一着装，戴口罩和手套操作。"
        "设备巡检登记：配电柜标签为 QX-7742，值班人员按月度计划检查并拍照留存。",
    ),
    "语义近1": (
        "费用核销要求",
        "费用核销须先经主管签字，再由会计部门审核，通过后三个工作日内付款。\n\n"
        "所有票据需在月底前提交。",
    ),
    "语义近2": (
        "差旅费审批办法",
        "员工出差结束后应提交费用单据，由主管和财务审核后付款。\n\n"
        "住宿费用按城市等级限额控制。",
    ),
    "无关": (
        "年度团建安排",
        "本年团建定于十一月第二个周末，地点为森林公园，费用由公司统一承担。",
    ),
}

HYBRID_QUESTION = "QX-7742 的报销流程是什么？"

failures = []


def check(label, condition, detail=""):
    print(("PASS" if condition else "FAIL"), label, detail)
    if not condition:
        failures.append(label)


def upload(client, prefix, docs):
    ids = {}
    for key, (title, content) in docs.items():
        r = client.post(
            "/documents",
            json={"title": f"{prefix}-{key}", "content": content},
        )
        r.raise_for_status()
        doc_id = r.json()["id"]
        ids[key] = doc_id
        client.post(f"/documents/{doc_id}/chunks").raise_for_status()
        client.post(f"/documents/{doc_id}/embeddings").raise_for_status()
    return ids


def delete_docs(prefix):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM documents WHERE title LIKE %s", (prefix + "%",))
        conn.commit()
    finally:
        conn.close()


def delete_user(username):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM users WHERE username = %s", (username,))
        conn.commit()
    finally:
        conn.close()


def main():
    raw = TestClient(app_module.app)
    assert raw.post(
        "/auth/register", json={"username": USER, "password": PASSWORD}
    ).status_code == 201
    token = raw.post(
        "/auth/login", json={"username": USER, "password": PASSWORD}
    ).json()["access_token"]
    client = TestClient(app_module.app, headers={"Authorization": f"Bearer {token}"})

    try:
        # 第一段：D17 的 5 个问题，Top1 必须命中
        ids = upload(client, Q_PREFIX, DOCS)
        for question, expected in CASES:
            r = client.post("/search", json={"question": question, "top_k": 3})
            r.raise_for_status()
            hits = r.json()["hits"]
            top1 = hits[0]["doc_id"] if hits else None
            check(
                f"Top1 命中 {expected}",
                top1 == ids[expected],
                f"top1={top1} expected={ids[expected]}",
            )
        delete_docs(Q_PREFIX)

        # 第二段：关键词路能把向量路排后面的文档捞回第一
        ids = upload(client, H_PREFIX, HYBRID_DOCS)
        target_id = ids["目标"]
        vector = search_service.vector_search(HYBRID_QUESTION, 20)
        keyword = search_service.keyword_hits(HYBRID_QUESTION, 20)
        hybrid = client.post(
            "/search", json={"question": HYBRID_QUESTION, "top_k": 3}
        ).json()["hits"]

        vector_rank = next(
            (i for i, h in enumerate(vector, start=1) if h["doc_id"] == target_id),
            None,
        )
        keyword_rank = next(
            (i for i, h in enumerate(keyword, start=1) if h["doc_id"] == target_id),
            None,
        )
        fused = search_service.rrf_fuse(
            [vector, keyword], search_service.RRF_K, 3
        )
        check(
            "向量路目标未排第一（语义相似度一般）",
            vector_rank is not None and vector_rank > 1,
            f"vector_rank={vector_rank}",
        )
        check(
            "关键词路目标排第一",
            keyword_rank == 1,
            f"keyword_rank={keyword_rank}",
        )
        check(
            "RRF 融合后目标排第一",
            bool(fused) and fused[0]["doc_id"] == target_id,
            f"rrf_top1={fused[0]['doc_id'] if fused else None}",
        )
        check(
            "reranker 后目标仍排第一",
            bool(hybrid) and hybrid[0]["doc_id"] == target_id,
            f"final_top1={hybrid[0]['doc_id'] if hybrid else None}",
        )
    finally:
        delete_docs(Q_PREFIX)
        delete_docs(H_PREFIX)
        delete_user(USER)

    print("RESULT", "ALL PASS" if not failures else f"FAILED {failures}")
    if failures:
        raise SystemExit(1)


main()
