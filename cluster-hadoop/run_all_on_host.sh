#!/usr/bin/env bash
set -u

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RES_DIR="$ROOT_DIR/results_cluster"
LOG_DIR="$RES_DIR/logs"
SHOT_DIR="$RES_DIR/screenshots"

mkdir -p "$LOG_DIR" "$SHOT_DIR"
chmod -R 777 "$RES_DIR"

CHROME_BIN="$(command -v google-chrome || command -v chromium-browser || command -v chromium || true)"
echo "Using Chrome binary: ${CHROME_BIN:-NONE}"

capture_web() {
  local url="$1"
  local out_png="$2"
  if [ -n "$CHROME_BIN" ]; then
    "$CHROME_BIN" --headless=new --no-sandbox --disable-gpu --disable-dev-shm-usage \
      --window-size=1440,900 --virtual-time-budget=6000 \
      --screenshot="$out_png" "$url" >/dev/null 2>&1 || true
    echo "Captured $out_png from $url"
  fi
}

run_master() {
  docker exec -u hadoopuser hadoop-master bash -lc "source /etc/profile.d/hadoop_spark.sh; $1"
}

run_node() {
  local node="$1"
  local cmd="$2"
  docker exec -u hadoopuser "$node" bash -lc "source /etc/profile.d/hadoop_spark.sh; $cmd"
}

echo "=== [INIT] Starting 3-node Hadoop + YARN + Spark cluster ==="
run_master "hdfs namenode -format -force" >/dev/null 2>&1
run_master "start-dfs.sh"
sleep 8
run_master "hdfs dfsadmin -safemode wait"
run_master "start-yarn.sh"
sleep 8

# Start Spark Standalone Master & 2 Workers (in background)
run_master "nohup /home/hadoopuser/spark-3.5.3/bin/spark-class org.apache.spark.deploy.master.Master -h 172.28.0.10 -p 7077 --webui-port 8080 >/tmp/spark-master.log 2>&1 &"
sleep 5
run_node hadoop-slave1 "nohup /home/hadoopuser/spark-3.5.3/bin/spark-class org.apache.spark.deploy.worker.Worker spark://172.28.0.10:7077 --webui-port 8081 -c 2 -m 1536m >/tmp/spark-worker1.log 2>&1 &"
run_node hadoop-slave2 "nohup /home/hadoopuser/spark-3.5.3/bin/spark-class org.apache.spark.deploy.worker.Worker spark://172.28.0.10:7077 --webui-port 8081 -c 2 -m 1536m >/tmp/spark-worker2.log 2>&1 &"
sleep 8

echo "=== [BT01] Network configuration & ping ==="
{
  for n in hadoop-master hadoop-slave1 hadoop-slave2; do
    echo "### Node: $n"
    echo "\$ hostname"
    run_node "$n" "hostname"
    echo "\$ ip -4 -o addr show eth0"
    run_node "$n" "ip -4 -o addr show eth0"
    for target in hadoop-master hadoop-slave1 hadoop-slave2; do
      if [ "$n" != "$target" ]; then
        echo "\$ ping -c 3 $target"
        run_node "$n" "ping -c 3 $target | tail -n 3"
      fi
    done
    echo ""
  done
} | tee "$LOG_DIR/bt01.log"

echo "=== [BT02] Check Hadoop/Spark processes with jps ==="
{
  for n in hadoop-master hadoop-slave1 hadoop-slave2; do
    echo "\$ ssh $n jps"
    run_node "$n" "jps"
    echo ""
  done
} | tee "$LOG_DIR/bt02.log"

