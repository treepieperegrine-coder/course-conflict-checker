from __future__ import annotations
from typing import List, Optional, Tuple
from models import Course


class BSTNode:
    def __init__(self, course: Course) -> None:
        self.course = course
        self.left: Optional[BSTNode] = None
        self.right: Optional[BSTNode] = None
        self.height = 1
        self.max_end = course.end_period  # 區間剪枝輔助屬性


class CourseScheduleBST:
    """自製 AVL 樹（擴充 max_end 區間屬性防退化與剪枝搜尋）"""

    def __init__(self) -> None:
        self.root: Optional[BSTNode] = None

    def _height(self, node: Optional[BSTNode]) -> int:
        return node.height if node is not None else 0

    def _max_end(self, node: Optional[BSTNode]) -> int:
        return node.max_end if node is not None else -1

    def _update(self, node: BSTNode) -> None:
        node.height = 1 + max(self._height(node.left), self._height(node.right))
        node.max_end = max(
            node.course.end_period,
            self._max_end(node.left),
            self._max_end(node.right),
        )

    def _balance(self, node: BSTNode) -> int:
        return self._height(node.left) - self._height(node.right)

    def _rotate_right(self, y: BSTNode) -> BSTNode:
        x = y.left
        t2 = x.right
        x.right = y
        y.left = t2
        self._update(y)
        self._update(x)
        return x

    def _rotate_left(self, x: BSTNode) -> BSTNode:
        y = x.right
        t2 = y.left
        y.left = x
        x.right = t2
        self._update(x)
        self._update(y)
        return y

    def _cmp(self, a: Course, b: Course) -> int:
        if a.day != b.day:
            return a.day - b.day
        if a.start_period != b.start_period:
            return a.start_period - b.start_period
        return -1 if a.code < b.code else (1 if a.code > b.code else 0)

    def insert(self, course: Course) -> None:
        self.root = self._ins(self.root, course)

    def _ins(self, node: Optional[BSTNode], course: Course) -> BSTNode:
        if node is None:
            return BSTNode(course)
        cmp_val = self._cmp(course, node.course)
        if cmp_val < 0:
            node.left = self._ins(node.left, course)
        elif cmp_val > 0:
            node.right = self._ins(node.right, course)
        else:
            node.course = course
            self._update(node)
            return node

        self._update(node)
        bal = self._balance(node)
        if bal > 1 and self._cmp(course, node.left.course) < 0:
            return self._rotate_right(node)
        if bal < -1 and self._cmp(course, node.right.course) > 0:
            return self._rotate_left(node)
        if bal > 1 and self._cmp(course, node.left.course) > 0:
            node.left = self._rotate_left(node.left)
            return self._rotate_right(node)
        if bal < -1 and self._cmp(course, node.right.course) < 0:
            node.right = self._rotate_right(node.right)
            return self._rotate_left(node)
        return node

    def query(
        self,
        day: int,
        start_p: int,
        end_p: int,
        enrolled_ll=None,
        fixed_grid: Optional[List[List[bool]]] = None,
    ) -> Tuple[List[Course], int]:
        found: List[Course] = []
        visited = [0]
        self._dfs(self.root, day, start_p, end_p, enrolled_ll, fixed_grid, found, visited)
        return found, visited[0]

    def _dfs(
        self,
        node: Optional[BSTNode],
        day: int,
        start_p: int,
        end_p: int,
        enrolled_ll,
        fixed_grid: Optional[List[List[bool]]],
        found: List[Course],
        visited: List[int],
    ) -> None:
        if node is None:
            return
        visited[0] += 1
        c = node.course

        if c.day > day or (c.day == day and c.start_period > end_p):
            self._dfs(node.left, day, start_p, end_p, enrolled_ll, fixed_grid, found, visited)
            return
        if c.day < day:
            self._dfs(node.right, day, start_p, end_p, enrolled_ll, fixed_grid, found, visited)
            return

        self._dfs(node.left, day, start_p, end_p, enrolled_ll, fixed_grid, found, visited)
        if c.day == day and c.start_period >= start_p and c.end_period <= end_p:
            conflict = enrolled_ll.find_conflict(c) if enrolled_ll is not None else None
            overlaps_fixed = False
            if fixed_grid is not None:
                for p in c.periods:
                    if fixed_grid[c.day][p]:
                        overlaps_fixed = True
                        break
            if conflict is None and not overlaps_fixed:
                found.append(c)
        self._dfs(node.right, day, start_p, end_p, enrolled_ll, fixed_grid, found, visited)
