# Bài tập 10. Dừng cụm đúng thứ tự

## 1. Yêu cầu

Dừng cụm theo đúng thứ tự ngược với khi khởi động: dừng Spark Worker & Master → `stop-yarn.sh` → `stop-dfs.sh`. Dùng `jps` trên cả 3 máy xác nhận không còn tiến trình Hadoop/Spark và giải thích vì sao cần dừng theo thứ tự này.

## 2. Cách làm

Sau khi hoàn tất các thí nghiệm trên cụm, thực hiện dừng lần lượt: (1) dừng Spark Worker trên `hadoop-slave1`, `hadoop-slave2` và Spark Master trên `hadoop-master`; (2) chạy `stop-yarn.sh`; (3) chạy `stop-dfs.sh`; (4) chạy `ssh <node> jps` trên cả 3 máy.

## 3. Kết quả

Toàn bộ tiến trình Spark, YARN và HDFS trên cả 3 máy đều dừng sạch, `jps` chỉ còn chính nó.

| Máy | Kết quả `jps` sau khi dừng cụm |
| --- | --- |
| hadoop-master | Chỉ còn tiến trình `Jps` (không còn NameNode, SecondaryNameNode, ResourceManager, Master) |
| hadoop-slave1 | Chỉ còn tiến trình `Jps` (không còn DataNode, NodeManager, Worker) |
| hadoop-slave2 | Chỉ còn tiến trình `Jps` (không còn DataNode, NodeManager, Worker) |

![Hình 10.1: Quá trình dừng Spark → YARN → HDFS và xác nhận bằng jps trên 3 máy](./bt10_1.png)

*Hình 10.1: Quá trình dừng Spark → YARN → HDFS và xác nhận bằng jps trên 3 máy*

## 4. Nhận xét ngắn

**Giải thích thứ tự dừng:** Hệ thống hoạt động theo tầng phụ thuộc (tầng tính toán Spark → tầng quản lý tài nguyên YARN → tầng lưu trữ HDFS). Cần dừng Spark trước để không còn tác vụ nào đang đọc/ghi dữ liệu hay giữ tài nguyên; tiếp theo dừng YARN để giải phóng các container và NodeManager; cuối cùng mới dừng HDFS để NameNode kịp xả metadata (fsimage/edits) và đóng block an toàn, tránh hỏng dữ liệu hoặc treo tiến trình.
