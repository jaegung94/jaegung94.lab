FROM golang:1.25-bookworm AS builder
ENV CGO_ENABLED=0
RUN go install -trimpath github.com/minio/minio@RELEASE.2025-10-15T17-29-55Z
RUN go install -trimpath github.com/minio/mc@RELEASE.2025-08-13T08-35-41Z

FROM alpine:3.22
COPY --from=builder /go/bin/minio /go/bin/mc /usr/local/bin/
RUN adduser -D -u 10001 storage && mkdir -p /data && chown storage /data
USER storage
ENTRYPOINT ["minio"]