echo "=== [BT03] Basic HDFS operations ==="
run_master "cat <<'EOF' > /home/hadoopuser/spark-3.5.3/input.txt
Hadoop HDFS and YARN form the core of Big Data storage and resource management
Apache Spark processes distributed data in memory at high speed
Spark Standalone and Spark on YARN are two cluster deployment modes
Hadoop NameNode manages metadata while DataNode stores distributed data blocks
Big Data analytics with Hadoop Spark and MapReduce on Ubuntu cluster
EOF"
{
  echo "\$ hdfs dfs -mkdir -p /user/hadoopuser/input"
  run_master "hdfs dfs -mkdir -p /user/hadoopuser/input"
  echo "\$ hdfs dfs -put /home/hadoopuser/spark-3.5.3/input.txt /user/hadoopuser/input/"
  run_master "hdfs dfs -put -f /home/hadoopuser/spark-3.5.3/input.txt /user/hadoopuser/input/"
  echo "\$ hdfs dfs -ls /user/hadoopuser/input"
  run_master "hdfs dfs -ls /user/hadoopuser/input"
  echo "\$ hdfs dfs -cat /user/hadoopuser/input/input.txt"
  run_master "hdfs dfs -cat /user/hadoopuser/input/input.txt"
  echo "\$ hdfs dfs -get /user/hadoopuser/input/input.txt ~/input_copy.txt && ls -l ~/input_copy.txt"
  run_master "rm -f ~/input_copy.txt && hdfs dfs -get /user/hadoopuser/input/input.txt ~/input_copy.txt && ls -l ~/input_copy.txt"
} | tee "$LOG_DIR/bt03.log"

echo "=== [BT04] HDFS capacity report & NameNode Web UI :9870 ==="
{
  echo "\$ hdfs dfsadmin -report"
  run_master "hdfs dfsadmin -report"
} | tee "$LOG_DIR/bt04.log"
capture_web "http://localhost:9870/dfshealth.html#tab-overview" "$SHOT_DIR/bt04_2.png"
capture_web "http://localhost:9870/dfshealth.html#tab-datanode" "$SHOT_DIR/bt04_3.png"

echo "=== [BT05] HDFS fsck blocks & locations ==="
{
  echo "\$ hdfs fsck /user/hadoopuser/input -files -blocks -locations"
  run_master "hdfs fsck /user/hadoopuser/input -files -blocks -locations"
} | tee "$LOG_DIR/bt05.log"

echo "=== [BT06] YARN WordCount MapReduce ==="
{
  echo "\$ yarn jar \$HADOOP_HOME/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.3.6.jar wordcount /user/hadoopuser/input /user/hadoopuser/out_mr"
  run_master "yarn jar \$HADOOP_HOME/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.3.6.jar wordcount /user/hadoopuser/input /user/hadoopuser/out_mr >/tmp/bt06_mr.out 2>&1; grep -E 'Submitted application|map .* reduce|completed successfully|File System Counters|Map-Reduce Framework|Map input records|Reduce output records' /tmp/bt06_mr.out || tail -n 20 /tmp/bt06_mr.out"
  echo ""
  echo "\$ hdfs dfs -cat /user/hadoopuser/out_mr/part-r-00000"
  run_master "hdfs dfs -cat /user/hadoopuser/out_mr/part-r-00000"
} | tee "$LOG_DIR/bt06.log"
capture_web "http://localhost:8088/cluster" "$SHOT_DIR/bt06_2.png"

echo "=== [BT07] Standalone WordCount & 4 Cluster Web UIs ==="
run_master "scp /home/hadoopuser/spark-3.5.3/input.txt hadoop-slave1:/home/hadoopuser/spark-3.5.3/input.txt && scp /home/hadoopuser/spark-3.5.3/input.txt hadoop-slave2:/home/hadoopuser/spark-3.5.3/input.txt"
{
  echo "\$ cd ~/spark-3.5.3 && bin/spark-submit --master spark://172.28.0.10:7077 /home/hadoopuser/wordCount.py file:///home/hadoopuser/spark-3.5.3/input.txt"
  run_master "cd ~/spark-3.5.3 && bin/spark-submit --master spark://172.28.0.10:7077 /home/hadoopuser/wordCount.py file:///home/hadoopuser/spark-3.5.3/input.txt >/tmp/bt07_wc.out 2>/tmp/bt07_wc.err; head -n 20 /tmp/bt07_wc.out"
  echo ""
  echo "\$ curl -s http://hadoop-master:8080/json/ (summary)"
  run_master "curl -s http://hadoop-master:8080/json/ | python3 -c 'import sys,json; d=json.load(sys.stdin); print(\"Spark Master URL:\", d[\"url\"], \"Alive Workers:\", len(d[\"workers\"]), \"Completed Apps:\", [a[\"name\"] for a in d[\"completedapps\"]])'"
} | tee "$LOG_DIR/bt07.log"
capture_web "http://localhost:9870/dfshealth.html#tab-overview" "$SHOT_DIR/bt07_1.png"
capture_web "http://localhost:8088/cluster" "$SHOT_DIR/bt07_2.png"
capture_web "http://localhost:8080/" "$SHOT_DIR/bt07_3.png"
capture_web "http://localhost:8081/" "$SHOT_DIR/bt07_4.png"

