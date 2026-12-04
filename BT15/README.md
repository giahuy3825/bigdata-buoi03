# Bài tập 15. Script kiểm tra tình trạng cụm (Nâng cao)

## 1. Yêu cầu

Viết script `check_cluster.sh` thực hiện: (a) ping từng máy; (b) `ssh` chạy `jps` kiểm tra tiến trình bắt buộc trên từng máy; (c) `curl -s -o /dev/null -w "%{http_code}"` kiểm tra cổng `9870`, `8088`, `8080` trả về `200`; (d) in bảng trạng thái `OK/LỖI`.

## 2. Cách làm

Viết script `BT15/check_cluster.sh` dùng đường dẫn đầy đủ `/usr/lib/jvm/java-8-openjdk-amd64/bin/jps` (tránh lỗi thiếu `PATH` khi chạy `ssh` không tương tác), cờ `ssh -n` và `curl -sL -o /dev/null -w "%{http_code}"`, rồi thực thi trực tiếp trên `hadoop-master`.

## 3. Kết quả

Script `BT15/check_cluster.sh` chạy hoàn chỉnh trên `hadoop-master`, in ra bảng văn bản rõ ràng gồm 16 dòng kiểm tra, tất cả đều đạt trạng thái `OK`.

| Nhóm kiểm tra trong `check_cluster.sh` | Số hạng mục | Kết quả chạy thực tế |
| --- | --- | --- |
| (a) Ping mạng (`hadoop-master`, `hadoop-slave1`, `hadoop-slave2`) | 3 | 3/3 **OK** |
| (b) Tiến trình `jps` qua SSH (4 trên master + 3×2 trên 2 slave) | 10 | 10/10 **OK** |
| (c) HTTP status `200` trên `:9870`, `:8088`, `:8080` | 3 | 3/3 **OK** (`code=200`) |
| **Tổng cộng** | **16 kiểm tra** | **16/16 OK (0 LỖI)** |

![Hình 15.1: Kết quả thực thi script check_cluster.sh trên hadoop-master (16/16 OK)](./bt15_1.png)

*Hình 15.1: Kết quả thực thi script check_cluster.sh trên hadoop-master (16/16 OK)*

## 4. Nhận xét ngắn

Việc tự động hóa kiểm tra sức khỏe cụm bằng script bash giúp phát hiện nhanh node mất kết nối, tiến trình bị dừng hoặc cổng web không phản hồi chỉ trong vài giây thay vì phải kiểm tra thủ công từng máy.
