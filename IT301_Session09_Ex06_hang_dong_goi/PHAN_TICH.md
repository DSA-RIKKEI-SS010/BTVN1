# PHÂN TÍCH LỖI HÀNG CHỜ ĐÓNG GÓI (`PackingQueue`)

## 1. Chuỗi nút sau 3 lần `enqueue` (`TK101`, `TK102`, `TK103`) ở mã ban đầu & lý do `TK102` bị mất

Ở mã cũ, `enqueue` có nhánh `else` thiếu dòng `self.tail = node`:
```python
else:
    self.tail.next = node
    # thiếu: self.tail = node
```

Trạng thái con trỏ sau 3 lần `enqueue`:
- **Lần 1 (`TK101`)**: `tail` là `None` $ightarrow$ `head` và `tail` cùng trỏ tới nút `[TK101]`.
- **Lần 2 (`TK102`)**: `self.tail.next = node` nối `[TK101].next -> [TK102]`, nhưng `self.tail` **vẫn trỏ tới `[TK101]`**.
- **Lần 3 (`TK103`)**: `self.tail.next = node` ghi đè `[TK101].next` từ `[TK102]` sang `[TK103]`, và `self.tail` **vẫn trỏ tới `[TK101]`**.

Sơ đồ liên kết thực tế sau 3 lần `enqueue`:
```text
head ──► [TK101] ──► [TK103] ──► None
  ▲
 tail
          [TK102] ──► None   (bị ngắt liên kết / mồ côi, không còn ai trỏ tới)
```

- `head` trỏ tới `[TK101]`.
- `tail` vẫn trỏ tới `[TK101]` (lẽ ra phải trỏ tới `[TK103]`).
- Nút `[TK102]` bị **ghi đè con trỏ `.next` của `[TK101]`** ở lần `enqueue("TK103")`, nên không còn tham chiếu nào trỏ đến `[TK102]` — xem như biến mất khỏi hàng chờ. Khi gọi `dequeue()` lần 3, `head` chuyển sang `[TK103]` rồi thành `None`; nếu gọi tiếp lần nữa sẽ báo `IndexError("hàng đợi rỗng")` dù `_size` từng bị lệch hoặc gây mất đơn ngay từ đầu.

---

## 2. Sửa `enqueue`, lý do `peek()` trả sai đơn sau khi sửa `enqueue`, và sửa `peek()`

### Sửa `enqueue(order)`
Cập nhật `self.tail = node` ở nhánh `else` để `tail` luôn trỏ tới nút cuối mới thêm:
```python
def enqueue(self, order):
    node = Node(order)
    if self.tail is None:
        self.head = node
        self.tail = node
    else:
        self.tail.next = node
        self.tail = node
    self._size += 1
```

### Vì sao sau khi sửa `enqueue`, `peek()` lại trả sai đơn?
Mã cũ của `peek()` viết `return self.tail.value` thay vì `return self.head.value`. Khi `enqueue` đã sửa chuẩn, `tail` trỏ tới **đơn mới nhất ở cuối hàng** (`TK103`), còn đơn sẽ được đóng gói tiếp theo theo nguyên tắc FIFO phải nằm ở **đầu hàng** (`head`, tức `TK101`). Do đó `peek()` trả nhầm đơn cuối thay vì đơn đầu.

### Sửa `peek()`
```python
def peek(self):
    if self.head is None:
        raise IndexError("hàng đợi rỗng")
    return self.head.value
```

---

## 3. Chạy tay đoạn "hàng rỗng rồi thêm 2 đơn" sau khi sửa `enqueue` và `peek`

Giả sử hàng đang có `[TK101] -> [TK102] -> [TK103]` (`head` trỏ `[TK101]`, `tail` trỏ `[TK103]`, `_size = 3`):

1. **Lấy hết 3 đơn (`TK101`, `TK102`, `TK103`) bằng `dequeue()` (chưa sửa `dequeue`)**:
   - Lấy `TK101`: `head` trỏ `[TK102]`, `tail` trỏ `[TK103]`, `_size = 2`.
   - Lấy `TK102`: `head` trỏ `[TK103]`, `tail` trỏ `[TK103]`, `_size = 1`.
   - **Sau lần `dequeue` lấy `TK103`**:
     - `value = self.head.value` lấy `"TK103"`.
     - `self.head = self.head.next` $ightarrow$ **`head` trỏ tới `None`**.
     - Nếu không đưa `tail` về `None`, **`tail` vẫn trỏ tới nút `[TK103]` cũ** (nút đã bị lấy ra!).
     - `_size` giảm thành `0`.

2. **Lần `enqueue("TK104")` tiếp theo**:
   - Kiểm tra `if self.tail is None:` $ightarrow$ **Sai (`False`)**, vì `tail` vẫn đang trỏ tới nút `[TK103]` cũ (không phải `None`).
   - Nhánh `else` chạy: `self.tail.next = node` gắn `[TK104]` vào sau **nút `[TK103]` đã bị dequeue**, và `self.tail` cập nhật trỏ tới `[TK104]`.
   - Trong khi đó, **`self.head` vẫn là `None`**!
   - Hệ quả: `head` là `None` nên gọi `dequeue()` hoặc `peek()` sau đó sẽ báo `IndexError("hàng đợi rỗng")` dù `_size` tăng lên `1` (`TK104` bị mắc kẹt sau nút cũ và không thể lấy ra qua `head`).