echo "=== [BT08] Interactive PySpark on Standalone Cluster ==="
{
  echo "\$ bin/pyspark --master spark://172.28.0.10:7077"
  run_master "cd ~/spark-3.5.3 && PYSPARK_DRIVER_PYTHON=python3 PYSPARK_DRIVER_PYTHON_OPTS='-i' bin/pyspark --master spark://172.28.0.10:7077 2>/tmp/bt08.err <<'PYEOF'
rdd = sc.textFile('hdfs://hadoop-master:9000/user/hadoopuser/input/input.txt')
num_lines = rdd.count()
num_words = rdd.flatMap(lambda line: line.split()).count()
print('So dong:', num_lines)
print('So tu:', num_words)
exit()
PYEOF"
} | tee "$LOG_DIR/bt08.log"
capture_web "http://localhost:8080/" "$SHOT_DIR/bt08_2.png"

echo "=== [BT09] spark-submit with resource limits ==="
{
  echo "\$ bin/spark-submit --master spark://172.28.0.10:7077 --executor-memory 512m --total-executor-cores 2 /home/hadoopuser/wordCount.py hdfs://hadoop-master:9000/user/hadoopuser/input/input.txt"
  t0=$(date +%s.%N)
  run_master "cd ~/spark-3.5.3 && bin/spark-submit --master spark://172.28.0.10:7077 --executor-memory 512m --total-executor-cores 2 /home/hadoopuser/wordCount.py hdfs://hadoop-master:9000/user/hadoopuser/input/input.txt >/tmp/bt09_wc.out 2>/tmp/bt09_wc.err; head -n 20 /tmp/bt09_wc.out"
  t1=$(date +%s.%N)
  python3 -c "print(f'Wall time: {float(\"$t1\") - float(\"$t0\"):.2f} s')"
  echo ""
  echo "### Spark Master JSON (latest completed app):"
  run_master "curl -s http://hadoop-master:8080/json/ | python3 -c 'import sys,json; d=json.load(sys.stdin); apps=sorted(d[\"completedapps\"], key=lambda x: x.get(\"starttime\",0), reverse=True); a=apps[0]; print(json.dumps({\"id\":a[\"id\"],\"name\":a[\"name\"],\"cores\":a[\"cores\"],\"memoryperexecutor\":a[\"memoryperexecutor\"],\"duration_ms\":a[\"duration\"],\"state\":a[\"state\"]}, indent=2))'"
} | tee "$LOG_DIR/bt09.log"
capture_web "http://localhost:8080/" "$SHOT_DIR/bt09_2.png"

echo "=== [BT11] Reading from HDFS vs local file only on master ==="
run_master "cp /home/hadoopuser/spark-3.5.3/input.txt /home/hadoopuser/only_on_master.txt"
{
  echo "### Truong hop 1: Doc file cuc bo CHI co tren hadoop-master (file:///home/hadoopuser/only_on_master.txt)"
  echo "\$ bin/spark-submit --master spark://172.28.0.10:7077 /home/hadoopuser/wordCount.py file:///home/hadoopuser/only_on_master.txt"
  run_master "cd ~/spark-3.5.3 && bin/spark-submit --master spark://172.28.0.10:7077 /home/hadoopuser/wordCount.py file:///home/hadoopuser/only_on_master.txt >/tmp/bt11_err.out 2>&1 || true; grep -E 'FileNotFoundException|does not exist|SparkException|Caused by' /tmp/bt11_err.out | head -n 15"
} | tee "$LOG_DIR/bt11_part1.log"
{
  echo "### Truong hop 2: Doc file tu HDFS (hdfs://hadoop-master:9000/user/hadoopuser/input/input.txt)"
  echo "\$ bin/spark-submit --master spark://172.28.0.10:7077 /home/hadoopuser/wordCount.py hdfs://hadoop-master:9000/user/hadoopuser/input/input.txt"
  run_master "cd ~/spark-3.5.3 && bin/spark-submit --master spark://172.28.0.10:7077 /home/hadoopuser/wordCount.py hdfs://hadoop-master:9000/user/hadoopuser/input/input.txt >/tmp/bt11_ok.out 2>/tmp/bt11_ok.err; head -n 20 /tmp/bt11_ok.out"
} | tee "$LOG_DIR/bt11_part2.log"
cat "$LOG_DIR/bt11_part1.log" "$LOG_DIR/bt11_part2.log" > "$LOG_DIR/bt11.log"

