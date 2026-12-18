# The official SWE-bench grader in a Linux container.
#
# The grader writes test scripts and patches as text files. On Windows those
# get CRLF line endings and a non-UTF-8 encoding, which breaks them inside the
# Linux task containers. Running the grader on Linux avoids both problems.
# It drives Docker through the mounted socket; see check_tasks.py.
FROM python:3.12-slim
# The grader also calls the docker command-line tool.
COPY --from=docker:cli /usr/local/bin/docker /usr/local/bin/docker
RUN pip install --no-cache-dir "swebench==5.0.2" datasets
ENV PYTHONUTF8=1 HF_HOME=/work/.grader/hf
WORKDIR /work/.grader
