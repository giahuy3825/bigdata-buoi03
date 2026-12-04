#!/usr/bin/env bash
# BT15 - Script kiem tra tinh trang cum Hadoop - YARN - Spark

JPS_BIN="/usr/lib/jvm/java-8-openjdk-amd64/bin/jps"
NODES=("hadoop-master" "hadoop-slave1" "hadoop-slave2")

printf "+--------------------------------------------------+----------+\n"
printf "| %-48s | %-8s |\n" "TEN KIEM TRA" "TRANG THAI"
printf "+--------------------------------------------------+----------+\n"

print_row() {
  local label="$1"
  local status="$2"
  printf "| %-48s | %-8s |\n" "$label" "$status"
}

# (a) Kiem tra ping tung may trong danh sach
for node in "${NODES[@]}"; do
  if ping -c 2 -W 2 "$node" >/dev/null 2>&1; then
    print_row "Ping $node" "OK"
  else
    print_row "Ping $node" "LOI"
  fi
done

# (b) Dung ssh chay jps tren tung may va kiem tra tien trinh bat buoc
check_procs() {
  local node="$1"
  shift
  local required=("$@")
  local jps_out
  jps_out=$(ssh -n -o BatchMode=yes -o ConnectTimeout=5 "$node" "$JPS_BIN" 2>/dev/null || true)
  for proc in "${required[@]}"; do
    if echo "$jps_out" | awk '{print $2}' | grep -qx "$proc"; then
      print_row "JPS $node: $proc" "OK"
    else
      print_row "JPS $node: $proc" "LOI"
    fi
  done
}

check_procs "hadoop-master" NameNode SecondaryNameNode ResourceManager Master
check_procs "hadoop-slave1" DataNode NodeManager Worker
check_procs "hadoop-slave2" DataNode NodeManager Worker

# (c) Dung curl kiem tra cac cong web 9870, 8088, 8080 tra ve ma 200
check_http() {
  local name="$1"
  local url="$2"
  local code
  code=$(curl -sL -o /dev/null -w "%{http_code}" --max-time 5 "$url" || echo "000")
  if [ "$code" = "200" ]; then
    print_row "HTTP $name (code=$code)" "OK"
  else
    print_row "HTTP $name (code=$code)" "LOI"
  fi
}

check_http "NameNode :9870" "http://hadoop-master:9870/dfshealth.html"
check_http "ResourceManager :8088" "http://hadoop-master:8088/cluster"
check_http "Spark Master :8080" "http://hadoop-master:8080/"

printf "+--------------------------------------------------+----------+\n"
