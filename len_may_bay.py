"""Thứ tự lên máy bay của Vietjet Air: theo nhóm ưu tiên, rồi hàng ghế từ cuối máy bay lên."""

import re

GROUPS = ["Hỗ trợ đặc biệt", "SkyBoss", "Thường"]
_TICKET_PATTERN = re.compile(r"^VJ\d{4}$")
_SEAT_PATTERN = re.compile(r"^(\d{1,2})([A-F])$")


def make_passengers():
    """Có sẵn. Dữ liệu mẫu: list hành khách [mã vé, nhóm, ghế] theo thứ tự check-in."""
    return [["VJ1001", "Thường", "12C"], ["VJ1002", "SkyBoss", "2A"], ["VJ1003", "Thường", "31F"],
            ["VJ1004", "Hỗ trợ đặc biệt", "18B"], ["VJ1005", "Thường", "31A"], ["VJ1006", "SkyBoss", "1C"]]


def parse_seat(text):
    """Ghế dạng <hàng 1-40><chữ A-F>, ví dụ 31F; trả (hàng, chữ); sai thì ValueError."""
    if not isinstance(text, str):
        raise ValueError("Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F")
    cleaned = text.strip().upper()
    match = _SEAT_PATTERN.match(cleaned)
    if not match:
        raise ValueError("Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F")
    row = int(match.group(1))
    letter = match.group(2)
    if not (1 <= row <= 40 and "A" <= letter <= "F"):
        raise ValueError("Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F")
    return (row, letter)


def group_rank(name):
    """Hạng của nhóm (0, 1, 2), không phân biệt hoa thường; sai thì ValueError."""
    if not isinstance(name, str):
        raise ValueError("Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường")
    normalized = name.strip().lower()
    for index, group_name in enumerate(GROUPS):
        if group_name.lower() == normalized:
            return index
    raise ValueError("Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường")


def _normalize_ticket(ticket):
    """Chuẩn hóa và kiểm tra mã vé có dạng VJ và 4 chữ số."""
    if not isinstance(ticket, str):
        raise ValueError("Mã vé phải có dạng VJ và 4 chữ số")
    normalized = ticket.strip().upper()
    if not _TICKET_PATTERN.match(normalized):
        raise ValueError("Mã vé phải có dạng VJ và 4 chữ số")
    return normalized


def _boarding_key(passenger):
    """Tạo khóa so sánh: nhóm tăng dần, hàng ghế giảm dần (-row), chữ ghế tăng dần."""
    _, group_name, seat_code = passenger
    row, letter = parse_seat(seat_code)
    return (group_rank(group_name), -row, letter)


def check_in(passengers, ticket, group, seat):
    """Thêm hành khách; trả mã vé đã viết hoa."""
    normalized_ticket = _normalize_ticket(ticket)
    rank = group_rank(group)
    canonical_group = GROUPS[rank]
    row, letter = parse_seat(seat)
    normalized_seat = f"{row}{letter}"

    for existing_ticket, _, existing_seat in passengers:
        if existing_ticket.strip().upper() == normalized_ticket:
            raise ValueError(f"Hành khách đã check-in: {normalized_ticket}")
        if existing_seat.strip().upper() == normalized_seat:
            raise ValueError(f"Ghế {normalized_seat} đã có người")

    passengers.append([normalized_ticket, canonical_group, normalized_seat])
    return normalized_ticket


def boarding_order(passengers):
    """List MỚI theo thứ tự lên máy bay; Insertion sort, không sửa passengers."""
    ordered = [item[:] for item in passengers]
    for i in range(1, len(ordered)):
        current = ordered[i]
        current_key = _boarding_key(current)
        j = i - 1
        while j >= 0 and _boarding_key(ordered[j]) > current_key:
            ordered[j + 1] = ordered[j]
            j -= 1
        ordered[j + 1] = current
    return ordered


def board(passengers, k_text):
    """Mời k khách đầu theo thứ tự lên máy bay (k từ 1 đến số khách đang chờ); xóa họ khỏi danh sách; trả list mã vé."""
    total = len(passengers)
    if isinstance(k_text, bool):
        raise ValueError(f"Số khách phải từ 1 đến {total}")
    if isinstance(k_text, int):
        k = k_text
    elif isinstance(k_text, str):
        raw = k_text.strip()
        if not raw.isdigit():
            raise ValueError(f"Số khách phải từ 1 đến {total}")
        k = int(raw)
    else:
        raise ValueError(f"Số khách phải từ 1 đến {total}")

    if k < 1 or k > total:
        raise ValueError(f"Số khách phải từ 1 đến {total}")

    ordered = boarding_order(passengers)
    invited = ordered[:k]
    invited_tickets = [item[0] for item in invited]

    for item in invited:
        passengers.remove(item)

    return invited_tickets
