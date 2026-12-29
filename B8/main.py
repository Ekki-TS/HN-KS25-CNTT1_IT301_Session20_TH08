"""Chương trình menu dòng lệnh tính tốc độ bốc dỡ Gemadept. Chạy: python main.py"""
from toc_do_boc_do import make_ships, hours_needed, check_hours, choose, add_ship, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== GEMADEPT - TỐC ĐỘ BỐC DỠ NHỎ NHẤT =====")
    print("1. Xem hàng chờ cập bến")
    print("2. Thêm tàu")
    print("3. Chọn giải pháp")
    print("4. Tìm tốc độ nhỏ nhất")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def main():
    """Vòng lặp menu; bắt đầu với giải pháp 2; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    ships = make_ships()
    which = "2"
    find_fn = choose(which)

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-6): ").strip()

        try:
            if choice == "1":
                if not ships:
                    print("Chưa có tàu nào")
                else:
                    for idx, (code, count) in enumerate(ships, 1):
                        print(f"{idx}. {code} | {count} container")
            elif choice == "2":
                code = input("Mã tàu: ")
                count_text = input("Số container: ")
                added = add_ship(ships, code, count_text)
                print(f"Đã thêm {added}")
            elif choice == "3":
                print("1. Giải pháp 1 (thử lần lượt)")
                print("2. Giải pháp 2 (tìm nhị phân)")
                new_which = input("Chọn giải pháp (1-2): ").strip()
                find_fn = choose(new_which)
                which = new_which
                print(f"Đang dùng giải pháp {which}")
            elif choice == "4":
                hours = check_hours(input("Số giờ cho phép: "))
                speed, checks = find_fn(ships, hours)
                total_hours = hours_needed(ships, speed)
                print(f"Tốc độ nhỏ nhất: {speed} container/giờ, tổng {total_hours}/{hours} giờ (Giải pháp {which}: {checks} lần kiểm tra)")
            elif choice == "5":
                print("n | giải pháp 1 (ms) | giải pháp 2 (ms) | kiểm tra 1 | kiểm tra 2")
                for n, ms1, ms2, c1, c2 in benchmark():
                    print(f"{n} | {ms1:.1f} | {ms2:.1f} | {c1} | {c2}")
            elif choice == "6":
                print("Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")
        except ValueError as err:
            print(f"Lỗi: {err}")


if __name__ == "__main__":
    main()
