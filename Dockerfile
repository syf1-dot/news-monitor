# 基础镜像：Python 3.11 精简版，体积小、拉取快
FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 关闭 Python 输出缓冲，方便看容器日志
ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

# 先复制依赖清单并安装，利用 Docker 层缓存（改代码不用重装依赖）
# PIP_INDEX 可在构建时覆盖：docker build --build-arg PIP_INDEX=https://pypi.org/simple .
ARG PIP_INDEX=https://mirrors.cloud.tencent.com/pypi/simple
COPY requirements.txt .
RUN pip config set global.trusted-host mirrors.cloud.tencent.com && pip install -i ${PIP_INDEX} -r requirements.txt

# 再复制项目代码与数据
COPY . .

# 对外暴露的端口（与 gunicorn 监听端口一致）
EXPOSE 5000

# 用 gunicorn 启动 Web 服务，2 个 worker 进程
CMD ["gunicorn", "-b", "0.0.0.0:5000", "-w", "2", "app:app"]
