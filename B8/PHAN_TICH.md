# Phân tích và thiết kế: tốc độ bốc dỡ Gemadept

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem hàng chờ cập bến** | Không cần nhập thêm | Danh sách `1. GMD01 \| 340 container` ... | Hàng chờ rỗng: `Chưa có tàu nào` |
| **2. Thêm tàu** | `code` (`str`), `count_text` (`str`) | `Đã thêm <MÃ>` | Sai mã (`GMD` + 2 chữ số): `Lỗi: Mã tàu phải có dạng GMD và 2 chữ số`; trùng mã: `Lỗi: Mã tàu đã có: <MÃ>`; số container ngoài `1..5000`: `Lỗi: Số container phải là số nguyên từ 1 đến 5000` |
| **3. Chọn giải pháp** | `which` (`str`: `"1"` hoặc `"2"`) | `Đang dùng giải pháp <1 hoặc 2>` | Khác `"1"`, `"2"`: `Lỗi: Giải pháp phải là 1 hoặc 2` |
| **4. Tìm tốc độ nhỏ nhất** | `hours_text` (`str`, nguyên `1..10000`) | `Tốc độ nhỏ nhất: <speed> container/giờ, tổng <tổng>/<hours> giờ (Giải pháp <w>: <checks> lần kiểm tra)` | Giờ ngoài `1..10000`: `Lỗi: Số giờ phải là số nguyên từ 1 đến 10000`; hàng chờ rỗng: `Lỗi: Chưa có tàu nào`; `hours < len(ships)`: `Lỗi: Không thể xong <n> tàu trong <hours> giờ` |
| **5. Đo so sánh hai giải pháp** | Không cần nhập thêm (`sizes = (100, 200, 400)`) | Bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms) \| kiểm tra 1 \| kiểm tra 2` | Không có bẫy nhập liệu |
| **6. Thoát** | Không cần nhập thêm | `Tạm biệt!` và kết thúc | Nhập menu khác `1..6`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

---

## 2. Luồng chương trình

1. Khởi tạo `ships = make_ships()`, `which = "2"`, `find_fn = choose("2")` (`min_speed_v2`).
2. Lặp `while True`:
   - In menu (`show_menu()`), đọc `choice = input("Chọn chức năng (1-6): ").strip()`.
   - Trong `try ... except ValueError as err`:
     - `choice == "1"`: in danh sách tàu đang chờ.
     - `choice == "2"`: đọc `code`, `count_text`, gọi `add_ship(...)` và in `Đã thêm <MÃ>`.
     - `choice == "3"`: in menu phụ, đọc `new_which`, cập nhật `find_fn = choose(new_which)`, in `Đang dùng giải pháp <which>`.
     - `choice == "4"`: đọc `hours = check_hours(...)`, gọi `find_fn(ships, hours)` lấy `(speed, checks)` và in kết quả.
     - `choice == "5"`: gọi `benchmark()` và in bảng so sánh.
     - `choice == "6"`: in `Tạm biệt!` và `break`.
     - Khác `1..6`: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.`.
   - Khi có `ValueError`, in `Lỗi: <err>` và quay lại menu.

---

## 3. Hai giải pháp: ý tưởng, tính đơn điệu, mã giả

- **Tính đơn điệu**: Với mỗi tàu có `c` container, số giờ cần là `ceil(c / speed)`. Khi `speed` tăng lên, `hours_needed(ships, speed)` **chỉ giảm hoặc giữ nguyên** (không bao giờ tăng). Tốc độ tối đa cần xét là `max_count` (tốc độ lớn nhất của một tàu, khi đó mỗi tàu chỉ mất đúng 1 giờ).

### Giải pháp 1 (`min_speed_v1` — Thử lần lượt)
- **Ý tưởng**: Thử lần lượt `speed = 1, 2, 3, ...`; tốc độ đầu tiên thỏa `hours_needed(ships, speed) <= hours` chính là tốc độ nhỏ nhất.
- **Mã giả**:
  ```text
  check_feasible(ships, hours)
  speed = 1
  Lặp vô hạn:
      Nếu hours_needed(ships, speed) <= hours: trả về (speed, checks)
      speed += 1
  ```

