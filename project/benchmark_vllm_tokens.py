import asyncio
import aiohttp
import json
import time
import statistics
from typing import List, Dict, Any
from transformers import AutoTokenizer

# =========================
# 配置区
# =========================
VLLM_URL = "http://127.0.0.1:8000/v1/chat/completions"
API_KEY = "EMPTY"
MODEL = "your_model_path_or_name"

PROMPTS = [
    "你好，简单介绍一下北京故宫。",
    "故宫门票多少钱？要提前买吗？",
    "怎么去故宫，给我一个简短建议。"
]

# 单请求重复次数
REPEATS = 5

# 并发压测参数
CONCURRENCY = 4
TOTAL_REQUESTS = 20

TIMEOUT = 180

# =========================
# tokenizer
# =========================
tokenizer = AutoTokenizer.from_pretrained(MODEL, trust_remote_code=True)


def percentile(data: List[float], p: float) -> float:
    if not data:
        return 0.0
    data_sorted = sorted(data)
    k = (len(data_sorted) - 1) * (p / 100)
    f = int(k)
    c = min(f + 1, len(data_sorted) - 1)
    if f == c:
        return data_sorted[f]
    return data_sorted[f] * (c - k) + data_sorted[c] * (k - f)


def count_tokens(text: str) -> int:
    return len(tokenizer.encode(text, add_special_tokens=False))


async def stream_one(session: aiohttp.ClientSession, prompt: str, req_id: int) -> Dict[str, Any]:
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.6,
        "stream": True,
    }

    start = time.perf_counter()
    first_token_time = None
    output_text_parts = []

    try:
        async with session.post(VLLM_URL, headers=headers, json=payload, timeout=TIMEOUT) as resp:
            if resp.status != 200:
                text = await resp.text()
                return {
                    "ok": False,
                    "req_id": req_id,
                    "status": resp.status,
                    "error": text[:300],
                }

            async for raw_line in resp.content:
                line = raw_line.decode("utf-8", errors="ignore").strip()
                if not line or not line.startswith("data:"):
                    continue

                data_str = line[len("data:"):].strip()
                if data_str == "[DONE]":
                    break

                try:
                    chunk = json.loads(data_str)
                except Exception:
                    continue

                choices = chunk.get("choices", [])
                if not choices:
                    continue

                delta = choices[0].get("delta", {})
                piece = delta.get("content", "")

                if piece:
                    if first_token_time is None:
                        first_token_time = time.perf_counter() - start
                    output_text_parts.append(piece)

        end = time.perf_counter()
        total_time = end - start
        output_text = "".join(output_text_parts)
        output_tokens = count_tokens(output_text)

        if first_token_time is None:
            return {
                "ok": False,
                "req_id": req_id,
                "status": 200,
                "error": "没有收到任何内容 token",
            }

        # TPOT: 除去首 token 后，每个 token 的平均耗时
        # 更稳妥一点，output_tokens <= 1 时设为 0
        tpot = 0.0
        if output_tokens > 1:
            tpot = max(total_time - first_token_time, 0.0) / (output_tokens - 1)

        # 单请求 throughput
        # 常见有两种定义：
        # 1) output_tokens / total_time
        # 2) output_tokens / (total_time - ttft)
        throughput_total = output_tokens / total_time if total_time > 0 else 0.0
        gen_time = max(total_time - first_token_time, 1e-9)
        throughput_gen = output_tokens / gen_time

        return {
            "ok": True,
            "req_id": req_id,
            "status": 200,
            "prompt": prompt,
            "ttft": first_token_time,
            "latency": total_time,
            "output_tokens": output_tokens,
            "tpot": tpot,
            "throughput_total": throughput_total,
            "throughput_gen": throughput_gen,
            "text_preview": output_text[:120],
        }

    except Exception as e:
        return {
            "ok": False,
            "req_id": req_id,
            "status": None,
            "error": str(e),
        }


