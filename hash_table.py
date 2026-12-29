from __future__ import annotations
from typing import Optional
from models import Course


class HashNode:
    def __init__(self, key: str, course: Course, next_node: Optional[HashNode] = None) -> None:
        self.key = key
        self.course = course
        self.next = next_node


class CourseHashTable:
    """自製雜湊表：Separate Chaining + 動態兩倍 Rehash"""

    def __init__(self, capacity: int = 16, allow_rehash: bool = True) -> None:
        self.capacity = capacity
        self.allow_rehash = allow_rehash
        self.size = 0
        self.rehash_count = 0
        self.last_probes = 0
        self.buckets = [None] * capacity

    def _hash(self, key: str) -> int:
        h = 0
        for ch in key:
            h = (h * 31 + ord(ch)) % self.capacity
        return h

    def _rehash(self) -> None:
        old_buckets = self.buckets
        self.capacity *= 2
        self.buckets = [None] * self.capacity
        self.size = 0
        self.rehash_count += 1
        for head in old_buckets:
            curr = head
            while curr is not None:
                self.insert(curr.course)
                curr = curr.next

    def insert(self, course: Course) -> None:
        if self.allow_rehash and (self.size + 1) / self.capacity > 0.75:
            self._rehash()
        idx = self._hash(course.code)
        curr = self.buckets[idx]
        while curr is not None:
            if curr.key == course.code:
                curr.course = course
                return
            curr = curr.next
        self.buckets[idx] = HashNode(course.code, course, self.buckets[idx])
        self.size += 1

    def search(self, code: str) -> Optional[Course]:
        idx = self._hash(code)
        curr = self.buckets[idx]
        probes = 0
        while curr is not None:
            probes += 1
            if curr.key == code:
                self.last_probes = probes
                return curr.course
            curr = curr.next
        self.last_probes = probes
        return None

    def delete(self, code: str) -> Optional[Course]:
        idx = self._hash(code)
        curr = self.buckets[idx]
        prev = None
        while curr is not None:
            if curr.key == code:
                if prev is None:
                    self.buckets[idx] = curr.next
                else:
                    prev.next = curr.next
                self.size -= 1
                return curr.course
            prev = curr
            curr = curr.next
        return None

    def max_chain(self) -> int:
        max_len = 0
        for head in self.buckets:
            length = 0
            curr = head
            while curr is not None:
                length += 1
                curr = curr.next
            if length > max_len:
                max_len = length
        return max_len
