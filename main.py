"""Chương trình menu dòng lệnh thứ tự lên máy bay Vietjet Air. Chạy: python main.py"""
from len_may_bay import make_passengers, check_in, boarding_order, board


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VIETJET AIR - THỨ TỰ LÊN MÁY BAY =====")
    print("1. Xem thứ tự lên máy bay")
    print("2. Check-in hành khách")
    print("3. Mời khách lên máy bay")
    print("4. Thoát")


def main():
    """Vòng lặp menu; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    passengers = make_passengers()

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-4): ").strip()

        if choice == "1":
            ordered = boarding_order(passengers)
            if not ordered:
                print("Không còn khách chờ")
            else:
                for idx, (ticket, group_name, seat_code) in enumerate(ordered, start=1):
                    print(f"{idx}. {ticket} | {group_name} | ghế {seat_code}")
        elif choice == "2":
            ticket = input("Mã vé: ")
            group_name = input("Nhóm (Hỗ trợ đặc biệt / SkyBoss / Thường): ")
            seat_code = input("Ghế: ")
            try:
                added_ticket = check_in(passengers, ticket, group_name, seat_code)
            except ValueError as error:
                print(f"Lỗi: {error}")
            else:
                print(f"Đã check-in {added_ticket}")
        elif choice == "3":
            k_text = input("Số khách cần mời: ")
            try:
                invited_tickets = board(passengers, k_text)
            except ValueError as error:
                print(f"Lỗi: {error}")
            else:
                print(f"Mời lên máy bay: {', '.join(invited_tickets)}")
        elif choice == "4":
            print(f"Còn {len(passengers)} khách chờ. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.")


if __name__ == "__main__":
    main()
