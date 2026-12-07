"""Dọn danh sách đơn GrabFood của nhà hàng tại chỗ."""


def is_cancelled(status):
    """Có sẵn. True nếu trạng thái là đã hủy (không phân biệt hoa thường, bỏ khoảng trắng hai đầu)."""
    return status.strip().upper() == "CANCELLED"


def remove_cancelled(orders):
    """Xóa tại chỗ mọi đơn đã hủy, giữ thứ tự đơn còn lại; trả về số đơn đã xóa."""
    write_index = 0

    for read_index in range(len(orders)):
        if not is_cancelled(orders[read_index][1]):
            if write_index != read_index:
                orders[write_index] = orders[read_index]
            write_index += 1

    removed_count = len(orders) - write_index
    # Chỉ cắt phần đuôi; không dịch các phần tử còn lại.
    del orders[write_index:]
    return removed_count


def keep_last(orders, k):
    """Chỉ giữ k đơn mới nhất (cuối list) tại chỗ, theo đúng thứ tự; trả về số đơn đã bỏ."""
    order_count = len(orders)

    if k <= 0:
        del orders[:]
        return order_count

    if k >= order_count:
        return 0

    start_index = order_count - k

    # Ghi từ trái sang phải: vị trí đích luôn <= vị trí nguồn nên không ghi đè
    # phần tử nguồn chưa đọc.
    for read_index in range(start_index, order_count):
        write_index = read_index - start_index
        orders[write_index] = orders[read_index]

    removed_count = order_count - k
    del orders[k:]
    return removed_count


def cleanup_message(orders, k):
    """Dọn đơn đã hủy rồi giữ k đơn mới nhất; trả về dòng thông báo."""
    cancelled_count = remove_cancelled(orders)
    old_count = keep_last(orders, k)
    return f"Đã xóa {cancelled_count} đơn hủy, bỏ {old_count} đơn cũ, còn {len(orders)} đơn."


if __name__ == "__main__":
    orders = [("GF1", "DONE"), ("GF2", "CANCELLED"), ("GF3", " cancelled "), ("GF4", "DONE"),
              ("GF5", "PENDING"), ("GF6", "Cancelled"), ("GF7", "DONE")]
    same = orders
    print("Xóa đơn hủy:", remove_cancelled(orders), "|", orders)
    print("Giữ 3 đơn mới nhất:", keep_last(orders, 3), "|", orders)
    print("Vẫn là cùng một list:", same is orders)
    big = [(f"GF{k}", "CANCELLED" if k % 3 == 0 else "DONE") for k in range(200000)]
    print(cleanup_message(big, 1000), "| đơn đầu:", big[0][0])
