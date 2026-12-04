# Bài tập 1. Kiểm tra cấu hình mạng của cụm

## 1. Yêu cầu

Trên mỗi máy (hadoop-master, hadoop-slave1, hadoop-slave2), chạy `hostname` và `ip addr`. Dùng `ping -c 3` kiểm tra kết nối theo tên máy (không dùng IP) và lập bảng tổng hợp tên máy – IP – kết quả ping.

## 2. Cách làm

Cấu hình quy hoạch mạng cụm 3 node Ubuntu 22.04 trên cùng mạng nội bộ `172.28.0.0/16` và khai báo ánh xạ IP – hostname đồng nhất trong `/etc/hosts` trên cả 3 máy. Sau đó thực thi lần lượt `hostname`, `ip -4 -o addr show eth0` và `ping -c 3` giữa từng cặp máy theo tên máy.

## 3. Kết quả

Cả 3 máy đều trả về đúng hostname và địa chỉ IP tĩnh riêng biệt; 6/6 lượt ping theo tên máy đều nhận đủ 3/3 gói tin (0% packet loss), độ trễ rất thấp (~0.051–0.062 ms).

| Tên máy (Hostname) | Địa chỉ IP | Ping tới 2 máy còn lại (3 gói tin) | RTT trung bình (ms) |
| --- | --- | --- | --- |
| hadoop-master | 172.28.0.10/16 | hadoop-slave1: 3/3 (0% loss); hadoop-slave2: 3/3 (0% loss) | 0.051 ms / 0.054 ms |
| hadoop-slave1 | 172.28.0.11/16 | hadoop-master: 3/3 (0% loss); hadoop-slave2: 3/3 (0% loss) | 0.052 ms / 0.062 ms |
| hadoop-slave2 | 172.28.0.12/16 | hadoop-master: 3/3 (0% loss); hadoop-slave1: 3/3 (0% loss) | 0.053 ms / 0.051 ms |

![Hình 1.1: Kết quả chạy hostname, ip addr và ping theo tên máy trên cả 3 node](./bt01_1.png)

*Hình 1.1: Kết quả chạy hostname, ip addr và ping theo tên máy trên cả 3 node*

## 4. Nhận xét ngắn

Việc phân giải tên máy trong `/etc/hosts` hoạt động chính xác và đồng nhất giữa 3 máy. Đây là điều kiện tiên quyết để các dịch vụ HDFS, YARN và Spark Master/Worker liên lạc qua hostname mà không gặp lỗi kết nối.