### Giải pháp 2 (`min_speed_v2` — Tìm kiếm nhị phân trên đáp án)
- **Ý tưởng**: Tìm kiếm nhị phân trên đoạn `[1, max_count]` để tìm `speed` nhỏ nhất thỏa `hours_needed(ships, speed) <= hours`.
- **Mã giả**:
  ```text
  check_feasible(ships, hours)
  lo = 1, hi = max(count), best = hi
  Trong khi lo <= hi:
      mid = (lo + hi) // 2
      Nếu hours_needed(ships, mid) <= hours:
          best = mid; hi = mid - 1
      Ngược lại:
          lo = mid + 1
  Trả về (best, checks)
  ```

---

## 4. Giải pháp 2: bất biến, chạy tay 20 giờ

- **Câu bất biến**: Tại đầu mỗi vòng lặp, mọi tốc độ `< lo` đều **không kịp** (`hours_needed > hours`), còn `best` luôn là tốc độ nhỏ nhất **đã biết là kịp** trong đoạn đã kiểm tra bên phải.
- **Chạy tay với 5 tàu mẫu** `[340, 125, 610, 90, 455]` và `hours = 20` (`lo = 1`, `hi = 610`, `best = 610`):

| Vòng | `lo` | `hi` | `mid` | `hours_needed(mid)` | Quyết định |
|---|---|---|---|---|---|
| 1 | `1` | `610` | `305` | `8` (`<= 20`) | `best = 305`, `hi = 304` |
| 2 | `1` | `304` | `152` | `13` (`<= 20`) | `best = 152`, `hi = 151` |
| 3 | `1` | `151` | `76` | `24` (`> 20`) | `lo = 77` |
| 4 | `77` | `151` | `114` | `16` (`<= 20`) | `best = 114`, `hi = 113` |
| 5 | `77` | `113` | `95` | `19` (`<= 20`) | `best = 95`, `hi = 94` |
| 6 | `77` | `94` | `85` | `22` (`> 20`) | `lo = 86` |
| 7 | `86` | `94` | `90` | `20` (`<= 20`) | `best = 90`, `hi = 89` |
| 8 | `86` | `89` | `87` | `22` (`> 20`) | `lo = 88` |
| 9 | `88` | `89` | `88` | `21` (`> 20`) | `lo = 89` |
| 10 | `89` | `89` | `89` | `21` (`> 20`) | `lo = 90` (dừng vì `lo > hi`) |

Kết quả: `(90, 10)`.

---

## 5. So sánh 5 tiêu chí và số đo

| Tiêu chí | Giải pháp 1 (`min_speed_v1`) | Giải pháp 2 (`min_speed_v2`) |
|---|---|---|
| **1. Độ phức tạp thời gian** | $O(n \cdot M)$ (tối đa $M = \max \text{count}$) | $O(n \log M)$ |
| **2. Bộ nhớ phụ** | $O(1)$ | $O(1)$ |
| **3. Số đo (`n = 400`, `hours = 1200`)** | `64.7 ms` (`941` lần kiểm tra) | `0.9 ms` (`12` lần kiểm tra — nhanh hơn ~72 lần) |
| **4. Độ dễ đọc & bảo trì** | Rất đơn giản (1 vòng lặp tăng dần) | Ngắn gọn, dễ hiểu, dễ bảo trì |
| **5. Phù hợp bối cảnh** | Chậm khi `100.000` tàu và tốc độ cần tìm lớn | Rất phù hợp: `100.000` tàu chỉ tốn $\le 13$ lần kiểm tra (`< 3s`) |

### Bảng số đo thực tế (`benchmark((100, 200, 400))`)

| n | giải pháp 1 (ms) | giải pháp 2 (ms) | kiểm tra 1 | kiểm tra 2 |
|---|---|---|---|---|
| 100 | 16.9 | 0.3 | 894 | 13 |
| 200 | 30.1 | 0.5 | 876 | 13 |
| 400 | 64.7 | 0.9 | 941 | 12 |

Phiên bản Python, máy đo: Python 3.14.5 (64-bit) trên Windows.

---

## 6. Lựa chọn

Chọn **Giải pháp 2 (`min_speed_v2`)** vì cùng cho kết quả chính xác như giải pháp 1 nhưng giảm số lần gọi `hours_needed` từ hàng trăm/nghìn lần ($O(M)$) xuống tối đa $\lceil \log_2 M \rceil \le 13$ lần ($O(\log M)$), giúp chạy mượt kể cả khi cảng có `100.000` tàu.
