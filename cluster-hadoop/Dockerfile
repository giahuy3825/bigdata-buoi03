FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    openjdk-8-jdk \
    openssh-server \
    openssh-client \
    iputils-ping \
    iproute2 \
    curl \
    wget \
    python3 \
    python3-pip \
    vim \
    net-tools \
    procps \
    sudo \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Symlink jps so non-interactive ssh commands always find it
RUN ln -sf /usr/lib/jvm/java-8-openjdk-amd64/bin/jps /usr/local/bin/jps

# Create hadoopuser with passwordless sudo
RUN useradd -m -s /bin/bash hadoopuser \
    && echo "hadoopuser:hadoopuser" | chpasswd \
    && usermod -aG sudo hadoopuser \
    && echo "hadoopuser ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/hadoopuser \
    && chmod 0440 /etc/sudoers.d/hadoopuser

# Download and install Apache Hadoop 3.3.6 from fast CDN mirror
RUN curl -fSL https://dlcdn.apache.org/hadoop/common/hadoop-3.3.6/hadoop-3.3.6.tar.gz -o /tmp/hadoop-3.3.6.tar.gz \
    && tar -xzf /tmp/hadoop-3.3.6.tar.gz -C /usr/local/ \
    && mv /usr/local/hadoop-3.3.6 /usr/local/hadoop \
    && rm -f /tmp/hadoop-3.3.6.tar.gz \
    && mkdir -p /usr/local/hadoop/data/nameNode /usr/local/hadoop/data/dataNode /usr/local/hadoop/logs

# Copy Apache Spark 3.5.3 directly from official Docker image (avoids slow archive.apache.org)
COPY --from=apache/spark:3.5.3 /opt/spark /home/hadoopuser/spark-3.5.3

# Copy Hadoop configuration files
COPY config/core-site.xml /usr/local/hadoop/etc/hadoop/core-site.xml
COPY config/hdfs-site.xml /usr/local/hadoop/etc/hadoop/hdfs-site.xml
COPY config/yarn-site.xml /usr/local/hadoop/etc/hadoop/yarn-site.xml
COPY config/mapred-site.xml /usr/local/hadoop/etc/hadoop/mapred-site.xml
COPY config/workers /usr/local/hadoop/etc/hadoop/workers

# Configure JAVA_HOME in hadoop-env.sh
RUN echo 'export JAVA_HOME=/usr/lib/jvm/java-8-openjdk-amd64' >> /usr/local/hadoop/etc/hadoop/hadoop-env.sh

# Configure Spark env defaults for workers
RUN mkdir -p /home/hadoopuser/spark-3.5.3/conf \
    && ([ -f /home/hadoopuser/spark-3.5.3/conf/spark-env.sh.template ] && cp /home/hadoopuser/spark-3.5.3/conf/spark-env.sh.template /home/hadoopuser/spark-3.5.3/conf/spark-env.sh || touch /home/hadoopuser/spark-3.5.3/conf/spark-env.sh) \
    && printf 'export JAVA_HOME=/usr/lib/jvm/java-8-openjdk-amd64\nexport HADOOP_CONF_DIR=/usr/local/hadoop/etc/hadoop\nexport PYSPARK_PYTHON=python3\nexport SPARK_WORKER_CORES=2\nexport SPARK_WORKER_MEMORY=1536m\n' >> /home/hadoopuser/spark-3.5.3/conf/spark-env.sh

# System-wide environment variables
RUN printf 'PATH="/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/usr/lib/jvm/java-8-openjdk-amd64/bin:/usr/local/hadoop/bin:/usr/local/hadoop/sbin:/home/hadoopuser/spark-3.5.3/bin:/home/hadoopuser/spark-3.5.3/sbin"\nJAVA_HOME="/usr/lib/jvm/java-8-openjdk-amd64"\nHADOOP_HOME="/usr/local/hadoop"\nHADOOP_COMMON_HOME="/usr/local/hadoop"\nHADOOP_CONF_DIR="/usr/local/hadoop/etc/hadoop"\nHADOOP_HDFS_HOME="/usr/local/hadoop"\nHADOOP_MAPRED_HOME="/usr/local/hadoop"\nHADOOP_YARN_HOME="/usr/local/hadoop"\nSPARK_HOME="/home/hadoopuser/spark-3.5.3"\nPYSPARK_PYTHON="python3"\nPDSH_RCMD_TYPE="ssh"\n' > /etc/environment

RUN printf 'export JAVA_HOME=/usr/lib/jvm/java-8-openjdk-amd64\nexport HADOOP_HOME=/usr/local/hadoop\nexport HADOOP_COMMON_HOME=$HADOOP_HOME\nexport HADOOP_CONF_DIR=$HADOOP_HOME/etc/hadoop\nexport HADOOP_HDFS_HOME=$HADOOP_HOME\nexport HADOOP_MAPRED_HOME=$HADOOP_HOME\nexport HADOOP_YARN_HOME=$HADOOP_HOME\nexport SPARK_HOME=/home/hadoopuser/spark-3.5.3\nexport PYSPARK_PYTHON=python3\nexport PDSH_RCMD_TYPE=ssh\nexport PATH=$PATH:$JAVA_HOME/bin:$HADOOP_HOME/bin:$HADOOP_HOME/sbin:$SPARK_HOME/bin:$SPARK_HOME/sbin\n' > /etc/profile.d/hadoop_spark.sh \
    && cat /etc/profile.d/hadoop_spark.sh >> /home/hadoopuser/.bashrc

# Set up passwordless SSH for hadoopuser across all cluster nodes
RUN mkdir -p /var/run/sshd /home/hadoopuser/.ssh \
    && ssh-keygen -t rsa -P "" -f /home/hadoopuser/.ssh/id_rsa \
    && cat /home/hadoopuser/.ssh/id_rsa.pub >> /home/hadoopuser/.ssh/authorized_keys \
    && printf "Host *\n  StrictHostKeyChecking no\n  UserKnownHostsFile=/dev/null\n  LogLevel ERROR\n" > /home/hadoopuser/.ssh/config \
    && chmod 700 /home/hadoopuser/.ssh \
    && chmod 600 /home/hadoopuser/.ssh/authorized_keys /home/hadoopuser/.ssh/config /home/hadoopuser/.ssh/id_rsa

# Copy wordCount.py
COPY wordCount.py /home/hadoopuser/wordCount.py

# Fix ownership
RUN chown -R hadoopuser:hadoopuser /usr/local/hadoop /home/hadoopuser

COPY entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh

EXPOSE 22 9870 8088 8080 8081 4040 7077 9000

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