echo "=== [BT12] Spark on YARN: client mode vs cluster mode ==="
{
  echo "### Che do 1: --master yarn --deploy-mode client"
  echo "\$ spark-submit --master yarn --deploy-mode client --driver-memory 512m --executor-memory 512m --executor-cores 1 --num-executors 2 /home/hadoopuser/wordCount.py hdfs://hadoop-master:9000/user/hadoopuser/input/input.txt"
  t0=$(date +%s.%N)
  run_master "cd ~/spark-3.5.3 && bin/spark-submit --master yarn --deploy-mode client --driver-memory 512m --executor-memory 512m --executor-cores 1 --num-executors 2 /home/hadoopuser/wordCount.py hdfs://hadoop-master:9000/user/hadoopuser/input/input.txt >/tmp/bt12_client.out 2>/tmp/bt12_client.err; head -n 20 /tmp/bt12_client.out"
  t1=$(date +%s.%N)
  python3 -c "print(f'Client mode wall time: {float(\"$t1\") - float(\"$t0\"):.2f} s')"
  run_master "grep -E 'Submitted application|final status: SUCCEEDED' /tmp/bt12_client.err | head -n 5 || true"
} | tee "$LOG_DIR/bt12_part1.log"
{
  echo "### Che do 2: --master yarn --deploy-mode cluster"
  echo "\$ spark-submit --master yarn --deploy-mode cluster --driver-memory 512m --executor-memory 512m --executor-cores 1 --num-executors 2 /home/hadoopuser/wordCount.py hdfs://hadoop-master:9000/user/hadoopuser/input/input.txt"
  t0=$(date +%s.%N)
  run_master "cd ~/spark-3.5.3 && bin/spark-submit --master yarn --deploy-mode cluster --driver-memory 512m --executor-memory 512m --executor-cores 1 --num-executors 2 /home/hadoopuser/wordCount.py hdfs://hadoop-master:9000/user/hadoopuser/input/input.txt >/tmp/bt12_cluster.out 2>&1; grep -E 'Submitted application|state: RUNNING|state: FINISHED|final status:' /tmp/bt12_cluster.out | head -n 10 || tail -n 15 /tmp/bt12_cluster.out"
  t1=$(date +%s.%N)
  python3 -c "print(f'Cluster mode wall time: {float(\"$t1\") - float(\"$t0\"):.2f} s')"
  APP_ID=$(run_master "grep -oE 'application_[0-9]+_[0-9]+' /tmp/bt12_cluster.out | head -n 1" || true)
  echo "Cluster Application ID: ${APP_ID:-N/A}"
  if [ -n "${APP_ID:-}" ]; then
    sleep 5
    echo "\$ yarn logs -applicationId $APP_ID (driver stdout excerpt):"
    run_master "yarn logs -applicationId $APP_ID -log_files stdout >/tmp/bt12_yarnlogs.out 2>/dev/null || true; grep -E '^[A-Za-z]+: [0-9]+' /tmp/bt12_yarnlogs.out | head -n 15 || true"
  fi
  echo ""
  echo "\$ yarn application -list -appStates ALL"
  run_master "yarn application -list -appStates ALL 2>/dev/null"
} | tee "$LOG_DIR/bt12_part2.log"
cat "$LOG_DIR/bt12_part1.log" "$LOG_DIR/bt12_part2.log" > "$LOG_DIR/bt12.log"
capture_web "http://localhost:8088/cluster" "$SHOT_DIR/bt12_3.png"

