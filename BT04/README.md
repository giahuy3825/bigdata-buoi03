# Bài tập 4. Báo cáo dung lượng HDFS

## 1. Yêu cầu

Chạy `hdfs dfsadmin -report`, ghi lại số DataNode live, dung lượng cấu hình, dung lượng đã dùng và dung lượng còn lại, đối chiếu với giao diện web NameNode tại `http://hadoop-master:9870`.

## 2. Cách làm

Thực thi `hdfs dfsadmin -report` trên `hadoop-master` để xuất báo cáo chi tiết toàn cụm và từng DataNode, đồng thời chụp giao diện NameNode Web UI (tab Overview và tab Datanodes) tại cổng `9870` để đối chiếu.

## 3. Kết quả

Số liệu dung lượng từ dòng lệnh `hdfs dfsadmin -report` trùng khớp 100% với giao diện web NameNode cổng `9870`. Không có block thiếu bản sao hay hỏng (`Under replicated blocks: 0`, `Missing blocks: 0`).

| Thông số HDFS | Giá trị từ `hdfs dfsadmin -report` | Đối chiếu Web UI `:9870` |
| --- | --- | --- |
| Live DataNodes | 2 (hadoop-slave1: 172.28.0.11, hadoop-slave2: 172.28.0.12) | Live Nodes: 2 (khớp) |
| Configured Capacity (Tổng) | 309,987,344,384 B (288.70 GB; mỗi node 144.35 GB) | 288.70 GB (khớp) |
| Present Capacity | 165,915,378,404 B (154.52 GB) | 154.52 GB (khớp) |
| DFS Used (Đã dùng) | 49,892 B (48.72 KB, 0.00% — mỗi node 24.36 KB) | 48.72 KB / 0.00% (khớp) |
| DFS Remaining (Còn lại) | 165,915,328,512 B (154.52 GB; mỗi node 77.26 GB) | 154.52 GB (khớp) |

![Hình 4.1: Kết quả lệnh hdfs dfsadmin -report trên terminal](./bt04_1.png)

*Hình 4.1: Kết quả lệnh hdfs dfsadmin -report trên terminal*

![Hình 4.2: Giao diện NameNode Web UI (:9870) — Tab Overview](./bt04_2.png)

*Hình 4.2: Giao diện NameNode Web UI (:9870) — Tab Overview*

![Hình 4.3: Giao diện NameNode Web UI (:9870) — Tab Datanodes (2 Live Nodes)](./bt04_3.png)

*Hình 4.3: Giao diện NameNode Web UI (:9870) — Tab Datanodes (2 Live Nodes)*

## 4. Nhận xét ngắn

Mỗi DataNode đóng góp 144.35 GB Configured Capacity (tổng cụm 288.70 GB). Dung lượng DFS Used (48.72 KB) bằng đúng tổng hai bản sao (24.36 KB × 2) trên hai slave, phản ánh chính xác cơ chế nhân bản dữ liệu của HDFS.
