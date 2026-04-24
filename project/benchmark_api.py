import asyncio
import time
import aiohttp
import statistics
from typing import List, Dict, Any

# =========================
# 配置区
# =========================
URL = "http://127.0.0.1:8080/chat"
CONCURRENCY = 8          # 固定并发数
TOTAL_REQUESTS = 40     # 总请求数
TIMEOUT = 120            # 单请求超时（秒）

QUESTIONS = [
    "故宫门票多少钱？要提前买吗？",
    "北京有哪些必去景点？",
    "怎么去故宫？"
]

BASE_PAYLOAD = {
    "agent_id": "agent_beijing",
    "use_search": False
}


# =========================
# 工具函数
# =========================
def percentile(data: List[float], p: float) -> float:
    """简单百分位数计算，p 取 50 / 95 等"""
    if not data:
        return 0.0
    data_sorted = sorted(data)
    k = (len(data_sorted) - 1) * (p / 100)
    f = int(k)
    c = min(f + 1, len(data_sorted) - 1)
    if f == c:
        return data_sorted[f]
    d0 = data_sorted[f] * (c - k)
    d1 = data_sorted[c] * (k - f)
    return d0 + d1


async def fetch(session: aiohttp.ClientSession, req_id: int, question: str) -> Dict[str, Any]:
    payload = {
        **BASE_PAYLOAD,
        "question": question,
        "session_id": f"bench_{req_id}"
    }

    start_time = time.perf_counter()
    try:
        async with session.post(URL, json=payload, timeout=TIMEOUT) as response:
            latency = time.perf_counter() - start_time
            status = response.status

            try:
                data = await response.json()
            except Exception:
                text = await response.text()
                return {
                    "req_id": req_id,
                    "question": question,
                    "ok": False,
                    "status": status,
                    "latency": latency,
                    "error": f"非 JSON 响应: {text[:200]}"
                }

            success = (status == 200 and data.get("success") is True)
            reply = data.get("reply", "") if isinstance(data, dict) else ""
            reply_len = len(reply) if isinstance(reply, str) else 0

            if success:
                print(f"[OK] req={req_id:02d} status={status} latency={latency:.2f}s reply_len={reply_len}")
            else:
                print(f"[FAIL] req={req_id:02d} status={status} latency={latency:.2f}s resp={str(data)[:200]}")

            return {
                "req_id": req_id,
                "question": question,
                "ok": success,
                "status": status,
                "latency": latency,
                "reply_len": reply_len,
                "error": None if success else str(data)[:500]
            }

    except Exception as e:
        latency = time.perf_counter() - start_time
        print(f"[EXCEPTION] req={req_id:02d} latency={latency:.2f}s err={e}")
        return {
            "req_id": req_id,
            "question": question,
            "ok": False,
            "status": None,
            "latency": latency,
            "reply_len": 0,
            "error": str(e)
        }


async def run_benchmark():
    print("=" * 50)
    print("开始压测")
    print(f"URL: {URL}")
    print(f"固定并发: {CONCURRENCY}")
    print(f"总请求数: {TOTAL_REQUESTS}")
    print(f"use_search: {BASE_PAYLOAD['use_search']}")
    print("=" * 50)

    timeout = aiohttp.ClientTimeout(total=TIMEOUT)
    connector = aiohttp.TCPConnector(limit=CONCURRENCY)

    sem = asyncio.Semaphore(CONCURRENCY)

    async with aiohttp.ClientSession(timeout=timeout, connector=connector) as session:
        async def bounded_fetch(req_id: int, question: str):
            async with sem:
                return await fetch(session, req_id, question)

        tasks = []
        for i in range(TOTAL_REQUESTS):
            question = QUESTIONS[i % len(QUESTIONS)]
            tasks.append(asyncio.create_task(bounded_fetch(i, question)))

        global_start = time.perf_counter()
        results = await asyncio.gather(*tasks)
        total_time = time.perf_counter() - global_start

    # =========================
    # 统计
    # =========================
    success_results = [r for r in results if r["ok"]]
    fail_results = [r for r in results if not r["ok"]]
    latencies = [r["latency"] for r in success_results]
    reply_lens = [r["reply_len"] for r in success_results]

    success_count = len(success_results)
    fail_count = len(fail_results)
    success_rate = success_count / len(results) * 100 if results else 0.0
    qps = success_count / total_time if total_time > 0 else 0.0

    print("\n" + "=" * 50)
    print("🎯 压测结果报告")
    print("=" * 50)
    print(f"总请求数: {len(results)}")
    print(f"成功请求: {success_count}")
    print(f"失败请求: {fail_count}")
    print(f"成功率: {success_rate:.2f}%")
    print(f"总耗时: {total_time:.2f} 秒")
    print(f"QPS: {qps:.2f}")

    if latencies:
        print(f"平均响应时间: {statistics.mean(latencies):.2f} 秒")
        print(f"中位数 P50: {percentile(latencies, 50):.2f} 秒")
        print(f"P95: {percentile(latencies, 95):.2f} 秒")
        print(f"最快响应时间: {min(latencies):.2f} 秒")
        print(f"最慢响应时间: {max(latencies):.2f} 秒")

    if reply_lens:
        print(f"平均回复长度: {statistics.mean(reply_lens):.1f} 字符")

    if fail_results:
        print("\n失败样例（最多显示 5 条）:")
        for item in fail_results[:5]:
            print(
                f"- req={item['req_id']} status={item['status']} "
                f"latency={item['latency']:.2f}s error={item['error']}"
            )

    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(run_benchmark())