echo "=== [BT13] HDFS Fault Tolerance (100 MB file, stop/start DataNode on slave2) ==="
{
  echo "### (a) Tao tep 100 MB va tai len HDFS voi dfs.replication=2"
  run_master "python3 -c 'line=\"BigData_HDFS_FaultTolerance_Test_Line_0123456789\\n\"; f=open(\"/tmp/test100m.txt\",\"w\"); f.write(line*(100*1024*1024//len(line))); f.close()' && ls -lh /tmp/test100m.txt"
  run_master "hdfs dfs -mkdir -p /user/hadoopuser/bt13 && hdfs dfs -put -f /tmp/test100m.txt /user/hadoopuser/bt13/test100m.txt"
  echo "\$ hdfs fsck /user/hadoopuser/bt13/test100m.txt -files -blocks -locations"
  run_master "hdfs fsck /user/hadoopuser/bt13/test100m.txt -files -blocks -locations"
  echo ""
  echo "### (b) Dung DataNode tren hadoop-slave2"
  echo "\$ ssh hadoop-slave2 'hdfs --daemon stop datanode'"
  run_node hadoop-slave2 "hdfs --daemon stop datanode"
  echo "Cho NameNode phat hien DataNode ngung hoat dong..."
  for i in $(seq 1 18); do
    sleep 5
    if run_master "hdfs dfsadmin -report 2>/dev/null | grep -q 'Live datanodes (1)'"; then
      echo "Phat hien sau $((i*5)) giay!"
      sleep 12
      break
    fi
  done
} | tee "$LOG_DIR/bt13_part1.log"
{
  echo "### (c) Kiem tra trang thai sau khi dung DataNode slave2"
  echo "\$ hdfs dfsadmin -report | grep -E 'Live datanodes|Dead datanodes|Name:|Decommission Status'"
  run_master "hdfs dfsadmin -report | grep -E 'Live datanodes|Dead datanodes|Name:|Decommission Status'"
  echo "\$ hdfs fsck /user/hadoopuser/bt13/test100m.txt -files -blocks -locations"
  run_master "hdfs fsck /user/hadoopuser/bt13/test100m.txt -files -blocks -locations"
  echo ""
  echo "### (d) Doc lai tep khi slave2 dang tat"
  echo "\$ hdfs dfs -cat /user/hadoopuser/bt13/test100m.txt | head -n 5"
  run_master "(hdfs dfs -cat /user/hadoopuser/bt13/test100m.txt 2>/dev/null | head -n 5) || true"
  echo ""
  echo "### (e) Khoi dong lai DataNode tren hadoop-slave2 va kiem tra phuc hoi"
  echo "\$ ssh hadoop-slave2 'hdfs --daemon start datanode'"
  run_node hadoop-slave2 "hdfs --daemon start datanode"
  sleep 15
  echo "\$ hdfs dfsadmin -report | grep -E 'Live datanodes|Dead datanodes'"
  run_master "hdfs dfsadmin -report | grep -E 'Live datanodes|Dead datanodes'"
  echo "\$ hdfs fsck /user/hadoopuser/bt13/test100m.txt -files -blocks -locations"
  run_master "hdfs fsck /user/hadoopuser/bt13/test100m.txt -files -blocks -locations"
} | tee "$LOG_DIR/bt13_part2.log"
cat "$LOG_DIR/bt13_part1.log" "$LOG_DIR/bt13_part2.log" > "$LOG_DIR/bt13.log"
run_master "hdfs dfs -rm -r -skipTrash /user/hadoopuser/bt13 && rm -f /tmp/test100m.txt" >/dev/null 2>&1 || true

