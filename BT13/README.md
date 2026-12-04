# Bài tập 13. Khả năng chịu lỗi của HDFS (Nâng cao)

## 1. Yêu cầu

Thực hiện 5 bước: (a) tải tệp ~100 MB với `dfs.replication=2`; (b) dừng DataNode trên `hadoop-slave2`; (c) kiểm tra `dfsadmin -report` và `fsck`; (d) đọc lại tệp bằng `hdfs dfs -cat | head`; (e) khởi động lại DataNode và ghi nhận quá trình khôi phục.

## 2. Cách làm

Sinh tệp `/tmp/test100m.txt` (104,857,599 bytes ≈ 100 MB), đưa lên `/user/hadoopuser/bt13/test100m.txt`, dừng DataNode trên `hadoop-slave2` bằng `hdfs --daemon stop datanode`, đợi NameNode phát hiện mất heartbeat, kiểm tra bằng `dfsadmin -report` và `fsck`, đọc thử 5 dòng đầu của tệp, rồi bật lại DataNode bằng `hdfs --daemon start datanode`.

## 3. Kết quả

Khi dừng DataNode `hadoop-slave2`, NameNode phát hiện sau 35 giây, báo 1 Dead DataNode và 1 block thiếu bản sao (`Live_repl=1`), nhưng hệ thống vẫn `HEALTHY` và đọc dữ liệu bình thường. Sau khi khởi động lại DataNode, cụm tự khôi phục đủ 2 bản sao.

| Giai đoạn thí nghiệm | Live / Dead DataNodes | Trạng thái block (`fsck`) & Khả năng đọc |
| --- | --- | --- |
| (a) Ban đầu (sau khi put 100 MB) | Live: 2 / Dead: 0 | 1 block (`blk_1073741855_1031`), `Live_repl=2` (slave1 & slave2), `Under-replicated: 0`, `HEALTHY` |
| (b)-(c) Sau khi tắt DataNode `slave2` (phát hiện sau 35s) | Live: 1 (`slave1`) / Dead: 1 (`slave2`) | `Under-replicated blocks: 1 (100%)`, `Live_repl=1` (chỉ còn trên `172.28.0.11`), `Missing replicas: 1 (50%)`, `Missing blocks: 0` |
| (d) Đọc tệp khi `slave2` đang tắt | Live: 1 / Dead: 1 | `hdfs dfs -cat ... | head -n 5` đọc thành công ngay lập tức 5 dòng `BigData_HDFS_FaultTolerance_Test_Line_0123456789` từ bản sao trên `slave1` |
| (e) Sau khi bật lại DataNode `slave2` | Live: 2 / Dead: 0 | Phục hồi tự động về `Live_repl=2` trên cả 2 node, `Under-replicated: 0`, `Missing replicas: 0`, `HEALTHY` |

![Hình 13.1: Tải tệp 100 MB lên HDFS và dừng DataNode trên hadoop-slave2](./bt13_1.png)

*Hình 13.1: Tải tệp 100 MB lên HDFS và dừng DataNode trên hadoop-slave2*

![Hình 13.2: Kiểm tra Under-replicated block, đọc tệp khi slave2 tắt và phục hồi sau khi bật lại](./bt13_2.png)

*Hình 13.2: Kiểm tra Under-replicated block, đọc tệp khi slave2 tắt và phục hồi sau khi bật lại*

## 4. Nhận xét ngắn

Thí nghiệm chứng minh trực tiếp khả năng chịu lỗi (fault tolerance) của HDFS nhờ cơ chế nhân bản (`dfs.replication=2`): mất 1 DataNode không làm mất dữ liệu hay gián đoạn thao tác đọc. Lưu ý khi cụm chỉ có 2 DataNode, không thể tự tái nhân bản sang node thứ 3 nên bản sao chỉ phục hồi khi `slave2` hoạt động trở lại.
