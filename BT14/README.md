# Bài tập 14. Kích thước block và hệ số sao lưu (Nâng cao)

## 1. Yêu cầu

Tạo tệp ~300 MB, tải lên HDFS 2 lần: block 32 MB (`-D dfs.blocksize=33554432`) và block mặc định (128 MB). Dùng `fsck` đếm số block, sau đó dùng `hdfs dfs -setrep -w 1` giảm hệ số sao lưu xuống 1 và thảo luận đánh đổi.

## 2. Cách làm

Sinh tệp `/tmp/test300m.txt` (314,160,000 bytes ≈ 299.6 MiB), tải lên HDFS hai bản `test300m_32mb.txt` (32 MB/block) và `test300m_default.txt` (128 MB/block), chạy `hdfs fsck` cho từng tệp, sau đó chạy `hdfs dfs -setrep -w 1` trên `test300m_default.txt` và chạy lại `fsck` để so sánh.

## 3. Kết quả

Cùng một tệp 314,160,000 bytes: với block 32 MB sinh **10 block**, còn block mặc định 128 MB chỉ sinh **3 block**. Sau lệnh `hdfs dfs -setrep -w 1`, hệ số sao lưu giảm từ `2.0` xuống `1.0` (`Live_repl=1`), NameNode tự xóa các bản sao dư trên DataNode.

| Cấu hình lưu trữ (tệp 314,160,000 B) | Số block (`fsck`) | Kích thước các block | Hệ số sao lưu | Tổng dung lượng vật lý trên đĩa |
| --- | --- | --- | --- | --- |
| Block 32 MB (`33,554,432 B`), `rep=2` | **10 blocks** | 9 block × 32 MiB + 1 block × 11.61 MiB (avg 31.42 MB) | 2.0 (`Live_repl=2`) | ~600 MiB (20 bản sao block) |
| Block mặc định 128 MB (`134,217,728 B`), `rep=2` | **3 blocks** | 2 block × 128 MiB + 1 block × 43.61 MiB (avg 104.72 MB) | 2.0 (`Live_repl=2`) | ~600 MiB (6 bản sao block) |
| Block 128 MB sau `setrep -w 1` | **3 blocks** | 2 block × 128 MiB + 1 block × 43.61 MiB | 1.0 (`Live_repl=1`) | ~300 MiB (3 bản sao block — giảm 50%) |

![Hình 14.1: Kết quả fsck tệp 300 MB với kích thước block 32 MB (10 blocks)](./bt14_1.png)

*Hình 14.1: Kết quả fsck tệp 300 MB với kích thước block 32 MB (10 blocks)*

![Hình 14.2: Kết quả fsck block mặc định 128 MB (3 blocks) và sau khi chạy setrep -w 1](./bt14_2.png)

*Hình 14.2: Kết quả fsck block mặc định 128 MB (3 blocks) và sau khi chạy setrep -w 1*

## 4. Nhận xét ngắn

**Thảo luận đánh đổi:**
- *Kích thước block nhỏ (32 MB vs 128 MB):* Tăng số lượng block (10 vs 3) giúp tăng độ song song khi xử lý trên nhiều task, nhưng làm tăng áp lực RAM metadata trên NameNode và tăng chi phí seek/khởi tạo nhiều task nhỏ.
- *Hệ số sao lưu (`rep=1` vs `rep=2/3`):* Giảm xuống `1` tiết kiệm ngay 50% dung lượng ổ đĩa, nhưng **mất hoàn toàn khả năng chịu lỗi** (nếu DataNode giữ block đó hỏng thì dữ liệu bị mất) và giảm khả năng đọc song song/data locality cho nhiều job cùng lúc.
