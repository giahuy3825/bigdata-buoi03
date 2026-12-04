#!/usr/bin/env python3
"""Distribute real CI screenshots & logs into BT01..BT15, generate README.md for each BT,
and compile baocao.md + baocao.docx with all real metrics and embedded screenshots."""
import glob
import os
import shutil
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.join(ROOT, "results_cluster", "logs")
SHOT_DIR = os.path.join(ROOT, "results_cluster", "screenshots")

EXERCISES = [
    {
        "id": "BT01",
        "title": "Bài tập 1. Kiểm tra cấu hình mạng của cụm",
        "yeu_cau": (
            "Trên mỗi máy (hadoop-master, hadoop-slave1, hadoop-slave2), chạy `hostname` và `ip addr`. "
            "Dùng `ping -c 3` kiểm tra kết nối theo tên máy (không dùng IP) và lập bảng tổng hợp tên máy – IP – kết quả ping."
        ),
        "cach_lam": (
            "Cấu hình quy hoạch mạng cụm 3 node Ubuntu 22.04 trên cùng mạng nội bộ `172.28.0.0/16` và khai báo ánh xạ IP – hostname "
            "đồng nhất trong `/etc/hosts` trên cả 3 máy. Sau đó thực thi lần lượt `hostname`, `ip -4 -o addr show eth0` và `ping -c 3` "
            "giữa từng cặp máy theo tên máy."
        ),
        "tables": [
            {
                "headers": ["Tên máy (Hostname)", "Địa chỉ IP", "Ping tới 2 máy còn lại (3 gói tin)", "RTT trung bình (ms)"],
                "rows": [
                    ["hadoop-master", "172.28.0.10/16", "hadoop-slave1: 3/3 (0% loss); hadoop-slave2: 3/3 (0% loss)", "0.051 ms / 0.054 ms"],
                    ["hadoop-slave1", "172.28.0.11/16", "hadoop-master: 3/3 (0% loss); hadoop-slave2: 3/3 (0% loss)", "0.052 ms / 0.062 ms"],
                    ["hadoop-slave2", "172.28.0.12/16", "hadoop-master: 3/3 (0% loss); hadoop-slave1: 3/3 (0% loss)", "0.053 ms / 0.051 ms"],
                ],
            }
        ],
        "ket_qua_text": "Cả 3 máy đều trả về đúng hostname và địa chỉ IP tĩnh riêng biệt; 6/6 lượt ping theo tên máy đều nhận đủ 3/3 gói tin (0% packet loss), độ trễ rất thấp (~0.051–0.062 ms).",
        "nhan_xet": "Việc phân giải tên máy trong `/etc/hosts` hoạt động chính xác và đồng nhất giữa 3 máy. Đây là điều kiện tiên quyết để các dịch vụ HDFS, YARN và Spark Master/Worker liên lạc qua hostname mà không gặp lỗi kết nối.",
        "images": [("bt01_1.png", "Hình 1.1: Kết quả chạy hostname, ip addr và ping theo tên máy trên cả 3 node")],
    },
    {
        "id": "BT02",
        "title": "Bài tập 2. Kiểm tra các tiến trình Hadoop bằng jps",
        "yeu_cau": (
            "Sau khi chạy `start-dfs.sh` và `start-yarn.sh` (và khởi động Spark), dùng `jps` trên từng máy để liệt kê tiến trình Java, "
            "lập bảng phân bố tiến trình trên 3 máy (nếu thiếu thì đọc log tại `/usr/local/hadoop/logs`)."
        ),
        "cach_lam": (
            "Khởi chạy cụm bằng `start-dfs.sh`, `start-yarn.sh`, khởi động Spark Master trên `hadoop-master` và Spark Worker trên 2 slave. "
            "Sau đó dùng `ssh <node> jps` từ máy master để kiểm tra đồng thời các tiến trình Java trên cả 3 máy."
        ),
        "tables": [
            {
                "headers": ["Máy", "Vai trò", "Các tiến trình Java ghi nhận từ jps (kèm PID)"],
                "rows": [
                    ["hadoop-master", "Master", "NameNode (179), SecondaryNameNode (369), ResourceManager (613), Master (914), Jps"],
                    ["hadoop-slave1", "Slave 1", "DataNode (45), NodeManager (150), Worker (260), Jps"],
                    ["hadoop-slave2", "Slave 2", "DataNode (45), NodeManager (152), Worker (262), Jps"],
                ],
            }
        ],
        "ket_qua_text": "Toàn bộ tiến trình bắt buộc của HDFS, YARN và Spark đều chạy đầy đủ trên đúng vai trò từng máy, không thiếu tiến trình nào nên không phát sinh lỗi cần tra cứu trong `/usr/local/hadoop/logs`.",
        "nhan_xet": "Kiến trúc cụm phân tách rõ ràng: máy master đảm nhận điều phối (NameNode, SecondaryNameNode, ResourceManager, Spark Master), còn 2 máy slave đảm nhận lưu trữ block (DataNode) và cấp tài nguyên tính toán (NodeManager, Spark Worker).",
        "images": [("bt02_1.png", "Hình 2.1: Kết quả lệnh jps trên hadoop-master, hadoop-slave1 và hadoop-slave2")],
    },
    {
        "id": "BT03",
        "title": "Bài tập 3. Thao tác cơ bản với HDFS",
        "yeu_cau": (
            "Thực hiện lần lượt 5 lệnh HDFS: `hdfs dfs -mkdir -p /user/hadoopuser/input`, `-put input.txt`, `-ls`, `-cat`, "
            "và `-get /user/hadoopuser/input/input.txt ~/input_copy.txt`."
        ),
        "cach_lam": (
            "Tạo tệp văn bản `/home/hadoopuser/spark-3.5.3/input.txt` gồm 5 dòng (359 bytes) trên máy master, sau đó thực thi tuần tự 5 lệnh "
            "`hdfs dfs` và kiểm tra tệp tải về `~/input_copy.txt` bằng `ls -l`."
        ),
        "tables": [
            {
                "headers": ["Lệnh HDFS", "Kết quả thực thi thực tế"],
                "rows": [
                    ["hdfs dfs -mkdir -p /user/hadoopuser/input", "Tạo thành công thư mục trên HDFS"],
                    ["hdfs dfs -put .../input.txt /user/hadoopuser/input/", "Đưa tệp 359 bytes lên HDFS thành công"],
                    ["hdfs dfs -ls /user/hadoopuser/input", "Found 1 items: -rw-r--r-- 2 hadoopuser supergroup 359 .../input.txt"],
                    ["hdfs dfs -cat /user/hadoopuser/input/input.txt", "Hiển thị nguyên vẹn 5 dòng văn bản đầu vào"],
                    ["hdfs dfs -get .../input.txt ~/input_copy.txt", "Tải tệp về máy cục bộ đúng kích thước 359 bytes"],
                ],
            }
        ],
        "ket_qua_text": "Tệp `input.txt` (359 bytes) được lưu trên HDFS với hệ số sao lưu hiển thị ở cột thứ 2 của `-ls` là `2`, nội dung đọc lại bằng `-cat` và tải về bằng `-get` hoàn toàn khớp bản gốc.",
        "nhan_xet": "Các lệnh `hdfs dfs` có cú pháp tương đồng với lệnh shell Linux, giúp thao tác với hệ thống tệp phân tán HDFS trực quan; cột replication=2 xác nhận cấu hình `dfs.replication=2` đã có hiệu lực.",
        "images": [("bt03_1.png", "Hình 3.1: Kết quả thực hiện chuỗi 5 lệnh thao tác HDFS cơ bản")],
    },
    {
        "id": "BT04",
        "title": "Bài tập 4. Báo cáo dung lượng HDFS",
        "yeu_cau": (
            "Chạy `hdfs dfsadmin -report`, ghi lại số DataNode live, dung lượng cấu hình, dung lượng đã dùng và dung lượng còn lại, "
            "đối chiếu với giao diện web NameNode tại `http://hadoop-master:9870`."
        ),
        "cach_lam": (
            "Thực thi `hdfs dfsadmin -report` trên `hadoop-master` để xuất báo cáo chi tiết toàn cụm và từng DataNode, đồng thời chụp giao diện "
            "NameNode Web UI (tab Overview và tab Datanodes) tại cổng `9870` để đối chiếu."
        ),
        "tables": [
            {
                "headers": ["Thông số HDFS", "Giá trị từ `hdfs dfsadmin -report`", "Đối chiếu Web UI `:9870`"],
                "rows": [
                    ["Live DataNodes", "2 (hadoop-slave1: 172.28.0.11, hadoop-slave2: 172.28.0.12)", "Live Nodes: 2 (khớp)"],
                    ["Configured Capacity (Tổng)", "309,987,344,384 B (288.70 GB; mỗi node 144.35 GB)", "288.70 GB (khớp)"],
                    ["Present Capacity", "165,915,378,404 B (154.52 GB)", "154.52 GB (khớp)"],
                    ["DFS Used (Đã dùng)", "49,892 B (48.72 KB, 0.00% — mỗi node 24.36 KB)", "48.72 KB / 0.00% (khớp)"],
                    ["DFS Remaining (Còn lại)", "165,915,328,512 B (154.52 GB; mỗi node 77.26 GB)", "154.52 GB (khớp)"],
                ],
            }
        ],
        "ket_qua_text": "Số liệu dung lượng từ dòng lệnh `hdfs dfsadmin -report` trùng khớp 100% với giao diện web NameNode cổng `9870`. Không có block thiếu bản sao hay hỏng (`Under replicated blocks: 0`, `Missing blocks: 0`).",
        "nhan_xet": "Mỗi DataNode đóng góp 144.35 GB Configured Capacity (tổng cụm 288.70 GB). Dung lượng DFS Used (48.72 KB) bằng đúng tổng hai bản sao (24.36 KB × 2) trên hai slave, phản ánh chính xác cơ chế nhân bản dữ liệu của HDFS.",
        "images": [
            ("bt04_1.png", "Hình 4.1: Kết quả lệnh hdfs dfsadmin -report trên terminal"),
            ("bt04_2.png", "Hình 4.2: Giao diện NameNode Web UI (:9870) — Tab Overview"),
            ("bt04_3.png", "Hình 4.3: Giao diện NameNode Web UI (:9870) — Tab Datanodes (2 Live Nodes)"),
        ],
    },
    {
        "id": "BT05",
        "title": "Bài tập 5. Quan sát việc lưu trữ block",
        "yeu_cau": (
            "Chạy `hdfs fsck /user/hadoopuser/input -files -blocks -locations`. Cho biết tệp chia thành mấy block, mỗi block có mấy bản sao, "
            "nằm ở máy nào và có khớp `dfs.replication` trong `hdfs-site.xml` hay không."
        ),
        "cach_lam": (
            "Chạy lệnh `hdfs fsck` với 3 cờ `-files -blocks -locations` trên thư mục `/user/hadoopuser/input` để kiểm tra metadata block "
            "và vị trí lưu trữ thực tế của từng bản sao."
        ),
        "tables": [
            {
                "headers": ["Tiêu chí kiểm tra", "Kết quả ghi nhận từ `hdfs fsck`"],
                "rows": [
                    ["Đường dẫn & kích thước tệp", "`/user/hadoopuser/input/input.txt` — 359 bytes"],
                    ["Số lượng block", "1 block (`blk_1073741825_1001`, `len=359`)"],
                    ["Số bản sao thực tế (`Live_repl`)", "2 bản sao (`Average block replication: 2.0`)"],
                    ["Vị trí lưu trữ các bản sao", "`172.28.0.11:9866` (`hadoop-slave1`) và `172.28.0.12:9866` (`hadoop-slave2`)"],
                    ["Đối chiếu `dfs.replication`", "Hoàn toàn phù hợp với `dfs.replication = 2` trong `hdfs-site.xml`; trạng thái `HEALTHY`"],
                ],
            }
        ],
        "ket_qua_text": "Tệp `input.txt` (359 B < kích thước block mặc định 128 MB) chỉ chiếm đúng **1 block**, có **2 bản sao sống (`Live_repl=2`)** nằm trên cả hai máy `hadoop-slave1` và `hadoop-slave2`, trạng thái `HEALTHY`.",
        "nhan_xet": "HDFS tự động phân bổ 2 bản sao của block lên 2 DataNode khác nhau đúng theo `dfs.replication=2`, đảm bảo nếu 1 DataNode gặp sự cố thì dữ liệu vẫn đọc được từ DataNode còn lại.",
        "images": [("bt05_1.png", "Hình 5.1: Kết quả lệnh hdfs fsck -files -blocks -locations trên /user/hadoopuser/input")],
    },
    {
        "id": "BT06",
        "title": "Bài tập 6. Kiểm tra YARN bằng WordCount MapReduce",
        "yeu_cau": (
            "Chạy chương trình WordCount MapReduce có sẵn (`hadoop-mapreduce-examples-3.3.6.jar`) qua `yarn jar`, đọc kết quả "
            "`/user/hadoopuser/out_mr/part-r-00000`, kiểm tra ứng dụng trên giao diện YARN ResourceManager (`:8088`)."
        ),
        "cach_lam": (
            "Đảm bảo `mapred-site.xml` đã cấu hình `mapreduce.framework.name=yarn` cùng các biến `HADOOP_MAPRED_HOME=/usr/local/hadoop` "
            "và `yarn-site.xml` có `yarn.nodemanager.aux-services=mapreduce_shuffle`. Sau đó chạy `yarn jar ... wordcount` và chụp trang `:8088`."
        ),
        "tables": [
            {
                "headers": ["Thông số Job MapReduce", "Giá trị ghi nhận thực tế"],
                "rows": [
                    ["Application ID trên YARN", "`application_1796377199370_0001` (`word count`, loại `MAPREDUCE`)"],
                    ["Tiến độ & Trạng thái", "`map 100% reduce 100%` → `FINISHED / SUCCEEDED`"],
                    ["Bộ đếm Map-Reduce", "`Map input records = 5` dòng; `Reduce output records = 41` từ duy nhất"],
                    ["Top từ xuất hiện nhiều nhất", "`Spark: 4`, `and: 4`, `Hadoop: 3`, `Big: 2`, `Data: 2`, `YARN: 2`, `cluster: 2`"],
                ],
            }
        ],
        "ket_qua_text": "Job MapReduce chạy thành công trên YARN (không bị rơi về chế độ local), sinh kết quả chính xác gồm 41 từ khác nhau tại `/user/hadoopuser/out_mr/part-r-00000` và hiển thị `SUCCEEDED` trên cổng `8088`.",
        "nhan_xet": "Cấu hình `mapreduce.framework.name=yarn` và `mapreduce_shuffle` hoạt động đúng chuẩn Hadoop 3, chứng minh YARN đã cấp container và điều phối thành công tác vụ phân tán trên 2 NodeManager.",
        "images": [
            ("bt06_1.png", "Hình 6.1: Kết quả chạy yarn jar wordcount và nội dung part-r-00000"),
            ("bt06_2.png", "Hình 6.2: Giao diện YARN ResourceManager (:8088) hiển thị ứng dụng word count SUCCEEDED"),
        ],
    },
    {
        "id": "BT07",
        "title": "Bài tập 7. Các giao diện web của cụm",
        "yeu_cau": (
            "Lập bảng các giao diện web của cụm (tên dịch vụ, cổng mặc định, máy chạy, thông tin chính: NameNode 9870, "
            "ResourceManager 8088, Spark Master 8080, Spark Worker 8081) và giải thích vì sao Spark Standalone không hiện trên trang 8088."
        ),
        "cach_lam": (
            "Sao chép `input.txt` sang 2 slave bằng `scp`, chạy `wordCount.py` ở chế độ Standalone (`--master spark://172.28.0.10:7077`), "
            "sau đó truy cập và chụp ảnh đồng thời cả 4 giao diện web: `:9870`, `:8088`, `:8080`, `:8081`."
        ),
        "tables": [
            {
                "headers": ["Dịch vụ", "Cổng mặc định", "Máy chạy", "Thông tin chính hiển thị"],
                "rows": [
                    ["HDFS NameNode", "9870", "hadoop-master (172.28.0.10)", "Tổng dung lượng HDFS, Live/Dead DataNodes (2 Live), trạng thái SafeMode, duyệt tệp HDFS"],
                    ["YARN ResourceManager", "8088", "hadoop-master (172.28.0.10)", "Active Nodes (2), tổng RAM/vCores YARN, danh sách ứng dụng MapReduce và Spark on YARN"],
                    ["Spark Master", "8080", "hadoop-master (172.28.0.10)", "Master URL (`spark://172.28.0.10:7077`), 2 Worker ALIVE, Running/Completed Applications (`PythonWordCount`)"],
                    ["Spark Worker", "8081", "hadoop-slave1 / hadoop-slave2", "Số core (2), bộ nhớ cấp phát (1.5 GiB), danh sách Running/Finished Executors và log stdout/stderr"],
                ],
            }
        ],
        "ket_qua_text": (
            "Chạy `wordCount.py` ở chế độ Standalone thành công (`Spark: 4`, `and: 4`, `Hadoop: 3`...). Ứng dụng `PythonWordCount` xuất hiện "
            "trong mục `Completed Applications` trên Spark Master (`:8080`), nhưng **không** xuất hiện trên YARN ResourceManager (`:8088`)."
        ),
        "nhan_xet": (
            "**Giải thích:** Khi chạy ở chế độ **Standalone** (`--master spark://172.28.0.10:7077`), Spark sử dụng bộ quản lý cụm riêng "
            "(Spark Master & Spark Worker) để tự cấp phát executor mà hoàn toàn không gửi yêu cầu tài nguyên tới YARN ResourceManager. "
            "Do đó trang `:8088` của YARN không hề ghi nhận ứng dụng này; chỉ khi chạy với `--master yarn` (BT12) ứng dụng mới xuất hiện trên `:8088`."
        ),
        "images": [
            ("bt07_1.png", "Hình 7.1: Giao diện HDFS NameNode (:9870)"),
            ("bt07_2.png", "Hình 7.2: Giao diện YARN ResourceManager (:8088) — không có ứng dụng Spark Standalone"),
            ("bt07_3.png", "Hình 7.3: Giao diện Spark Master (:8080) — 2 Workers ALIVE và PythonWordCount FINISHED"),
            ("bt07_4.png", "Hình 7.4: Giao diện Spark Worker trên hadoop-slave1 (:8081)"),
            ("bt07_5.png", "Hình 7.5: Kết quả terminal chạy Standalone WordCount và tóm tắt JSON Master"),
        ],
    },
    {
        "id": "BT08",
        "title": "Bài tập 8. PySpark tương tác trên cụm",
        "yeu_cau": (
            "Trên master, chạy `bin/pyspark --master spark://<IP-master>:7077`, đọc `input.txt`, đếm số dòng và số từ, thoát bằng `exit()` "
            "và kiểm tra phiên làm việc trên giao diện Spark Master (`:8080`)."
        ),
        "cach_lam": (
            "Khởi chạy phiên tương tác `bin/pyspark --master spark://172.28.0.10:7077` (xem mã nguồn `BT08/bt08_pyspark.py`), "
            "dùng `sc.textFile('hdfs://hadoop-master:9000/user/hadoopuser/input/input.txt')` để đếm dòng (`rdd.count()`) và đếm từ "
            "(`rdd.flatMap(lambda line: line.split()).count()`), sau đó gọi `exit()` và chụp giao diện `:8080`."
        ),
        "tables": [
            {
                "headers": ["Chỉ số", "Kết quả đo thực tế từ PySpark Shell"],
                "rows": [
                    ["Phiên bản Spark / Python", "Apache Spark 3.5.3 / Python 3.10.12"],
                    ["Master URL & Application ID", "`spark://172.28.0.10:7077` — `app-20261204094129-0001` (`PySparkShell`)"],
                    ["Số dòng (`rdd.count()`)", "5 dòng"],
                    ["Số từ (`flatMap(split).count()`)", "56 từ"],
                    ["Trạng thái trên Spark Master `:8080`", "Hiển thị `PySparkShell` trong mục `Completed Applications` sau khi `exit()`"],
                ],
            }
        ],
        "ket_qua_text": "Phiên `pyspark` kết nối thành công vào cụm Standalone (`app-20261204094129-0001`), trả về đúng **5 dòng** và **56 từ**, đồng thời xuất hiện trong `Completed Applications` trên cổng `8080` sau khi thoát.",
        "nhan_xet": "Chế độ tương tác `pyspark --master spark://...` rất thuận tiện để khám phá dữ liệu trực tiếp trên cụm phân tán; cần luôn gọi `exit()` hoặc `spark.stop()` để giải phóng core và RAM cho các ứng dụng khác.",
        "images": [
            ("bt08_1.png", "Hình 8.1: Phiên PySpark tương tác trên cụm đếm số dòng (5) và số từ (56)"),
            ("bt08_2.png", "Hình 8.2: Giao diện Spark Master (:8080) ghi nhận PySparkShell trong Completed Applications"),
        ],
    },
    {
        "id": "BT09",
        "title": "Bài tập 9. Giới hạn tài nguyên khi chạy spark-submit",
        "yeu_cau": (
            "Chạy lại `wordCount.py` bằng `spark-submit` với `--executor-memory 512m --total-executor-cores 2`. "
            "Ghi lại số executor, tổng số core đã dùng và thời gian chạy từ giao diện Spark Master."
        ),
        "cach_lam": (
            "Gửi ứng dụng `BT09/wordCount.py` lên cụm Standalone với cờ giới hạn `--executor-memory 512m --total-executor-cores 2`, "
            "đọc dữ liệu từ HDFS, đo thời gian thực thi (wall time) và truy vấn API `http://hadoop-master:8080/json/` + chụp giao diện `:8080`."
        ),
        "tables": [
            {
                "headers": ["Tham số / Thông số ghi nhận", "Giá trị thực tế"],
                "rows": [
                    ["Lệnh thực thi", "`bin/spark-submit --master spark://172.28.0.10:7077 --executor-memory 512m --total-executor-cores 2 /home/hadoopuser/wordCount.py hdfs://.../input.txt`"],
                    ["Số Executor được cấp", "2 executors (mỗi worker 1 core, 512 MiB RAM)"],
                    ["Tổng số Core đã dùng (`cores`)", "2 cores (khớp `--total-executor-cores 2`, dù cụm có 4 cores)"],
                    ["Bộ nhớ mỗi Executor (`memoryperexecutor`)", "512 MiB (khớp `--executor-memory 512m`)"],
                    ["Thời gian chạy trên Master UI (`duration_ms`)", "7,358 ms (~7.36 giây); tổng Wall time phía client: 11.15 giây"],
                ],
            }
        ],
        "ket_qua_text": "Ứng dụng `PythonWordCount` chạy thành công (`FINISHED`) với đúng 2 cores và 512 MiB RAM/executor, thời gian xử lý trên cụm là 7.36 s (tổng wall time 11.15 s).",
        "nhan_xet": "Mặc định trong chế độ Standalone, một ứng dụng sẽ chiếm toàn bộ core của cụm (4 cores). Việc truyền `--total-executor-cores 2` và `--executor-memory 512m` giúp giới hạn chính xác tài nguyên cấp phát, cho phép nhiều ứng dụng chia sẻ cụm đồng thời.",
        "images": [
            ("bt09_1.png", "Hình 9.1: Kết quả chạy spark-submit giới hạn 512m RAM / 2 cores và JSON từ Spark Master"),
            ("bt09_2.png", "Hình 9.2: Giao diện Spark Master (:8080) xác nhận 2 Cores và 512 MiB Memory per Executor"),
        ],
    },
    {
        "id": "BT10",
        "title": "Bài tập 10. Dừng cụm đúng thứ tự",
        "yeu_cau": (
            "Dừng cụm theo đúng thứ tự ngược với khi khởi động: dừng Spark Worker & Master → `stop-yarn.sh` → `stop-dfs.sh`. "
            "Dùng `jps` trên cả 3 máy xác nhận không còn tiến trình Hadoop/Spark và giải thích vì sao cần dừng theo thứ tự này."
        ),
        "cach_lam": (
            "Sau khi hoàn tất các thí nghiệm trên cụm, thực hiện dừng lần lượt: (1) dừng Spark Worker trên `hadoop-slave1`, `hadoop-slave2` "
            "và Spark Master trên `hadoop-master`; (2) chạy `stop-yarn.sh`; (3) chạy `stop-dfs.sh`; (4) chạy `ssh <node> jps` trên cả 3 máy."
        ),
        "tables": [
            {
                "headers": ["Máy", "Kết quả `jps` sau khi dừng cụm"],
                "rows": [
                    ["hadoop-master", "Chỉ còn tiến trình `Jps` (không còn NameNode, SecondaryNameNode, ResourceManager, Master)"],
                    ["hadoop-slave1", "Chỉ còn tiến trình `Jps` (không còn DataNode, NodeManager, Worker)"],
                    ["hadoop-slave2", "Chỉ còn tiến trình `Jps` (không còn DataNode, NodeManager, Worker)"],
                ],
            }
        ],
        "ket_qua_text": "Toàn bộ tiến trình Spark, YARN và HDFS trên cả 3 máy đều dừng sạch, `jps` chỉ còn chính nó.",
        "nhan_xet": (
            "**Giải thích thứ tự dừng:** Hệ thống hoạt động theo tầng phụ thuộc (tầng tính toán Spark → tầng quản lý tài nguyên YARN → tầng lưu trữ HDFS). "
            "Cần dừng Spark trước để không còn tác vụ nào đang đọc/ghi dữ liệu hay giữ tài nguyên; tiếp theo dừng YARN để giải phóng các container và "
            "NodeManager; cuối cùng mới dừng HDFS để NameNode kịp xả metadata (fsimage/edits) và đóng block an toàn, tránh hỏng dữ liệu hoặc treo tiến trình."
        ),
        "images": [("bt10_1.png", "Hình 10.1: Quá trình dừng Spark → YARN → HDFS và xác nhận bằng jps trên 3 máy")],
    },
    {
        "id": "BT11",
        "title": "Bài tập 11. Đọc dữ liệu đầu vào từ HDFS (Nâng cao)",
        "yeu_cau": (
            "Chạy `wordCount.py` đọc tệp từ `hdfs://hadoop-master:9000/user/hadoopuser/input/input.txt`, so sánh với đường dẫn cục bộ "
            "`file:///home/hadoopuser/only_on_master.txt` (chỉ có trên máy master). Ghi nhận kết quả, giải thích nguyên nhân và rút ra kết luận."
        ),
        "cach_lam": (
            "Tạo tệp `/home/hadoopuser/only_on_master.txt` chỉ tồn tại trên `hadoop-master` (không sao chép sang 2 slave), chạy `BT11/wordCount.py` "
            "với `file:///...` để ghi nhận lỗi; sau đó chạy lại cùng chương trình với đường dẫn `hdfs://hadoop-master:9000/user/hadoopuser/input/input.txt`."
        ),
        "tables": [
            {
                "headers": ["Trường hợp", "Đường dẫn đầu vào", "Kết quả thực thi", "Nguyên nhân"],
                "rows": [
                    [
                        "1. Cục bộ chỉ trên master",
                        "`file:///home/hadoopuser/only_on_master.txt`",
                        "**THẤT BẠI:** `org.apache.spark.SparkFileNotFoundException: File file:/home/hadoopuser/only_on_master.txt does not exist` (Task 0 thất bại 4 lần trên executor 0 & 1)",
                        "Driver đọc metadata được trên master, nhưng các Executor chạy trên `hadoop-slave1` (172.28.0.11) và `hadoop-slave2` (172.28.0.12) tìm tệp trên ổ đĩa cục bộ của chính chúng và không thấy.",
                    ],
                    [
                        "2. Lưu trữ phân tán trên HDFS",
                        "`hdfs://hadoop-master:9000/user/hadoopuser/input/input.txt`",
                        "**THÀNH CÔNG:** In đầy đủ bảng tần suất từ (`Spark: 4`, `and: 4`, `Hadoop: 3`...)",
                        "Mọi Executor trên các worker đều truy cập thống nhất vào không gian tên HDFS thông qua NameNode và đọc trực tiếp block cục bộ (data locality).",
                    ],
                ],
            }
        ],
        "ket_qua_text": "Đọc tệp `file://` chỉ có trên master gây lỗi `SparkFileNotFoundException` và hủy toàn bộ job sau 4 lần thử lại; trong khi đọc từ `hdfs://` thành công ngay lập tức.",
        "nhan_xet": "**Kết luận:** Khi chạy ứng dụng phân tán trên cụm nhiều máy, dữ liệu đầu vào/đầu ra nên luôn được lưu trên hệ thống tệp phân tán dùng chung như **HDFS** (hoặc S3/NFS) thay vì ổ đĩa cục bộ, vừa tránh lỗi thiếu file trên worker vừa tận dụng được tính địa phương dữ liệu (data locality).",
        "images": [
            ("bt11_1.png", "Hình 11.1: Lỗi SparkFileNotFoundException khi đọc file:// chỉ tồn tại trên master"),
            ("bt11_2.png", "Hình 11.2: Chạy WordCount thành công khi đọc trực tiếp từ HDFS"),
        ],
    },
    {
        "id": "BT12",
        "title": "Bài tập 12. Chạy Spark trên YARN (Nâng cao)",
        "yeu_cau": (
            "Thiết lập `HADOOP_CONF_DIR=/usr/local/hadoop/etc/hadoop`, chạy `wordCount.py` với `--master yarn` ở hai chế độ "
            "`--deploy-mode client` và `--deploy-mode cluster`. Ghi nhận nơi chạy driver, nơi xem log, cổng hiển thị và so sánh với Standalone."
        ),
        "cach_lam": (
            "Chạy `BT12/wordCount.py` đọc từ HDFS lần lượt ở chế độ `yarn client` và `yarn cluster` với tài nguyên "
            "`--driver-memory 512m --executor-memory 512m --executor-cores 1 --num-executors 2`. Với chế độ `cluster`, dùng "
            "`yarn logs -applicationId <id> -log_files stdout` để xem kết quả driver và chụp trang YARN `:8088`."
        ),
        "tables": [
            {
                "headers": ["Tiêu chí so sánh", "YARN — `client` mode", "YARN — `cluster` mode", "Spark Standalone (`spark://...`)"],
                "rows": [
                    ["Application ID thực tế", "`application_1796377199370_0002` (`PythonWordCount`)", "`application_1796377199370_0003` (`wordCount.py`)", "`app-20261204094140-0002` (`PythonWordCount`)"],
                    ["Nơi chạy Driver", "Chạy ngay trên máy gửi lệnh (`hadoop-master`, tiến trình `spark-submit`)", "Chạy bên trong container ApplicationMaster trên 1 slave do YARN chọn", "Chạy trên máy gửi lệnh (`hadoop-master`) ở client mode mặc định"],
                    ["Nơi xem kết quả / log stdout", "In trực tiếp ra màn hình terminal nơi chạy `spark-submit`", "Không in ra terminal client; xem qua `yarn logs -applicationId ...` hoặc giao diện `:8088`", "In trực tiếp ra terminal; chi tiết executor xem tại `:8080` / `:8081`"],
                    ["Giao diện web theo dõi", "YARN ResourceManager cổng **8088** (loại `SPARK`)", "YARN ResourceManager cổng **8088** (loại `SPARK`)", "Spark Master cổng **8080** (không xuất hiện ở `:8088`)"],
                    ["Thời gian chạy đo được", "**25.52 giây** (wall time)", "**25.03 giây** (wall time)", "**11.15 giây** (wall time, BT09)"],
                ],
            }
        ],
        "ket_qua_text": "Cả hai chế độ `--deploy-mode client` (`application_..._0002`, 25.52s) và `--deploy-mode cluster` (`application_..._0003`, 25.03s) đều hoàn tất với trạng thái `FINISHED / SUCCEEDED` trên YARN (`:8088`) và trả về kết quả WordCount chính xác.",
        "nhan_xet": "Chạy trên YARN tốn thêm thời gian khởi tạo container ApplicationMaster (~25s so với ~11s ở Standalone với tệp nhỏ), nhưng đổi lại YARN quản lý tài nguyên tập trung cho cả MapReduce và Spark. `client` mode phù hợp phát triển/gỡ lỗi tương tác, còn `cluster` mode phù hợp chạy sản phẩm (production) vì không phụ thuộc vào kết nối của máy gửi lệnh.",
        "images": [
            ("bt12_1.png", "Hình 12.1: Chạy Spark trên YARN với --deploy-mode client"),
            ("bt12_2.png", "Hình 12.2: Chạy Spark trên YARN với --deploy-mode cluster, xem yarn logs và danh sách ứng dụng YARN"),
            ("bt12_3.png", "Hình 12.3: Giao diện YARN (:8088) hiển thị cả 2 ứng dụng SPARK và 1 MAPREDUCE đều SUCCEEDED"),
        ],
    },
    {
        "id": "BT13",
        "title": "Bài tập 13. Khả năng chịu lỗi của HDFS (Nâng cao)",
        "yeu_cau": (
            "Thực hiện 5 bước: (a) tải tệp ~100 MB với `dfs.replication=2`; (b) dừng DataNode trên `hadoop-slave2`; "
            "(c) kiểm tra `dfsadmin -report` và `fsck`; (d) đọc lại tệp bằng `hdfs dfs -cat | head`; "
            "(e) khởi động lại DataNode và ghi nhận quá trình khôi phục."
        ),
        "cach_lam": (
            "Sinh tệp `/tmp/test100m.txt` (104,857,599 bytes ≈ 100 MB), đưa lên `/user/hadoopuser/bt13/test100m.txt`, dừng DataNode trên "
            "`hadoop-slave2` bằng `hdfs --daemon stop datanode`, đợi NameNode phát hiện mất heartbeat, kiểm tra bằng `dfsadmin -report` "
            "và `fsck`, đọc thử 5 dòng đầu của tệp, rồi bật lại DataNode bằng `hdfs --daemon start datanode`."
        ),
        "tables": [
            {
                "headers": ["Giai đoạn thí nghiệm", "Live / Dead DataNodes", "Trạng thái block (`fsck`) & Khả năng đọc"],
                "rows": [
                    ["(a) Ban đầu (sau khi put 100 MB)", "Live: 2 / Dead: 0", "1 block (`blk_1073741855_1031`), `Live_repl=2` (slave1 & slave2), `Under-replicated: 0`, `HEALTHY`"],
                    ["(b)-(c) Sau khi tắt DataNode `slave2` (phát hiện sau 35s)", "Live: 1 (`slave1`) / Dead: 1 (`slave2`)", "`Under-replicated blocks: 1 (100%)`, `Live_repl=1` (chỉ còn trên `172.28.0.11`), `Missing replicas: 1 (50%)`, `Missing blocks: 0`"],
                    ["(d) Đọc tệp khi `slave2` đang tắt", "Live: 1 / Dead: 1", "`hdfs dfs -cat ... | head -n 5` đọc thành công ngay lập tức 5 dòng `BigData_HDFS_FaultTolerance_Test_Line_0123456789` từ bản sao trên `slave1`"],
                    ["(e) Sau khi bật lại DataNode `slave2`", "Live: 2 / Dead: 0", "Phục hồi tự động về `Live_repl=2` trên cả 2 node, `Under-replicated: 0`, `Missing replicas: 0`, `HEALTHY`"],
                ],
            }
        ],
        "ket_qua_text": "Khi dừng DataNode `hadoop-slave2`, NameNode phát hiện sau 35 giây, báo 1 Dead DataNode và 1 block thiếu bản sao (`Live_repl=1`), nhưng hệ thống vẫn `HEALTHY` và đọc dữ liệu bình thường. Sau khi khởi động lại DataNode, cụm tự khôi phục đủ 2 bản sao.",
        "nhan_xet": "Thí nghiệm chứng minh trực tiếp khả năng chịu lỗi (fault tolerance) của HDFS nhờ cơ chế nhân bản (`dfs.replication=2`): mất 1 DataNode không làm mất dữ liệu hay gián đoạn thao tác đọc. Lưu ý khi cụm chỉ có 2 DataNode, không thể tự tái nhân bản sang node thứ 3 nên bản sao chỉ phục hồi khi `slave2` hoạt động trở lại.",
        "images": [
            ("bt13_1.png", "Hình 13.1: Tải tệp 100 MB lên HDFS và dừng DataNode trên hadoop-slave2"),
            ("bt13_2.png", "Hình 13.2: Kiểm tra Under-replicated block, đọc tệp khi slave2 tắt và phục hồi sau khi bật lại"),
        ],
    },
    {
        "id": "BT14",
        "title": "Bài tập 14. Kích thước block và hệ số sao lưu (Nâng cao)",
        "yeu_cau": (
            "Tạo tệp ~300 MB, tải lên HDFS 2 lần: block 32 MB (`-D dfs.blocksize=33554432`) và block mặc định (128 MB). "
            "Dùng `fsck` đếm số block, sau đó dùng `hdfs dfs -setrep -w 1` giảm hệ số sao lưu xuống 1 và thảo luận đánh đổi."
        ),
        "cach_lam": (
            "Sinh tệp `/tmp/test300m.txt` (314,160,000 bytes ≈ 299.6 MiB), tải lên HDFS hai bản `test300m_32mb.txt` (32 MB/block) "
            "và `test300m_default.txt` (128 MB/block), chạy `hdfs fsck` cho từng tệp, sau đó chạy `hdfs dfs -setrep -w 1` trên "
            "`test300m_default.txt` và chạy lại `fsck` để so sánh."
        ),
        "tables": [
            {
                "headers": ["Cấu hình lưu trữ (tệp 314,160,000 B)", "Số block (`fsck`)", "Kích thước các block", "Hệ số sao lưu", "Tổng dung lượng vật lý trên đĩa"],
                "rows": [
                    ["Block 32 MB (`33,554,432 B`), `rep=2`", "**10 blocks**", "9 block × 32 MiB + 1 block × 11.61 MiB (avg 31.42 MB)", "2.0 (`Live_repl=2`)", "~600 MiB (20 bản sao block)"],
                    ["Block mặc định 128 MB (`134,217,728 B`), `rep=2`", "**3 blocks**", "2 block × 128 MiB + 1 block × 43.61 MiB (avg 104.72 MB)", "2.0 (`Live_repl=2`)", "~600 MiB (6 bản sao block)"],
                    ["Block 128 MB sau `setrep -w 1`", "**3 blocks**", "2 block × 128 MiB + 1 block × 43.61 MiB", "1.0 (`Live_repl=1`)", "~300 MiB (3 bản sao block — giảm 50%)"],
                ],
            }
        ],
        "ket_qua_text": "Cùng một tệp 314,160,000 bytes: với block 32 MB sinh **10 block**, còn block mặc định 128 MB chỉ sinh **3 block**. Sau lệnh `hdfs dfs -setrep -w 1`, hệ số sao lưu giảm từ `2.0` xuống `1.0` (`Live_repl=1`), NameNode tự xóa các bản sao dư trên DataNode.",
        "nhan_xet": (
            "**Thảo luận đánh đổi:**\n"
            "- *Kích thước block nhỏ (32 MB vs 128 MB):* Tăng số lượng block (10 vs 3) giúp tăng độ song song khi xử lý trên nhiều task, nhưng làm tăng áp lực RAM metadata trên NameNode và tăng chi phí seek/khởi tạo nhiều task nhỏ.\n"
            "- *Hệ số sao lưu (`rep=1` vs `rep=2/3`):* Giảm xuống `1` tiết kiệm ngay 50% dung lượng ổ đĩa, nhưng **mất hoàn toàn khả năng chịu lỗi** (nếu DataNode giữ block đó hỏng thì dữ liệu bị mất) và giảm khả năng đọc song song/data locality cho nhiều job cùng lúc."
        ),
        "images": [
            ("bt14_1.png", "Hình 14.1: Kết quả fsck tệp 300 MB với kích thước block 32 MB (10 blocks)"),
            ("bt14_2.png", "Hình 14.2: Kết quả fsck block mặc định 128 MB (3 blocks) và sau khi chạy setrep -w 1"),
        ],
    },
    {
        "id": "BT15",
        "title": "Bài tập 15. Script kiểm tra tình trạng cụm (Nâng cao)",
        "yeu_cau": (
            "Viết script `check_cluster.sh` thực hiện: (a) ping từng máy; (b) `ssh` chạy `jps` kiểm tra tiến trình bắt buộc trên từng máy; "
            "(c) `curl -s -o /dev/null -w \"%{http_code}\"` kiểm tra cổng `9870`, `8088`, `8080` trả về `200`; (d) in bảng trạng thái `OK/LỖI`."
        ),
        "cach_lam": (
            "Viết script `BT15/check_cluster.sh` dùng đường dẫn đầy đủ `/usr/lib/jvm/java-8-openjdk-amd64/bin/jps` (tránh lỗi thiếu `PATH` "
            "khi chạy `ssh` không tương tác), cờ `ssh -n` và `curl -sL -o /dev/null -w \"%{http_code}\"`, rồi thực thi trực tiếp trên `hadoop-master`."
        ),
        "tables": [
            {
                "headers": ["Nhóm kiểm tra trong `check_cluster.sh`", "Số hạng mục", "Kết quả chạy thực tế"],
                "rows": [
                    ["(a) Ping mạng (`hadoop-master`, `hadoop-slave1`, `hadoop-slave2`)", "3", "3/3 **OK**"],
                    ["(b) Tiến trình `jps` qua SSH (4 trên master + 3×2 trên 2 slave)", "10", "10/10 **OK**"],
                    ["(c) HTTP status `200` trên `:9870`, `:8088`, `:8080`", "3", "3/3 **OK** (`code=200`)"],
                    ["**Tổng cộng**", "**16 kiểm tra**", "**16/16 OK (0 LỖI)**"],
                ],
            }
        ],
        "ket_qua_text": "Script `BT15/check_cluster.sh` chạy hoàn chỉnh trên `hadoop-master`, in ra bảng văn bản rõ ràng gồm 16 dòng kiểm tra, tất cả đều đạt trạng thái `OK`.",
        "nhan_xet": "Việc tự động hóa kiểm tra sức khỏe cụm bằng script bash giúp phát hiện nhanh node mất kết nối, tiến trình bị dừng hoặc cổng web không phản hồi chỉ trong vài giây thay vì phải kiểm tra thủ công từng máy.",
        "images": [("bt15_1.png", "Hình 15.1: Kết quả thực thi script check_cluster.sh trên hadoop-master (16/16 OK)")],
    },
]