async def single_request_benchmark():
    print("=" * 60)
    print("单请求流式指标测试：TTFT / TPOT / Throughput")
    print("=" * 60)

    timeout = aiohttp.ClientTimeout(total=TIMEOUT)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        results = []
        for i in range(REPEATS):
            prompt = PROMPTS[i % len(PROMPTS)]
            res = await stream_one(session, prompt, i)
            results.append(res)
            if res["ok"]:
                print(
                    f"[OK] req={i:02d} "
                    f"TTFT={res['ttft']:.2f}s "
                    f"Latency={res['latency']:.2f}s "
                    f"OutputTokens={res['output_tokens']} "
                    f"TPOT={res['tpot']:.4f}s "
                    f"TPS(total)={res['throughput_total']:.2f} "
                    f"TPS(gen)={res['throughput_gen']:.2f}"
                )
            else:
                print(f"[FAIL] req={i:02d} err={res['error']}")

    ok = [r for r in results if r["ok"]]
    if not ok:
        print("没有成功样本。")
        return

    ttfts = [r["ttft"] for r in ok]
    latencies = [r["latency"] for r in ok]
    tpots = [r["tpot"] for r in ok]
    tps_total = [r["throughput_total"] for r in ok]
    tps_gen = [r["throughput_gen"] for r in ok]
    out_tokens = [r["output_tokens"] for r in ok]

    print("\n" + "=" * 60)
    print("单请求统计结果")
    print("=" * 60)
    print(f"成功率: {len(ok) / len(results) * 100:.2f}%")
    print(f"平均 TTFT: {statistics.mean(ttfts):.2f}s")
    print(f"P50 TTFT: {percentile(ttfts, 50):.2f}s")
    print(f"P95 TTFT: {percentile(ttfts, 95):.2f}s")
    print(f"平均总延迟: {statistics.mean(latencies):.2f}s")
    print(f"平均输出 token: {statistics.mean(out_tokens):.1f}")
    print(f"平均 TPOT: {statistics.mean(tpots):.4f}s")
    print(f"平均 Throughput(total): {statistics.mean(tps_total):.2f} tok/s")
    print(f"平均 Throughput(gen): {statistics.mean(tps_gen):.2f} tok/s")


async def throughput_benchmark():
    print("\n" + "=" * 60)
    print("并发总吞吐测试")
    print("=" * 60)
    print(f"固定并发: {CONCURRENCY}")
    print(f"总请求数: {TOTAL_REQUESTS}")

    timeout = aiohttp.ClientTimeout(total=TIMEOUT)
    connector = aiohttp.TCPConnector(limit=CONCURRENCY)
    sem = asyncio.Semaphore(CONCURRENCY)

    async with aiohttp.ClientSession(timeout=timeout, connector=connector) as session:
        async def bounded(req_id: int, prompt: str):
            async with sem:
                return await stream_one(session, prompt, req_id)

        tasks = []
        for i in range(TOTAL_REQUESTS):
            prompt = PROMPTS[i % len(PROMPTS)]
            tasks.append(asyncio.create_task(bounded(i, prompt)))

        start = time.perf_counter()
        results = await asyncio.gather(*tasks)
        wall_time = time.perf_counter() - start

    ok = [r for r in results if r["ok"]]
    fail = [r for r in results if not r["ok"]]

    total_output_tokens = sum(r["output_tokens"] for r in ok)
    throughput_wall = total_output_tokens / wall_time if wall_time > 0 else 0.0

    print(f"成功请求: {len(ok)} / {len(results)}")
    print(f"失败请求: {len(fail)} / {len(results)}")
    print(f"总墙钟时间: {wall_time:.2f}s")
    print(f"总输出 tokens: {total_output_tokens}")
    print(f"并发总吞吐: {throughput_wall:.2f} tok/s")

    if ok:
        ttfts = [r["ttft"] for r in ok]
        latencies = [r["latency"] for r in ok]
        print(f"平均 TTFT: {statistics.mean(ttfts):.2f}s")
        print(f"P50 TTFT: {percentile(ttfts, 50):.2f}s")
        print(f"P95 TTFT: {percentile(ttfts, 95):.2f}s")
        print(f"平均总延迟: {statistics.mean(latencies):.2f}s")

    if fail:
        print("失败样例（最多 5 条）:")
        for item in fail[:5]:
            print(f"- req={item['req_id']} err={item['error']}")


async def main():
    await single_request_benchmark()
    await throughput_benchmark()


if __name__ == "__main__":
    asyncio.run(main())