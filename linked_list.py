from __future__ import annotations
from typing import List, Optional, Tuple
from models import Course


class ListNode:
    def __init__(
        self,
        course: Optional[Course] = None,
        prev_node: Optional[ListNode] = None,
        next_node: Optional[ListNode] = None,
    ) -> None:
        self.course = course
        self.prev = prev_node
        self.next = next_node


class EnrolledLinkedList:
    """自製含哨兵頭尾之雙向 Linked List"""

    def __init__(self) -> None:
        self.head = ListNode(None)  # 哨兵頭
        self.tail = ListNode(None)  # 哨兵尾
        self.head.next = self.tail
        self.tail.prev = self.head
        self.count = 0

    def search(self, code: str) -> Optional[Course]:
        curr = self.head.next
        while curr is not self.tail:
            if curr.course is not None and curr.course.code == code:
                return curr.course
            curr = curr.next
        return None

    def insert_tail(self, course: Course) -> bool:
        if self.search(course.code) is not None:
            return False
        prev_node = self.tail.prev
        node = ListNode(course, prev_node=prev_node, next_node=self.tail)
        prev_node.next = node
        self.tail.prev = node
        self.count += 1
        return True

    def delete(self, code: str) -> Optional[Course]:
        curr = self.head.next
        while curr is not self.tail:
            if curr.course is not None and curr.course.code == code:
                curr.prev.next = curr.next
                curr.next.prev = curr.prev
                self.count -= 1
                return curr.course
            curr = curr.next
        return None

    def find_conflict(self, candidate: Course) -> Optional[Tuple[Course, str]]:
        curr = self.head.next
        while curr is not self.tail:
            c = curr.course
            if c is not None:
                if c.overlaps_with(candidate):
                    return (c, "時段重疊")
                if c.commute_conflict_with(candidate):
                    return (c, f"跨校區趕課（{c.campus} ↔ {candidate.campus}）")
            curr = curr.next
        return None

    def to_list(self) -> List[Course]:
        res: List[Course] = []
        curr = self.head.next
        while curr is not self.tail:
            if curr.course is not None:
                res.append(curr.course)
            curr = curr.next
        return res

    def total_credits(self) -> int:
        total = 0
        curr = self.head.next
        while curr is not self.tail:
            if curr.course is not None:
                total += curr.course.credits
            curr = curr.next
        return total
