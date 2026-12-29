"""Ahamove Batch Import CLI. Chạy chương trình bằng: python main.py"""
from nhap_lo import (
    make_stock,
    normalize,
    parse_batch,
    first_duplicate,
    import_batch,
    position_of,
)


def show_menu():
    """In menu chính của chương trình."""
    print()
    print("===== AHAMOVE - NHẬP LÔ MÃ ĐƠN =====")
    print("1. Xem các mã đã nhập")
    print("2. Kiểm tra lô")
    print("3. Nhập lô")
    print("4. Tra một mã")
    print("5. Thoát")


def main():
    """Vòng lặp menu; lỗi dữ liệu được thông báo và chương trình tiếp tục."""
    # stock giữ thứ tự, known kiểm tra tồn tại, positions tra vị trí nhanh.
    stock = make_stock()
    known = set(stock)
    positions = {code: index for index, code in enumerate(stock, start=1)}

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            # In danh sách theo thứ tự đã nhập, vị trí bắt đầu từ 1.
            for index, code in enumerate(stock, start=1):
                print(f"{index}. {code}")
            print(f"Có {len(stock)} mã")

        elif choice == "2":
            # Chỉ kiểm tra, không thay đổi stock, known hoặc positions.
            raw_batch = input("Các mã (cách nhau bởi dấu phẩy): ")
            try:
                codes = parse_batch(raw_batch)
                duplicate = first_duplicate(codes)
                if duplicate is None:
                    print(f"Lô {len(codes)} mã: không có mã lặp")
                else:
                    first_position, repeated_position = duplicate
                    repeated_code = codes[repeated_position - 1]
                    print(
                        f"Lô {len(codes)} mã: mã thứ {repeated_position} "
                        f"lặp lại mã thứ {first_position} ({repeated_code})"
                    )
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "3":
            # parse_batch xác thực toàn bộ trước, nên lô sai không nhập một phần.
            raw_batch = input("Các mã (cách nhau bởi dấu phẩy): ")
            try:
                codes = parse_batch(raw_batch)
                added, skipped = import_batch(stock, known, codes)

                # Chỉ cập nhật vị trí cho các mã vừa được thêm vào cuối stock.
                first_new_index = len(stock) - added
                for offset, code in enumerate(stock[first_new_index:], start=first_new_index + 1):
                    positions[code] = offset

                print(f"Đã nhập {added} mã, bỏ {len(skipped)} mã trùng")
                if skipped:
                    print("Mã bị bỏ: " + ", ".join(skipped))
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "4":
            raw_code = input("Mã đơn cần tra: ")
            try:
                code = normalize(raw_code)
                position = position_of(positions, code)
                if position is None:
                    print(f"Chưa có mã {code}")
                else:
                    print(f"Mã {code} ở vị trí {position}")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "5":
            print(f"Hệ thống có {len(stock)} mã. Tạm biệt!")
            break

        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
