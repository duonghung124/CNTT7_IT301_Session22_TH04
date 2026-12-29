# PHÂN TÍCH VÀ THIẾT KẾ – AHAMOVE BATCH IMPORT CLI

## 1. Input / Output của từng chức năng

| Chức năng | Input | Output khi hợp lệ | Trường hợp lỗi / bẫy |
|---|---|---|---|
| 1. Xem mã đã nhập | Không có | In từng mã theo dạng `<stt>. <mã>`, sau đó `Có <n> mã`. | Danh sách ban đầu có 5 mã; sau khi nhập thành công, danh sách và số lượng tăng tương ứng. |
| 2. Kiểm tra lô | Một chuỗi mã, phân cách bằng dấu phẩy. | Không lặp: `Lô <n> mã: không có mã lặp`. Có lặp: báo vị trí lần lặp đầu tiên và vị trí xuất hiện đầu tiên. | Chuẩn hóa chữ thường thành chữ hoa trước khi so. Bỏ các phần tử rỗng giữa dấu phẩy. Lô rỗng báo `Lỗi: Lô không có mã nào`. Mã sai báo `Lỗi: Mã đơn không hợp lệ: <mã>`. Không thay đổi dữ liệu hệ thống. |
| 3. Nhập lô | Một chuỗi mã, phân cách bằng dấu phẩy. | Thêm mã mới vào cuối `stock`; in `Đã nhập <a> mã, bỏ <b> mã trùng`. Nếu có mã bị bỏ, in thêm `Mã bị bỏ: <các mã>`. | Mã đã có trong hệ thống hoặc đã xuất hiện trước đó trong lô đều bị bỏ. Danh sách mã bị bỏ giữ thứ tự gặp. Nếu lô rỗng hoặc có bất kỳ mã sai nào thì báo lỗi và không nhập mã nào. |
| 4. Tra một mã | Một mã đơn. | Có mã: `Mã <mã> ở vị trí <i>`. Chưa có: `Chưa có mã <mã>`. | Chuẩn hóa trước khi tra. Mã sai báo `Lỗi: Mã đơn không hợp lệ: <mã>`. |
| 5. Thoát | Không có | `Hệ thống có <n> mã. Tạm biệt!` | Dừng vòng lặp menu. |

**Dữ liệu ban đầu:** `AH000101`, `AH000102`, `AH000105`, `AH000109`, `AH000112`.

**Quy tắc chuẩn hóa:** gọi `normalize()` trước khi so sánh hoặc tra cứu. Hàm có sẵn bỏ khoảng trắng ở hai đầu, chuyển thành chữ hoa và kiểm tra định dạng `AH` + 6 chữ số. Vì vậy `ah000201` và `AH000201` được xem là cùng một mã.

## 2. Luồng chương trình

1. Gọi `make_stock()` để tạo danh sách mã ban đầu.
2. Tạo `known = set(stock)` để kiểm tra mã đã tồn tại.
3. Tạo `positions` ánh xạ mã sang số thứ tự bắt đầu từ 1.
4. Hiển thị menu và đọc lựa chọn.
5. Với chức năng 2 hoặc 3, gọi `parse_batch()` để tách, chuẩn hóa và xác thực toàn bộ lô trước khi xử lý. Nếu có mã sai, hàm báo lỗi trước khi dữ liệu hệ thống bị thay đổi.
6. Chức năng 2 gọi `first_duplicate()` và chỉ báo kết quả, không nhập dữ liệu.
7. Chức năng 3 gọi `import_batch()`. Sau khi thêm, cập nhật `positions` cho phần tử mới ở cuối `stock`.
8. Chức năng 4 chuẩn hóa mã rồi tra trực tiếp bằng `positions.get()`.
9. Chức năng 5 in tổng số mã và kết thúc. Lựa chọn không hợp lệ chỉ in thông báo, sau đó menu tiếp tục.

### Mã giả của `first_duplicate`

```text
Tạo từ điển first_positions rỗng
Duyệt từng mã code, với vị trí current_position bắt đầu từ 1:
    Nếu code đã có trong first_positions:
        Trả về (vị trí xuất hiện đầu tiên, current_position)
    Nếu chưa có:
        Lưu first_positions[code] = current_position
Duyệt hết mà không gặp mã lặp:
    Trả về None
```

### Lưu đồ của `first_duplicate`

```mermaid
flowchart TD
    A([Bắt đầu]) --> B[Tạo first_positions rỗng; đặt vị trí = 1]
    B --> C{Còn mã tiếp theo?}
    C -- Không --> D[Trả về None]
    C -- Có --> E[Đọc mã hiện tại]
    E --> F{Mã đã có trong từ điển?}
    F -- Có --> G[Trả về vị trí đầu tiên và vị trí hiện tại]
    F -- Không --> H[Lưu mã và vị trí hiện tại]
    H --> I[Tăng vị trí]
    I --> C
    D --> J([Kết thúc])
    G --> J
```

