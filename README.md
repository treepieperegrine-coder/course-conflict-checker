# 課程與活動衝堂檢查系統 (Course Conflict Checker)

資料結構期末專題（**第十二組**）。本系統涵蓋選課情境中的查詢、衝堂偵測、課表排序輸出、個人已選清單、操作復原／候補遞補與空堂搜尋六大功能。核心資料結構皆以 Python 自主實作，不依賴外部套件，僅將 Python 內建容器作為雙規模（1,000 / 5,000 筆）基準壓測的效能對照組。

## 線上展示 (Demo)

* **網頁互動版 (GitHub Pages)**：[https://treepieperegrine-coder.github.io/course-conflict-checker/](https://treepieperegrine-coder.github.io/course-conflict-checker/)
* **專案原始碼**：[https://github.com/treepieperegrine-coder/course-conflict-checker](https://github.com/treepieperegrine-coder/course-conflict-checker)

---

## 組員分工與六大核心模組

| 模組 | 負責人 | 負責檔案 | 選用資料結構與演算法 |
| :--- | :--- | :--- | :--- |
| 模組一：課程與活動資料庫 | 徐權 | `hash_table.py` | Universal Hashing + Separate Chaining（$\alpha \ge 0.75$ 兩倍 Rehash） |
| 模組二：衝堂偵測引擎 | 陳欣喻 | `graph_engine.py` | 鄰接串列區間衝突圖 + DSATUR 動態飽和度著色 |
| 模組三：課表排序與輸出模組 | 徐鴻鈞 | `sort_module.py` | 穩定型 Merge Sort（搭小區段 Insertion Sort） |
| 模組四：個人已選清單模組 | 蔡駿宏 | `linked_list.py` | 哨兵頭尾雙向 Linked List |
| 模組五：操作復原／候補機制 | 黃嵩育 | `stack_queue.py` | 線性 Undo Stack ／ 哨兵 FIFO Queue |
| 模組六：空堂時段搜尋模組 | 江竑憲 | `bst_schedule.py` | 擴充 `max_end` 區間屬性之 AVL 樹 |

> **其他協作項目**：`models.py` 定義統一資料規格；`main.py` 與 `README.md` 由組員 2 彙整；`benchmark.py` 由組員 1、3 負責。

---

## 系統架構與資料流

```mermaid
flowchart TD
    Input["開課資料 / 使用者操作<br/>(匯入 1,000~5,000 筆課程、加退選)"]
    Output["最終課表輸出<br/>(多鍵值排序與建議清單)"]

    subgraph System["課程與活動衝堂檢查系統（六大核心模組）"]
        M1["<b>模組一：課程與活動資料庫</b><br/>Universal Hashing + Separate Chaining<br/>負責人：徐權"]
        M6["<b>模組六：空堂時段搜尋模組</b><br/>AVL 樹（擴充 max_end 區間屬性）<br/>負責人：江竑憲"]
        M2["<b>模組二：衝堂偵測引擎</b><br/>鄰接串列區間衝突圖 + DSATUR<br/>負責人：陳欣喻"]
        M4["<b>模組四：個人已選清單模組</b><br/>哨兵頭尾雙向 Linked List<br/>負責人：蔡駿宏"]
        M5["<b>模組五：操作復原／候補機制</b><br/>線性 Undo Stack ／ 哨兵 FIFO Queue<br/>負責人：黃嵩育"]
        M3["<b>模組三：課表排序與輸出模組</b><br/>穩定型 Merge Sort（搭小區段 Insertion Sort）<br/>負責人：徐鴻鈞"]
    end

    Input -->|"建立/查詢課程資料 O(1)"| M1
    M1 -->|"依開始時間建樹"| M6
    M1 -->|"提供課程時間區間"| M2
    M6 -->|"回傳可用空堂時段"| M2

    Input -->|"加選／退選請求"| M2
    M2 -->|"無衝堂核准加入"| M4
    M2 -.->|"衝堂或額滿：排入候補"| M5
    M4 <-->|"加退選紀錄 / 逆序復原"| M5
    M5 -->|"名額釋出：依序遞補檢核"| M2

    M4 -->|"已選課程清單"| M3
    M2 -->|"DSATUR 無衝突排課建議"| M3
    M3 --> Output

    classDef module fill:#f0f4ff,stroke:#3b5bdb,stroke-width:1.5px,color:#1a1a1a;
    classDef io fill:#fff4e6,stroke:#e67700,stroke-width:1.5px,color:#1a1a1a;
    class M1,M2,M3,M4,M5,M6 module;
    class Input,Output io;
