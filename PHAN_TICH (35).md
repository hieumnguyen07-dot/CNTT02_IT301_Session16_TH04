# Phân tích và thiết kế: thứ tự lên máy bay Vietjet

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra / trả về khi hợp lệ | Thông báo trong các bẫy |
| --- | --- | --- | --- |
| Xem thứ tự lên máy bay (boarding_order + menu 1) | Danh sách passengers (list\[list\[str\]\]) | In từng dòng i. mã \| nhóm \| ghế; không sửa passengers | Danh sách rỗng: Không còn khách chờ |
| Check-in (check_in + menu 2) | ticket: str, group: str, seat: str | Trả MÃ\_HOA; in Đã check-in MÃ\_HOA; lưu dạng chuẩn | Mã sai: Lỗi: Mã vé phải có dạng VJ và 4 chữ số<br>Trùng mã: Lỗi: Hành khách đã check-in: mã<br>Nhóm sai: Lỗi: Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường<br>Ghế sai: Lỗi: Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F<br>Trùng ghế: Lỗi: Ghế ghế đã có người |
| Mời k khách (board + menu 3) | k_text: str | Xóa k khách đầu theo thứ tự lên máy bay; in Mời lên máy bay: mã1, mã2, ... | k không hợp lệ / ngoài \[1, n\]: Lỗi: Số khách phải từ 1 đến n |
| Thoát (menu 4) | Phím 4 | In Còn n khách chờ. Tạm biệt! và dừng vòng lặp | Chọn sai menu: Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4. |

### Phân tích các bẫy dữ liệu (Edge Cases)

* Bẫy 1 (Ba khóa xếp): Ưu tiên group_rank tăng dần (0 < 1 < 2), sau đó row giảm dần (40 về 1), cuối cùng seat_letter tăng dần (A đến F).
* Bẫy 2 (Viết khác kiểu): Chuẩn hóa .strip().upper() cho mã vé và ghế, khớp không phân biệt hoa thường cho nhóm (GROUPS), lưu bản chuẩn vào passengers.
* Bẫy 3 (Trùng): Kiểm tra trùng mã vé và trùng ghế sau khi đã chuẩn hóa (bắt cả 31f khi đã có 31F).
* Bẫy 4 (Mời quá số khách): Ép kiểu int an toàn (từ chối bool, chuỗi chữ, số <= 0 hoặc > len(passengers)); mời hết thì passengers thành \[\].
* Bẫy 5 (Bất biến khi xem & không dùng sort có sẵn): boarding_order() sao chép danh sách trước khi chạy Insertion sort; không dùng .sort() hay sorted().

## 2. Luồng chương trình

1. Khởi tạo passengers = make_passengers().
2. Lặp vô hạn:
   * Gọi show_menu(), đọc choice = input("Chọn chức năng (1-4): ").strip().
   * Nếu choice == "1": gọi order = boarding_order(passengers); nếu rỗng in Không còn khách chờ, ngược lại in từng dòng đánh số.
   * Nếu choice == "2": đọc ticket, group, seat; gọi check_in(...) trong try/except ValueError, in Đã check-in mã hoặc Lỗi: msg.
   * Nếu choice == "3": đọc k_text; gọi board(passengers, k_text) trong try/except ValueError, in Mời lên máy bay: ... hoặc Lỗi: msg.
   * Nếu choice == "4": in Còn len(passengers) khách chờ. Tạm biệt! và break.
   * Khác: in Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4..

## 3. Khóa so sánh ba tiêu chí

Python so sánh tuple theo từng phần tử từ trái sang phải. Vì hàng ghế cần giảm dần (hàng lớn lên trước) trong khi nhóm và chữ ghế tăng dần, ta đảo dấu hàng ghế bằng -row:

```
def sort_key(passenger):
    _, group, seat = passenger
    row, letter = parse_seat(seat)
    return (group_rank(group), -row, letter)
```

Ví dụ:

* VJ1004 (Hỗ trợ đặc biệt, 18B) -> (0, -18, "B")
* VJ1002 (SkyBoss, 2A) -> (1, -2, "A")
* VJ1006 (SkyBoss, 1C) -> (1, -1, "C")
* VJ1005 (Thường, 31A) -> (2, -31, "A")
* VJ1003 (Thường, 31F) -> (2, -31, "F")
* VJ1001 (Thường, 12C) -> (2, -12, "C")

## 4. Insertion sort: giải thuật, lưu đồ, chạy tay

### Giải thuật

```
result = bản sao nông của passengers
for i = 1 to len(result) - 1:
    current = result[i]
    key_current = sort_key(current)
    j = i - 1
    while j >= 0 and sort_key(result[j]) > key_current:
        result[j + 1] = result[j]
        j = j - 1
    result[j + 1] = current
return result
```

### Lưu đồ

```
[Bắt đầu] -> [Sao chép passengers -> result] -> [i = 1]
    |                                              |
    +--- (i >= len(result)) <-- [i < len(result)?] <-+
               |                         | (Đúng)
               v                 [current = result[i], j = i - 1]
       [Trả về result]                 |
                                 [j >= 0 và key(result[j]) > key(current)?]
                                    | (Đúng)              | (Sai)
                         [result[j+1] = result[j]; j--]   v
                                    |             [result[j+1] = current]
                                    +----->               |
                                                     [i = i + 1] -> (về kiểm tra i)
```

### Chạy tay trên 6 khách mẫu

Danh sách ban đầu: \[VJ1001(Thường,12C), VJ1002(SkyBoss,2A), VJ1003(Thường,31F), VJ1004(HTĐB,18B), VJ1005(Thường,31A), VJ1006(SkyBoss,1C)\]

* i = 1 (VJ1002): chen trước VJ1001 -> \[VJ1002, VJ1001, VJ1003, VJ1004, VJ1005, VJ1006\]
* i = 2 (VJ1003): 31F > 12C (cùng Thường) -> giữ sau VJ1001
* i = 3 (VJ1004): HTĐB lên đầu -> \[VJ1004, VJ1002, VJ1001, VJ1003, VJ1005, VJ1006\]
* i = 4 (VJ1005): 31A trước 31F và 12C -> \[VJ1004, VJ1002, VJ1005, VJ1001, VJ1003, VJ1006\]
* i = 5 (VJ1006): SkyBoss, 1C sau 2A -> \[VJ1004, VJ1002, VJ1006, VJ1005, VJ1003, VJ1001\]