---

## 4. Sửa `dequeue` & vì sao `enqueue` dựa vào `tail is None` để nhận biết hàng rỗng

### Sửa `dequeue()`
Khi `self.head` chuyển sang `None` (tức vừa lấy nút cuối cùng ra khỏi hàng), phải đặt `self.tail = None`:
```python
def dequeue(self):
    if self.head is None:
        raise IndexError("hàng đợi rỗng")
    value = self.head.value
    self.head = self.head.next
    if self.head is None:
        self.tail = None
    self._size -= 1
    return value
```

### Vì sao `enqueue` dựa vào `tail is None` để nhận biết hàng rỗng?
Trong hàng đợi cài bằng danh sách liên kết đơn có `head` và `tail`:
- Khi hàng rỗng, bất biến (invariant) đúng của cấu trúc dữ liệu là **cả `head` và `tail` đều bằng `None`**.
- `enqueue` thêm phần tử ở cuối danh sách thông qua `tail`. Nếu hàng đang có phần tử, `tail` trỏ tới nút cuối nên ta thực hiện `tail.next = node; tail = node`. Nếu hàng rỗng (`tail is None`), không có nút cuối nào để nối vào sau, nên nút mới phải trở thành cả `head` lẫn `tail`.
- Dùng `tail is None` (hoặc `head is None` khi bất biến luôn giữ đồng bộ) giúp phân biệt rõ trường hợp "khởi tạo chuỗi nút đầu tiên" với "nối tiếp vào đuôi chuỗi hiện có".

---

## 5. Độ phức tạp thời gian (Big-O) của 4 thao tác & khi không có `tail`

| Thao tác | Độ phức tạp (có `head` và `tail`) | Ghi chú |
| :--- | :---: | :--- |
| `enqueue(order)` | $O(1)$ | Truy cập trực tiếp `tail`, gắn nút mới và cập nhật con trỏ trong thời gian hằng số. |
| `dequeue()` | $O(1)$ | Truy cập trực tiếp `head`, dời `head = head.next` (và cập nhật `tail = None` nếu rỗng) trong thời gian hằng số. |
| `peek()` | $O(1)$ | Đọc `head.value` trực tiếp, không duyệt danh sách. |
| `size()` | $O(1)$ | Trả về thuộc tính `_size` đã lưu sẵn. |

- **Nếu không có `tail`**: thao tác `enqueue(order)` phải duyệt từ `head` đến hết chuỗi nút để tìm nút cuối cùng trước khi gắn nút mới, nên tốn **$O(n)$** (với $n$ là số phần tử hiện có trong hàng đợi).

---

## 6. Bốn bộ dữ liệu thử và kết quả mong đợi

1. **Hàng 1 đơn**:
   - Thao tác: `enqueue("TK01")`, `peek()`, `size()`, `dequeue()`, `size()`.
   - Kết quả mong đợi: `peek()` trả `"TK01"`, `size()` là `1`; sau `dequeue()` trả `"TK01"`, `size()` là `0`, `q.head is None` và `q.tail is None`.

2. **Lấy hết rồi thêm lại**:
   - Thao tác: `enqueue("TK101")`, `enqueue("TK102")`, `dequeue()` hai lần, rồi `enqueue("TK103")`, `enqueue("TK104")`, `peek()`, `dequeue()` hai lần, `size()`.
   - Kết quả mong đợi: hai lần `dequeue()` đầu trả `"TK101"`, `"TK102"`; sau khi thêm lại, `peek()` trả `"TK103"`, hai lần `dequeue()` sau trả `"TK103"`, `"TK104"`, `size()` là `0`.

3. **`peek` khi rỗng**:
   - Thao tác: gọi `peek()` trên hàng đợi mới tạo (hoặc trên hàng đợi đã `dequeue` hết đơn).
   - Kết quả mong đợi: ném ngoại lệ `IndexError` với thông báo `"hàng đợi rỗng"`.

4. **Thêm xen kẽ lấy**:
   - Thao tác: `enqueue("A")`, `enqueue("B")`, `dequeue()`, `peek()`, `enqueue("C")`, `dequeue()`, `dequeue()`, `size()`.
   - Kết quả mong đợi: `dequeue()` đầu trả `"A"`, `peek()` trả `"B"`, `enqueue("C")` thêm vào cuối, hai lần `dequeue()` tiếp theo trả `"B"` rồi `"C"`, `size()` là `0`.

---

## 7. Vì sao test kiểm tra `q.tail is None` ngay sau khi lấy hết dù kết quả `dequeue` lúc đó vẫn đúng?

Ngay cả khi `dequeue()` trả về đúng giá trị của phần tử cuối cùng và `_size` đã về `0`, nếu `q.tail` vẫn trỏ tới nút vừa lấy ra (thay vì `None`), cấu trúc dữ liệu đã rơi vào **trạng thái bất biến bị hỏng (broken invariant)**. Lỗi này chưa lộ ra ở lần `dequeue()` đó, nhưng sẽ gây ra bug nghiêm trọng ở lần `enqueue()` tiếp theo (như phân tích ở mục 3: nối nút mới vào nút cũ đã rời hàng trong khi `head` vẫn là `None`, khiến đơn mới không thể lấy ra). Kiểm tra `q.tail is None` giúp bắt lỗi trạng thái nội bộ ngay tại thời điểm phát sinh.