## 3. Các bước và bảng chạy tay `first_duplicate`

Với lô `201, 202, 203, 202, 201` (viết đầy đủ là `AH000201, AH000202, AH000203, AH000202, AH000201`):

- **B1:** Tạo từ điển rỗng để lưu vị trí đầu tiên của từng mã.
- **B2:** Gặp `AH000201` ở vị trí 1, chưa có nên lưu vị trí 1.
- **B3:** Gặp `AH000202` ở vị trí 2, chưa có nên lưu vị trí 2.
- **B4:** Gặp `AH000203` ở vị trí 3, chưa có nên lưu vị trí 3.
- **B5:** Gặp `AH000202` ở vị trí 4, mã đã có với vị trí đầu tiên là 2. Trả về `(2, 4)` ngay lập tức.
- **B6:** Dừng, không xét vị trí 5. Vì vậy kết quả đúng là mã thứ 4 lặp lại mã thứ 2, không phải mã thứ 5 lặp mã thứ 1.

| Vị trí | Mã | Đã gặp trước đó? | Từ điển sau bước xử lý | Kết quả |
|---:|---|---|---|---|
| 1 | AH000201 | Chưa | `AH000201: 1` | Lưu vị trí 1 |
| 2 | AH000202 | Chưa | `AH000201: 1, AH000202: 2` | Lưu vị trí 2 |
| 3 | AH000203 | Chưa | `AH000201: 1, AH000202: 2, AH000203: 3` | Lưu vị trí 3 |
| 4 | AH000202 | Rồi, lần đầu ở vị trí 2 | Không đổi | Trả `(2, 4)` và dừng |
| 5 | AH000201 | Không xét | Không đổi | Đã dừng ở vị trí 4 |

## 4. Vì sao giữ song song `stock`, `known` và `positions`?

| Cấu trúc | Kiểu | Trả lời câu hỏi | Cập nhật khi nào? |
|---|---|---|---|
| `stock` | List | Có những mã nào và thứ tự nhập ra sao? Dùng để in danh sách, lấy tổng số mã và giữ mã mới ở cuối. | Khi một mã mới được chấp nhận, `append()` mã đó vào cuối list. |
| `known` | Set | Mã này đã tồn tại trong hệ thống hoặc đã được nhận trước đó trong lô chưa? | Khi thêm mã mới vào `stock`, đồng thời gọi `known.add(code)`. Mã trùng không được thêm. |
| `positions` | Dict | Mã này nằm ở vị trí thứ mấy? | Khi thêm mã mới, ghi `positions[code] = vị trí mới`. Vị trí bắt đầu từ 1. |

Ba cấu trúc có nhiệm vụ khác nhau nên không thay thế hoàn toàn cho nhau. Nếu chỉ dùng list, kiểm tra tồn tại hoặc tra vị trí phải duyệt nhiều phần tử. Set hỗ trợ kiểm tra thành viên nhanh; dict hỗ trợ lấy vị trí trực tiếp; list vẫn cần để giữ thứ tự và hiển thị danh sách. Khi thêm mã, phải cập nhật cả ba cấu trúc để chúng luôn đồng bộ.

## 5. Số phép so sánh và độ phức tạp

### Bản cũ với lô 200.000 mã không lặp

Nếu kiểm tra từng mã bằng cách so với tất cả mã đứng trước, số phép so sánh là:

\[
0 + 1 + 2 + \cdots + 199999
= \frac{200000 \times 199999}{2}
= 19.999.900.000
\]

Gần 20 tỷ phép so sánh, chưa kể việc tra mã đã có trong list của hệ thống. Nếu nhập bằng `code in stock` trên list và list tăng dần, số lần so sánh còn xấp xỉ `n × S + n(n-1)/2`, với `S` là số mã ban đầu.

### So sánh Big-O

| Thao tác | Cách cũ dùng list / so từng cặp | Cách mới dùng set / dict |
|---|---|---|
| Kiểm tra lô có mã lặp | `O(n²)` do so từng mã với các mã trước | `O(n)` trung bình: duyệt một lượt, tra/lưu trong dict |
| Nhập lô, bỏ mã đã tồn tại | `O(n × (S+n))`, trường hợp tăng dần là `O(n²)` do `code in stock` | `O(n)` trung bình: mỗi mã tra `known` và thêm vào set tối đa một lần |
| Tra một mã | `O(n)` do tìm trong list | `O(1)` trung bình do tra `positions` bằng khóa |

Trong đó `n` là số mã của lô và `S` là số mã đã có trước khi nhập. Độ phức tạp của set/dict là trung bình vì phụ thuộc vào bảng băm; trường hợp va chạm xấu nhất có thể chậm hơn.

**Kết luận:** `first_duplicate()` và `import_batch()` đều chỉ duyệt lô một lượt. `position_of()` không duyệt list mà dùng `dict.get()`, đáp ứng yêu cầu xử lý lô lớn và tra cứu nhanh.
