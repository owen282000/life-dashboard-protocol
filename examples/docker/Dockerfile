# The Python reference receiver of the Life Dashboard Protocol as a container image.
# Build from the root of the repository:
#
#     docker build -f examples/docker/Dockerfile -t life-dashboard-protocol-receiver .
#
# The receiver is one file on the standard library, so the image is Python and that file.
FROM python:3.15-alpine@sha256:13776e2caf0d34b5e76aedb7cec8682d4912b694e2cfda15ec7391124c1d211b

LABEL org.opencontainers.image.title="Life Dashboard Protocol reference receiver" \
      org.opencontainers.image.description="The Python reference receiver of the Life Dashboard Protocol: checks X-Signature and keeps the records in SQLite" \
      org.opencontainers.image.source="https://github.com/owen282000/life-dashboard-protocol" \
      org.opencontainers.image.licenses="MIT"

# Not root, and the database in a volume: it is health data.
RUN adduser -D -H -u 10001 receiver \
    && mkdir /data \
    && chown receiver:receiver /data
COPY receivers/python/receiver.py /app/receiver.py

USER 10001
WORKDIR /data
VOLUME /data
EXPOSE 8765
ENV PYTHONUNBUFFERED=1
# The receiver stops on Ctrl-C. As the first process of a container it would ignore SIGTERM.
STOPSIGNAL SIGINT

# The secret comes from LIFE_DASHBOARD_SECRET. Arguments after the image name are added to these.
ENTRYPOINT ["python3", "/app/receiver.py", "--db", "/data/life-dashboard.db"]
