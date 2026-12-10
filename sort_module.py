# 課表排序（自製 Merge / Quick Sort）
from dataclasses import dataclass
from typing import List, Dict, Tuple

# 1. 定義資料結構
@dataclass
class CourseSection:
    course_id: str      # 課程代碼 (如 CS101)
    name: str           # 課程名稱
    section: str        # 班別 (如 A班, B班)
    credits: int        # 學分數
    rating: float       # 教師評價 (1.0 ~ 5.0)
    # 上課時間: List of (星期 1~5, 節次 1~10)，第1節代表早八 (08:00)
    schedule: List[Tuple[int, int]] 

class ScheduleRanker:
    def __init__(self, max_credits: int = 12, weights: Dict[str, float] = None):
        self.max_credits = max_credits
        # 軟限制權重設定（可由前端使用者調整）
        self.weights = weights or {
            "rating": 10.0,        # 教師評價加分權重
            "no_early_8am": 5.0,   # 避開第1節(早八)的獎勵
            "gap_penalty": -3.0,   # 同一天內「中間空堂」的扣分
            "credit_fill": 2.0     # 接近學分上限的獎勵
        }
        self.valid_schedules = []

    def _has_conflict(self, current_schedule: List[CourseSection], new_course: CourseSection) -> bool:
        """硬限制檢查：時間是否衝突"""
        occupied_slots = set()
        for course in current_schedule:
            for slot in course.schedule:
                occupied_slots.add(slot)
        
        for slot in new_course.schedule:
            if slot in occupied_slots:
                return True
        return False

    def generate_all_valid(self, grouped_courses: List[List[CourseSection]]):
        """
        核心演算法：回溯法 (Backtracking)
        grouped_courses: 將同一門課的不同班別分組，每組最多選一個班別（或不選）
        """
        self.valid_schedules = []
        
        def backtrack(index: int, current_list: List[CourseSection], current_credits: int):
            # 終止條件：所有候選課程組都已考慮完畢
            if index == len(grouped_courses):
                if current_list: # 至少選一門課
                    self.valid_schedules.append(list(current_list))
                return

            # 選項 A：不選這門課（直接跳下一組）
            backtrack(index + 1, current_list, current_credits)

            # 選項 B：嘗試選這門課的其中一個班別
            for section in grouped_courses[index]:
                # 剪枝 (Pruning)：超過學分上限 或 時間衝堂，直接跳過
                if current_credits + section.credits <= self.max_credits:
                    if not self._has_conflict(current_list, section):
                        current_list.append(section)
                        backtrack(index + 1, current_list, current_credits + section.credits)
                        current_list.pop() # 回溯

        backtrack(0, [], 0)

    def _evaluate_score(self, schedule: List[CourseSection]) -> Tuple[float, Dict]:
        """啟發式評分函數 (Heuristic Scoring)"""
        score = 0.0
        
        # 1. 教師評價與學分計算
        total_rating = sum(c.rating for c in schedule)
        total_credits = sum(c.credits for c in schedule)
        score += (total_rating / len(schedule)) * self.weights["rating"]
        score += total_credits * self.weights["credit_fill"]

        # 整理每天的上課節次
        daily_periods: Dict[int, List[int]] = {d: [] for d in range(1, 6)}
        early_8am_count = 0

        for course in schedule:
            for day, period in course.schedule:
                daily_periods[day].append(period)
                if period == 1: # 第1節為早八
                    early_8am_count += 1

        # 2. 避開早八獎勵（沒有早八的課程越多越高分）
        total_classes = sum(len(p) for p in daily_periods.values())
        non_8am_classes = total_classes - early_8am_count
        score += non_8am_classes * self.weights["no_early_8am"]

        # 3. 計算空堂懲罰 (例如：第2節有課、第5節有課，中間空了3、4兩節)
        total_gaps = 0
        for day, periods in daily_periods.items():
            if len(periods) > 1:
                periods.sort()
                # 當天最後一節 - 第一節 + 1 - 實際上課節數 = 空堂數
                gaps = (periods[-1] - periods[0] + 1) - len(periods)
                total_gaps += gaps
        
        score += total_gaps * self.weights["gap_penalty"]

        details = {
            "total_credits": total_credits,
            "avg_rating": round(total_rating / len(schedule), 2),
            "early_8am_count": early_8am_count,
            "total_gaps": total_gaps
        }
        return round(score, 2), details

    def get_ranked_schedules(self, top_k: int = 3):
        """計算所有合法課表分數並進行排序"""
        scored_results = []
        for sch in self.valid_schedules:
            score, details = self._evaluate_score(sch)
            scored_results.append({
                "score": score,
                "details": details,
                "courses": sch
            })
        
        # 依照總分由高到低排序
        scored_results.sort(key=lambda x: x["score"], reverse=True)
        return scored_results[:top_k]

# ================= 測試資料與執行 =================
if __name__ == "__main__":
    # 模擬學生放入購物車的候選課程（同一門課可能有不同時段/老師）
    candidate_courses = [
        # 必修：資料結構 (兩個班別可選)
        [
            CourseSection("CS201", "資料結構", "A班(王教授)", 3, 4.8, [(1, 1), (1, 2), (3, 2)]), # 有早八
            CourseSection("CS201", "資料結構", "B班(李教授)", 3, 4.2, [(2, 3), (2, 4), (4, 3)])  # 無早八
        ],
        # 必修：演算法
        [
            CourseSection("CS202", "演算法", "A班(張教授)", 3, 4.5, [(2, 6), (2, 7), (4, 4)])
        ],
        # 選修：人工智慧導論
        [
            CourseSection("CS301", "人工智慧", "A班(陳教授)", 3, 4.9, [(1, 3), (1, 4), (3, 3)])
        ],
        # 通識：心理學與生活 (兩個時段可選)
        [
            CourseSection("GE105", "心理學", "A班(林教授)", 2, 4.7, [(2, 5), (4, 5)]),
            CourseSection("GE105", "心理學", "B班(周教授)", 2, 3.9, [(5, 2), (5, 3)])
        ]
    ]

    # 初始化排序器 (學分上限 11 學分)
    ranker = ScheduleRanker(max_credits=11)
    ranker.generate_all_valid(candidate_courses)
    top_schedules = ranker.get_ranked_schedules(top_k=3)

    print(f"共找到 {len(ranker.valid_schedules)} 種不衝堂的合法課表組合，以下為前 3 名推薦：\n")
    for idx, item in enumerate(top_schedules, 1):
        print(f"=== 第 {idx} 名 (綜合評分: {item['score']}) ===")
        print(f"指標數據: 總學分={item['details']['total_credits']}, "
              f"平均評價={item['details']['avg_rating']}, "
              f"早八堂數={item['details']['early_8am_count']}, "
              f"總空堂數={item['details']['total_gaps']}")
        for c in item['courses']:
            print(f"  - [{c.course_id}] {c.name} {c.section} ({c.credits}學分) | 時段: {c.schedule}")
        print()