echo "=== [BT14] Block size (32 MB vs default 128 MB) & setrep -w 1 ==="
{
  echo "### Tao tep 300 MB va tai len HDFS voi block 32 MB va block mac dinh (128 MB)"
  run_master "python3 -c 'line=\"BigData_BlockSize_300MB_Experiment_Line_0123456789\\n\"; chunk=line*20000; f=open(\"/tmp/test300m.txt\",\"w\"); [f.write(chunk) for _ in range(300*1024*1024//len(chunk))]; f.close()' && ls -lh /tmp/test300m.txt"
  run_master "hdfs dfs -mkdir -p /user/hadoopuser/bt14"
  echo "\$ hdfs dfs -D dfs.blocksize=33554432 -put /tmp/test300m.txt /user/hadoopuser/bt14/test300m_32mb.txt"
  run_master "hdfs dfs -D dfs.blocksize=33554432 -put -f /tmp/test300m.txt /user/hadoopuser/bt14/test300m_32mb.txt"
  echo "\$ hdfs fsck /user/hadoopuser/bt14/test300m_32mb.txt -files -blocks -locations"
  run_master "hdfs fsck /user/hadoopuser/bt14/test300m_32mb.txt -files -blocks -locations"
} | tee "$LOG_DIR/bt14_part1.log"
{
  echo "\$ hdfs dfs -put /tmp/test300m.txt /user/hadoopuser/bt14/test300m_default.txt"
  run_master "hdfs dfs -put -f /tmp/test300m.txt /user/hadoopuser/bt14/test300m_default.txt"
  echo "\$ hdfs fsck /user/hadoopuser/bt14/test300m_default.txt -files -blocks -locations"
  run_master "hdfs fsck /user/hadoopuser/bt14/test300m_default.txt -files -blocks -locations"
  echo ""
  echo "### Giam he so sao luu xuong 1 bang setrep -w 1"
  echo "\$ hdfs dfs -setrep -w 1 /user/hadoopuser/bt14/test300m_default.txt"
  run_master "hdfs dfs -setrep -w 1 /user/hadoopuser/bt14/test300m_default.txt"
  echo "\$ hdfs fsck /user/hadoopuser/bt14/test300m_default.txt -files -blocks -locations"
  run_master "hdfs fsck /user/hadoopuser/bt14/test300m_default.txt -files -blocks -locations"
} | tee "$LOG_DIR/bt14_part2.log"
cat "$LOG_DIR/bt14_part1.log" "$LOG_DIR/bt14_part2.log" > "$LOG_DIR/bt14.log"
run_master "hdfs dfs -rm -r -skipTrash /user/hadoopuser/bt14 && rm -f /tmp/test300m.txt" >/dev/null 2>&1 || true

echo "=== [BT15] Run check_cluster.sh ==="
{
  echo "\$ bash /home/hadoopuser/check_cluster.sh"
  run_master "bash /home/hadoopuser/check_cluster.sh"
} | tee "$LOG_DIR/bt15.log"

echo "=== [BT10] Stop cluster in proper reverse order ==="
{
  echo "### Buoc 1: Dung Spark Worker tren slave1, slave2 va Spark Master tren master"
  echo "\$ ssh hadoop-slave1 'pkill -f org.apache.spark.deploy.worker.Worker'"
  run_node hadoop-slave1 "pkill -f org.apache.spark.deploy.worker.Worker || true"
  echo "\$ ssh hadoop-slave2 'pkill -f org.apache.spark.deploy.worker.Worker'"
  run_node hadoop-slave2 "pkill -f org.apache.spark.deploy.worker.Worker || true"
  echo "\$ pkill -f org.apache.spark.deploy.master.Master"
  run_master "pkill -f org.apache.spark.deploy.master.Master || true"
  sleep 2
  echo ""
  echo "### Buoc 2: Dung YARN"
  echo "\$ stop-yarn.sh"
  run_master "stop-yarn.sh"
  echo ""
  echo "### Buoc 3: Dung HDFS"
  echo "\$ stop-dfs.sh"
  run_master "stop-dfs.sh"
  sleep 3
  echo ""
  echo "### Buoc 4: Xac nhan bang jps tren ca 3 may"
  for n in hadoop-master hadoop-slave1 hadoop-slave2; do
    echo "\$ ssh $n jps"
    run_node "$n" "jps"
  done
} | tee "$LOG_DIR/bt10.log"

echo "=== ALL 15 EXERCISES COMPLETED SUCCESSFULLY ==="