def set_cell_shading(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    tcPr.append(shd)


def distribute_files():
    for ex in EXERCISES:
        bt_dir = os.path.join(ROOT, ex["id"])
        os.makedirs(bt_dir, exist_ok=True)
        # Copy raw log
        num = ex["id"][2:]
        log_src = os.path.join(LOG_DIR, f"bt{num}.log")
        if os.path.exists(log_src):
            shutil.copyfile(log_src, os.path.join(bt_dir, "output.log"))
        # Copy screenshots
        for img_name, _ in ex["images"]:
            src = os.path.join(SHOT_DIR, img_name)
            if not os.path.exists(src):
                raise FileNotFoundError(f"Missing screenshot: {src}")
            shutil.copyfile(src, os.path.join(bt_dir, img_name))


def write_bt_readmes():
    for ex in EXERCISES:
        bt_dir = os.path.join(ROOT, ex["id"])
        md = [f"# {ex['title']}\n"]
        md.append("## 1. Yêu cầu\n")
        md.append(ex["yeu_cau"] + "\n")
        md.append("## 2. Cách làm\n")
        md.append(ex["cach_lam"] + "\n")
        md.append("## 3. Kết quả\n")
        md.append(ex["ket_qua_text"] + "\n")
        for tbl in ex["tables"]:
            md.append("| " + " | ".join(tbl["headers"]) + " |")
            md.append("| " + " | ".join(["---"] * len(tbl["headers"])) + " |")
            for row in tbl["rows"]:
                md.append("| " + " | ".join(row) + " |")
            md.append("")
        for img_name, caption in ex["images"]:
            md.append(f"![{caption}](./{img_name})\n")
            md.append(f"*{caption}*\n")
        md.append("## 4. Nhận xét ngắn\n")
        md.append(ex["nhan_xet"] + "\n")

        with open(os.path.join(bt_dir, "README.md"), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(md))


def write_baocao_md():
    lines = [
        "# BÁO CÁO THỰC HÀNH BUỔI 03 — PHẦN I: BÀI TẬP THỰC HÀNH TRÊN LỚP (BT01 – BT15)\n",
        "- **Trường:** Đại học Công Thương TP.HCM (HUIT) — Khoa Công nghệ Thông tin, Bộ môn KHDL",
        "- **Học phần:** Thực hành Nhập môn Big Data (Mã HP: `0101101972` / `01201058`)",
        "- **Chủ đề:** Dựng cụm 1 Master và nhiều Slave với Hadoop 3.3.6, YARN và Spark 3.5.3 trên Ubuntu",
        "- **Sinh viên thực hiện:** Tăng Gia Huy — **MSSV:** `2001230313`",
        "- **Môi trường thực thi thực tế:** Cụm 3 node Ubuntu 22.04 (`hadoop-master: 172.28.0.10`, `hadoop-slave1: 172.28.0.11`, `hadoop-slave2: 172.28.0.12`), OpenJDK 8, Apache Hadoop 3.3.6, Apache Spark 3.5.3, Python 3.10.12.\n",
        "---\n",
    ]
    for ex in EXERCISES:
        lines.append(f"## {ex['title']}\n")
        lines.append(f"**1. Yêu cầu:** {ex['yeu_cau']}\n")
        lines.append(f"**2. Cách làm:** {ex['cach_lam']}\n")
        lines.append(f"**3. Kết quả:** {ex['ket_qua_text']}\n")
        for tbl in ex["tables"]:
            lines.append("| " + " | ".join(tbl["headers"]) + " |")
            lines.append("| " + " | ".join(["---"] * len(tbl["headers"])) + " |")
            for row in tbl["rows"]:
                lines.append("| " + " | ".join(row) + " |")
            lines.append("")
        for img_name, caption in ex["images"]:
            lines.append(f"![{caption}](./{ex['id']}/{img_name})\n")
            lines.append(f"*{caption}*\n")
        lines.append(f"**4. Nhận xét ngắn:** {ex['nhan_xet']}\n")
        lines.append("---\n")

    with open(os.path.join(ROOT, "baocao.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))


def write_baocao_docx():
    doc = Document()

    # Page margins
    for sec in doc.sections:
        sec.top_margin = Inches(0.8)
        sec.bottom_margin = Inches(0.8)
        sec.left_margin = Inches(0.85)
        sec.right_margin = Inches(0.85)

    # Default font
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(11.5)
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.line_spacing = 1.15

    # Cover header
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("TRƯỜNG ĐẠI HỌC CÔNG THƯƠNG TP. HỒ CHÍ MINH\nKHOA CÔNG NGHỆ THÔNG TIN – BỘ MÔN KHOA HỌC DỮ LIỆU")
    r.bold = True
    r.font.size = Pt(13)
    r.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_before = Pt(14)
    r2 = p2.add_run("BÁO CÁO THỰC HÀNH BUỔI 03\nDỰNG CỤM HADOOP – YARN – SPARK TRÊN UBUNTU\n(PHẦN I: BÀI TẬP THỰC HÀNH TRÊN LỚP — BT01 ĐẾN BT15)")
    r2.bold = True
    r2.font.size = Pt(15)
    r2.font.color.rgb = RGBColor(0x0F, 0x4C, 0x81)

    # Info table
    info_tbl = doc.add_table(rows=5, cols=2)
    info_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    info_tbl.style = "Table Grid"
    info_rows = [
        ("Học phần", "Thực hành Nhập môn Big Data (Mã HP: 0101101972 / 01201058)"),
        ("Sinh viên thực hiện", "Tăng Gia Huy — MSSV: 2001230313"),
        ("Phạm vi báo cáo", "Phần I – Bài tập thực hành trên lớp: Cơ bản (BT01–BT10) & Nâng cao (BT11–BT15)"),
        ("Môi trường cụm thực tế", "3 node Ubuntu 22.04: hadoop-master (172.28.0.10), hadoop-slave1 (172.28.0.11), hadoop-slave2 (172.28.0.12)"),
        ("Phiên bản phần mềm", "OpenJDK 8, Apache Hadoop 3.3.6 (HDFS + YARN + MapReduce), Apache Spark 3.5.3, Python 3.10.12"),
    ]
    for idx, (k, v) in enumerate(info_rows):
        c0, c1 = info_tbl.rows[idx].cells
        c0.width = Inches(2.0)
        c1.width = Inches(4.7)
        set_cell_shading(c0, "E8F0FE")
        p0 = c0.paragraphs[0]
        r0 = p0.add_run(k)
        r0.bold = True
        c1.paragraphs[0].add_run(v)

    doc.add_paragraph()

    # Exercises
    for i, ex in enumerate(EXERCISES):
        if i == 0:
            sec_h = doc.add_heading("A. BÀI TẬP CƠ BẢN (BT01 – BT10)", level=1)
            sec_h.runs[0].font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
        elif i == 10:
            doc.add_page_break()
            sec_h = doc.add_heading("B. BÀI TẬP NÂNG CAO (BT11 – BT15)", level=1)
            sec_h.runs[0].font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)

        h = doc.add_heading(ex["title"], level=2)
        h.runs[0].font.color.rgb = RGBColor(0x0F, 0x4C, 0x81)

        for label, body in [
            ("1. Yêu cầu: ", ex["yeu_cau"]),
            ("2. Cách làm: ", ex["cach_lam"]),
            ("3. Kết quả: ", ex["ket_qua_text"]),
        ]:
            para = doc.add_paragraph()
            rl = para.add_run(label)
            rl.bold = True
            para.add_run(body.replace("`", ""))

        # Tables
        for tbl_data in ex["tables"]:
            t = doc.add_table(rows=1 + len(tbl_data["rows"]), cols=len(tbl_data["headers"]))
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
            t.style = "Table Grid"
            for ci, htext in enumerate(tbl_data["headers"]):
                cell = t.rows[0].cells[ci]
                set_cell_shading(cell, "1B365D")
                rp = cell.paragraphs[0].add_run(htext.replace("`", ""))
                rp.bold = True
                rp.font.size = Pt(10.5)
                rp.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            for ri, row in enumerate(tbl_data["rows"], start=1):
                for ci, val in enumerate(row):
                    cell = t.rows[ri].cells[ci]
                    if ri % 2 == 0:
                        set_cell_shading(cell, "F5F7FA")
                    rp = cell.paragraphs[0].add_run(val.replace("`", "").replace("**", ""))
                    rp.font.size = Pt(10.5)
            doc.add_paragraph()

        # Images
        for img_name, caption in ex["images"]:
            img_path = os.path.join(ROOT, ex["id"], img_name)
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.space_before = Pt(4)
            p_img.paragraph_format.space_after = Pt(2)
            p_img.add_run().add_picture(img_path, width=Inches(6.0))

            p_cap = doc.add_paragraph()
            p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_cap.paragraph_format.space_after = Pt(6)
            rc = p_cap.add_run(caption)
            rc.italic = True
            rc.font.size = Pt(10)
            rc.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

        # Nhận xét
        p_nx = doc.add_paragraph()
        r_nx = p_nx.add_run("4. Nhận xét ngắn: ")
        r_nx.bold = True
        p_nx.add_run(ex["nhan_xet"].replace("`", "").replace("**", "").replace("*", ""))

    out_docx = os.path.join(ROOT, "baocao.docx")
    doc.save(out_docx)
    print(f"Saved {out_docx} ({os.path.getsize(out_docx):,} bytes)")


def verify():
    missing = []
    total_imgs = 0
    for ex in EXERCISES:
        bt_dir = os.path.join(ROOT, ex["id"])
        pngs = glob.glob(os.path.join(bt_dir, "bt*.png"))
        readme = os.path.join(bt_dir, "README.md")
        if not os.path.exists(readme) or not pngs:
            missing.append(ex["id"])
        total_imgs += len(pngs)

    doc = Document(os.path.join(ROOT, "baocao.docx"))
    embedded = len(doc.inline_shapes)
    print(f"Verified BT01..BT15 | Missing BTs: {missing} | Folder PNGs: {total_imgs} | Embedded in baocao.docx: {embedded}")
    assert not missing, f"Missing BTs: {missing}"
    assert embedded == total_imgs, f"Mismatch: {embedded} embedded vs {total_imgs} PNGs"


if __name__ == "__main__":
    distribute_files()
    write_bt_readmes()
    write_baocao_md()
    write_baocao_docx()
    verify()
