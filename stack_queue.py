from __future__ import annotations
from typing import Any, Dict, List, Optional
from models import Course


class LinkNode:
    def __init__(self, data: Any, next_node: Optional[LinkNode] = None) -> None:
        self.data = data
        self.next = next_node


class ActionStack:
    """自製 LIFO Stack：紀錄加退選操作供線性復原"""

    def __init__(self) -> None:
        self.top: Optional[LinkNode] = None
        self.size = 0

    def push(self, action_type: str, course: Course) -> None:
        self.top = LinkNode({"type": action_type, "course": course}, self.top)
        self.size += 1

    def pop(self) -> Optional[Dict[str, Any]]:
        if self.top is None:
            return None
        val = self.top.data
        self.top = self.top.next
        self.size -= 1
        return val


class WaitlistQueue:
    """自製鏈結式 FIFO Queue：課程候補排隊與遞補"""

    def __init__(self, code: str) -> None:
        self.code = code
        self.front: Optional[LinkNode] = None
        self.rear: Optional[LinkNode] = None
        self.size = 0

    def has_id(self, user_id: str) -> bool:
        curr = self.front
        while curr is not None:
            if curr.data["id"] == user_id:
                return True
            curr = curr.next
        return False

    def enqueue(self, user_id: str, name: str) -> int:
        if self.has_id(user_id):
            return -1
        node = LinkNode({"id": user_id, "name": name})
        if self.rear is None:
            self.front = self.rear = node
        else:
            self.rear.next = node
            self.rear = node
        self.size += 1
        return self.size

    def remove(self, user_id: str) -> bool:
        prev = None
        curr = self.front
        while curr is not None and curr.data["id"] != user_id:
            prev = curr
            curr = curr.next
        if curr is None:
            return False
        if prev is None:
            self.front = curr.next
        else:
            prev.next = curr.next
        if self.rear is curr:
            self.rear = prev
        self.size -= 1
        return True

    def dequeue(self) -> Optional[Dict[str, str]]:
        if self.front is None:
            return None
        info = self.front.data
        self.front = self.front.next
        if self.front is None:
            self.rear = None
        self.size -= 1
        return info

    def to_list(self) -> List[Dict[str, str]]:
        res: List[Dict[str, str]] = []
        curr = self.front
        while curr is not None:
            res.append(curr.data)
            curr = curr.next
        return res
