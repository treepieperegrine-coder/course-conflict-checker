from __future__ import annotations
from typing import List, Optional, Tuple
from models import Course


class EdgeNode:
    def __init__(self, idx: int, reason: str, next_node: Optional[EdgeNode] = None) -> None:
        self.idx = idx
        self.reason = reason
        self.next = next_node


class VertexNode:
    def __init__(self, course: Course) -> None:
        self.course = course
        self.head: Optional[EdgeNode] = None


class ConflictGraph:
    """自製鄰接串列衝突圖（含時段重疊與跨校區趕課邊）"""

    def __init__(self) -> None:
        self.vertices: List[VertexNode] = []

    def _index_of(self, code: str) -> int:
        for i, v in enumerate(self.vertices):
            if v.course.code == code:
                return i
        return -1

    def add_node(self, course: Course) -> None:
        if self._index_of(course.code) != -1:
            return
        idx = len(self.vertices)
        self.vertices.append(VertexNode(course))
        for i in range(idx):
            other = self.vertices[i].course
            if other.overlaps_with(course):
                self.vertices[idx].head = EdgeNode(i, "時段重疊", self.vertices[idx].head)
                self.vertices[i].head = EdgeNode(idx, "時段重疊", self.vertices[i].head)
            elif other.commute_conflict_with(course):
                self.vertices[idx].head = EdgeNode(i, "跨校區趕課", self.vertices[idx].head)
                self.vertices[i].head = EdgeNode(idx, "跨校區趕課", self.vertices[i].head)

    def get_neighbors(self, code: str) -> List[Tuple[Course, str]]:
        u = self._index_of(code)
        if u == -1:
            return []
        res: List[Tuple[Course, str]] = []
        curr = self.vertices[u].head
        while curr is not None:
            res.append((self.vertices[curr.idx].course, curr.reason))
            curr = curr.next
        return res

    def recommend_safe(
        self,
        enrolled_codes: List[str],
        fixed_grid: Optional[List[List[bool]]] = None,
    ) -> List[Course]:
        n = len(self.vertices)
        blocked = [False] * n
        for code in enrolled_codes:
            u = self._index_of(code)
            if u != -1:
                blocked[u] = True
                curr = self.vertices[u].head
                while curr is not None:
                    blocked[curr.idx] = True
                    curr = curr.next

        safe: List[Course] = []
        for i in range(n):
            c = self.vertices[i].course
            overlaps_fixed = False
            if fixed_grid is not None:
                for p in c.periods:
                    if fixed_grid[c.day][p]:
                        overlaps_fixed = True
                        break
            if not blocked[i] and not overlaps_fixed and not c.is_full():
                safe.append(c)
        return safe
