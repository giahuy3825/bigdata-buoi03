# Bài tập 2. Kiểm tra các tiến trình Hadoop bằng jps

## 1. Yêu cầu

Sau khi chạy `start-dfs.sh` và `start-yarn.sh` (và khởi động Spark), dùng `jps` trên từng máy để liệt kê tiến trình Java, lập bảng phân bố tiến trình trên 3 máy (nếu thiếu thì đọc log tại `/usr/local/hadoop/logs`).

## 2. Cách làm

Khởi chạy cụm bằng `start-dfs.sh`, `start-yarn.sh`, khởi động Spark Master trên `hadoop-master` và Spark Worker trên 2 slave. Sau đó dùng `ssh <node> jps` từ máy master để kiểm tra đồng thời các tiến trình Java trên cả 3 máy.

## 3. Kết quả

Toàn bộ tiến trình bắt buộc của HDFS, YARN và Spark đều chạy đầy đủ trên đúng vai trò từng máy, không thiếu tiến trình nào nên không phát sinh lỗi cần tra cứu trong `/usr/local/hadoop/logs`.

| Máy | Vai trò | Các tiến trình Java ghi nhận từ jps (kèm PID) |
| --- | --- | --- |
| hadoop-master | Master | NameNode (179), SecondaryNameNode (369), ResourceManager (613), Master (914), Jps |
| hadoop-slave1 | Slave 1 | DataNode (45), NodeManager (150), Worker (260), Jps |
| hadoop-slave2 | Slave 2 | DataNode (45), NodeManager (152), Worker (262), Jps |

![Hình 2.1: Kết quả lệnh jps trên hadoop-master, hadoop-slave1 và hadoop-slave2](./bt02_1.png)

*Hình 2.1: Kết quả lệnh jps trên hadoop-master, hadoop-slave1 và hadoop-slave2*

## 4. Nhận xét ngắn

Kiến trúc cụm phân tách rõ ràng: máy master đảm nhận điều phối (NameNode, SecondaryNameNode, ResourceManager, Spark Master), còn 2 máy slave đảm nhận lưu trữ block (DataNode) và cấp tài nguyên tính toán (NodeManager, Spark Worker).
