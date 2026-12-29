1000 / 5000 筆資料效能測試（自製結構 vs 內建 list/dict 對照組）
from __future__ import annotations
import time
import tracemalloc
from typing import Callable, List, Optional, Tuple

from models import Course
from hash_table import CourseHashTable
from sort_module import merge_sort_courses
from bst_schedule import CourseScheduleBST


def make_mock_courses(n: int) -> Tuple[List[Course], List[str]]:
    """產生固定打散順序的 n 筆模擬課程與查詢代碼"""
    mock = [
        Course(
            code=f"M{i:05d}",
            name=f"課_{i}",
            campus="建工",
            category="專業選修",
            credits=3,
            day=(i % 5) + 1,
            periods=[(i % 8) + 1, (i % 8) + 2],
            enrolled=30,
            capacity=40,
        )
        for i in range(n)
    ]
    # 使用與 index.html 相同的步進打散順序，避免直接有序插入
    data = [mock[(i * 997) % n] for i in range(n)]
    codes = [c.code for c in data]
    return data, codes


def binary_course_search(sorted_courses: List[Course], code: str) -> Optional[Course]:
    low, high = 0, len(sorted_courses) - 1
    while low <= high:
        mid = (low + high) >> 1
        mid_code = sorted_courses[mid].code
        if mid_code == code:
            return sorted_courses[mid]
        if mid_code < code:
            low = mid + 1
        else:
            high = mid - 1
    return None


def median_3(times: List[float]) -> float:
    return sum(times) - min(times) - max(times)


def measure_hash(
    data: List[Course],
    codes: List[str],
    factory: Callable[[], CourseHashTable],
) -> Tuple[float, int, float, float]:
    times: List[float] = []
    max_chain = 0
    avg_probes = 0.0
    peak_kb = 0.0

    for trial in range(3):
        if trial == 0:
            tracemalloc.start()
        start = time.perf_counter()

        table = factory()
        for course in data:
            table.insert(course)

        hits = 0
        total_probes = 0
        for code in codes:
            if table.search(code) is not None:
                hits += 1
            total_probes += table.last_probes

        elapsed_ms = (time.perf_counter() - start) * 1000
        if trial == 0:
            _, peak = tracemalloc.get_traced_memory()
            peak_kb = peak / 1024
            tracemalloc.stop()

        if hits != len(codes):
            raise RuntimeError("Hash Table 壓測查詢結果不完整")

        times.append(elapsed_ms)
        max_chain = table.max_chain()
        avg_probes = total_probes / len(codes)

    return median_3(times), max_chain, avg_probes, peak_kb


def measure_builtin_dict(data: List[Course], codes: List[str]) -> Tuple[float, float]:
    times: List[float] = []
    peak_kb = 0.0

    for trial in range(3):
        if trial == 0:
            tracemalloc.start()
        start = time.perf_counter()

        mapping = {course.code: course for course in data}
        hits = sum(1 for code in codes if code in mapping)

        elapsed_ms = (time.perf_counter() - start) * 1000
        if trial == 0:
            _, peak = tracemalloc.get_traced_memory()
            peak_kb = peak / 1024
            tracemalloc.stop()

        if hits != len(codes):
            raise RuntimeError("內建 dict 壓測查詢結果不完整")
        times.append(elapsed_ms)

    return median_3(times), peak_kb


def measure_merge_sort_binary_search(data: List[Course], codes: List[str]) -> Tuple[float, float]:
    times: List[float] = []
    peak_kb = 0.0

    for trial in range(3):
        if trial == 0:
            tracemalloc.start()
        start = time.perf_counter()

        sorted_courses = merge_sort_courses(data, mode="code")
        hits = sum(1 for code in codes if binary_course_search(sorted_courses, code) is not None)

        elapsed_ms = (time.perf_counter() - start) * 1000
        if trial == 0:
            _, peak = tracemalloc.get_traced_memory()
            peak_kb = peak / 1024
            tracemalloc.stop()

        if hits != len(codes):
            raise RuntimeError("Merge Sort + 二分搜尋壓測查詢結果不完整")
        times.append(elapsed_ms)

    return median_3(times), peak_kb


def measure_bst_queries(data: List[Course], query_count: int = 100) -> Tuple[float, float, int]:
    fixed_grid = [[False] * 11 for _ in range(6)]
    fixed_grid[4][6] = True
    fixed_grid[4][7] = True

    tracemalloc.start()
    build_start = time.perf_counter()
    bst = CourseScheduleBST()
    for course in data:
        bst.insert(course)
    build_ms = (time.perf_counter() - build_start) * 1000
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    q_start = time.perf_counter()
    last_visited = 0
    for _ in range(query_count):
        _, last_visited = bst.query(3, 5, 8, None, fixed_grid)
    query_ms = (time.perf_counter() - q_start) * 1000

    return build_ms, query_ms, last_visited


def run_benchmark(n: int) -> None:
    print(f"\n=== {n:,} 筆資料規模基準壓測（建索引 + 逐筆查找，三次中位數）===")
    data, codes = make_mock_courses(n)

    good_ms, good_chain, good_probes, good_mem = measure_hash(
        data, codes, lambda: CourseHashTable(capacity=16, allow_rehash=True)
    )
    bad_ms, bad_chain, bad_probes, bad_mem = measure_hash(
        data, codes, lambda: CourseHashTable(capacity=4, allow_rehash=False)
    )
    sort_ms, sort_mem = measure_merge_sort_binary_search(data, codes)
    dict_ms, dict_mem = measure_builtin_dict(data, codes)
    bst_build_ms, bst_query_ms, bst_visited = measure_bst_queries(data, query_count=100)

    print(f"{'方法':<22} | {'耗時 (ms)':>10} | {'峰值記憶體 (KB)':>15} | 備註")
    print("-" * 82)
    print(f"{'正常擴容 Hash':<20} | {good_ms:>10.2f} | {good_mem:>15.1f} | 最大鏈 {good_chain}, 平均比對 {good_probes:.1f} 次")
    print(f"{'固定 4 桶退化 Hash':<18} | {bad_ms:>10.2f} | {bad_mem:>15.1f} | 最大鏈 {bad_chain}, 平均比對 {bad_probes:.1f} 次")
    print(f"{'Merge Sort + 二分搜尋':<19} | {sort_ms:>10.2f} | {sort_mem:>15.1f} | 穩定排序，不依賴內建 sort")
    print(f"{'Python 內建 dict':<20} | {dict_ms:>10.2f} | {dict_mem:>15.1f} | 對照組（C 實作）")

    ratio = bad_ms / good_ms if good_ms > 0 else 0.0
    print(f"\n  - 退化比對：固定 4 桶耗時約為正常擴容的 {ratio:.1f} 倍")
    print(f"  - AVL 區間樹 (CourseScheduleBST)：建樹 {bst_build_ms:.2f} ms｜100 次區間查詢 {bst_query_ms:.2f} ms（單次走訪 {bst_visited} 節點）")


if __name__ == "__main__":
    for size in (1000, 5000):
        run_benchmark(size)
