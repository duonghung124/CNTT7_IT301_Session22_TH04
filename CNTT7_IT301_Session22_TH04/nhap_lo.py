"""Nhập lô mã đơn giao hàng của Ahamove bằng bảng băm."""


def make_stock():
    """Có sẵn. Các mã đơn đã có trong hệ thống (list theo thứ tự nhập)."""
    return ["AH000101", "AH000102", "AH000105", "AH000109", "AH000112"]


def normalize(text):
    """Có sẵn. Chuẩn hóa mã đơn: bỏ khoảng trắng, viết hoa; mã đúng có dạng AH và 6 chữ số, sai thì báo lỗi."""
    code = text.strip().upper()
    if len(code) != 8 or code[:2] != "AH" or not code[2:].isdigit():
        raise ValueError("Mã đơn không hợp lệ: " + text.strip())
    return code


def parse_batch(text):
    """Tách lô thành các mã đã chuẩn hóa; bỏ phần tử rỗng và giữ nguyên thứ tự, kể cả mã lặp."""
    codes = []

    # Tách theo dấu phẩy, bỏ khoảng trắng và bỏ các phần tử rỗng.
    for item in text.split(","):
        raw_code = item.strip()
        if raw_code == "":
            continue
        codes.append(normalize(raw_code))

    # Lô chỉ có dấu phẩy hoặc khoảng trắng được xem là lô rỗng.
    if not codes:
        raise ValueError("Lô không có mã nào")

    return codes


def first_duplicate(codes):
    """Trả (vị trí lần đầu, vị trí lặp đầu tiên); không có mã lặp thì trả None."""
    first_positions = {}

    # Duyệt đúng một lượt, lưu vị trí xuất hiện đầu tiên của từng mã.
    for current_position, code in enumerate(codes, start=1):
        if code in first_positions:
            return first_positions[code], current_position
        first_positions[code] = current_position

    return None


def import_batch(stock, known, codes):
    """Thêm mã mới vào stock và known; trả số mã thêm cùng danh sách mã bị bỏ."""
    added = 0
    skipped = []

    # known giúp kiểm tra trùng với cả hệ thống và phần đầu của lô trong O(1) trung bình.
    for code in codes:
        if code in known:
            skipped.append(code)
        else:
            stock.append(code)
            known.add(code)
            added += 1

    return added, skipped


def position_of(positions, text):
    """Tra vị trí mã bằng từ điển; trả None nếu chưa có, không duyệt list."""
    code = normalize(text)
    return positions.get(code)
